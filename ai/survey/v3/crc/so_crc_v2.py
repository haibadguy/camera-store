"""so_crc_v2.py -- So bản chạy lại v2 seed 1 của run_crc_v3.py (--emb-v2) với bản chạy thử v2 cũ của run_crc.py
(E:\\DATN\\phan_tich\\crc\\run_crc_v2s1_20261107_013421, bản chính |H| = 15%). Mục đích: chứng minh việc tách hàm ở
run_crc_v3.py KHÔNG đổi số. Chỉ đọc 2 file summary.json (không torch). ĐẠT khi H0 trùng hệt và mọi số lệch ≤ 1e-9.

Chạy (từ thư mục camera-store-test; mặc định lấy thư mục run_crc_v2s1_* mới nhất trong results/v3/crc):
  E:\\DATN\\camera-store\\ai\\.venv\\Scripts\\python.exe -B ai/survey/v3/crc/so_crc_v2.py [--new <thư mục>]
"""
import argparse
import json
import sys
import time
from pathlib import Path

if sys.platform == "win32":
    sys.stdout.reconfigure(encoding="utf-8")
ROOT = Path(__file__).resolve().parents[4]
OLD = Path(r"E:\DATN\phan_tich\crc\run_crc_v2s1_20261107_013421\summary.json")
TOL = 1e-9

ap = argparse.ArgumentParser()
ap.add_argument("--new")
a = ap.parse_args()
if a.new:
    nd = Path(a.new) if Path(a.new).is_absolute() else ROOT / a.new
else:
    cands = sorted(p for p in (ROOT / "results" / "v3" / "crc").glob("run_crc_v2s1_*")
                   if p.is_dir() and not p.name.endswith(("_quick", "_khopcho")))
    nd = cands[-1]
LOGP = nd / f"so_crc_v2_{time.strftime('%Y%m%d_%H%M%S')}.log"
LOG = open(LOGP, "w", encoding="utf-8")


def log(s=""):
    print(s, flush=True)
    LOG.write(s + "\n")
    LOG.flush()


old = json.loads(OLD.read_text(encoding="utf-8"))
new = json.loads((nd / "summary.json").read_text(encoding="utf-8"))
S = new["seeds"]["v2s1"]
log(f"so_crc_v2 | cũ {OLD} | mới {nd / 'summary.json'} | args mới {new['args']}")
assert new["args"]["h_mode"] == "co_dinh_15" and new["args"]["n_h"] == 20 and new["args"]["n_split"] == 100 \
    and new["args"]["mc"] == 400 and not new["args"]["quick"], "tham số khác bản cũ"
ok = []


def cmp(name, pairs):
    mx, worst = 0.0, None
    for k, x, y in pairs:
        if isinstance(x, bool) or isinstance(y, bool) or x is None or y is None:
            d = 0.0 if x == y else float("inf")
        else:
            d = abs(float(x) - float(y))
        if d > mx:
            mx, worst = d, (k, x, y)
    good = mx <= TOL
    ok.append(good)
    log(f"[{'ĐẠT' if good else 'KHÔNG ĐẠT'}] {name}: {len(pairs)} số, lệch lớn nhất {mx:.3e}"
        + (f" (tại {worst[0]}: cũ {worst[1]}, mới {worst[2]})" if worst else ""))


good = old["H0"] == S["H0"]
ok.append(good)
log(f"[{'ĐẠT' if good else 'KHÔNG ĐẠT'}] H0 trùng hệt: {len(old['H0'])} ống cũ, {len(S['H0'])} ống mới")

cmp("λ̂ triển khai (A, C) 6 mức α", [(f"{k}|{c}", v[c], S["deploy"][k]["lam" + c]) for k, v in old["lam_hat"].items()
                                    for c in ("A", "C")])
pp = []
for a_ in S["policies_val"]:
    for p, d in S["policies_val"][a_].items():
        ok_key = f"a{a_}|{d['label']}"
        assert ok_key in old["policies"], f"không thấy {ok_key} ở bản cũ"
        for x, v in old["policies"][ok_key].items():
            pp.append((f"{ok_key}|{x}", v, d[x]))
cmp("bảng P0–P3 (val, nửa đánh giá)", pp)
cmp("độ dao động 2.000 lần", [(f"{k}|{x}", v, S["variability"][k][x]) for k, d in old["variability"].items()
                               for x, v in d.items()])
log(f"\nTỔNG: {sum(ok)}/{len(ok)} ĐẠT -> {'tách hàm KHÔNG đổi số' if all(ok) else 'CÓ KHÁC BIỆT'} | log {LOGP}")
LOG.close()
sys.exit(0 if all(ok) else 1)
