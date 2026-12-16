# -*- coding: utf-8 -*-
"""Phiên D (16/12/2026): kiểm vài số lẻ còn lại của chương 2 v5, chỉ đọc.
1. NDCG@20 val TB 5 seed của 5 mô hình chạy Kaggle (Bảng 2.21, 2.38) từ v3_tb_tong_hop_baseline.json (val_check).
2. Giây mỗi epoch của SimGCL, KGIN (Bảng 2.38, 2.39) từ result.json của các lần chạy Kaggle (kaggle_pkg/ket_qua).
3. Số của Bảng 2.31, 2.32, 2.35 (dòng LightGCN) trong docs/CHANGELOG.md, docs/STATUS.md của repo nộp.
Chạy: ai\\.venv\\Scripts\\python.exe -X utf8 d6_kiem_le.py <thư mục log> <nhãn>
"""
import json, re, statistics, sys
from pathlib import Path
DS = Path(r"E:\DATN\kaggle_pkg\pipeline_v4\camera-store-pipeline-data")
KP = Path(r"E:\DATN\kaggle_pkg\ket_qua")
DOC = Path(__file__).resolve().parents[4] / "docs"
out_dir, nhan = Path(sys.argv[1]), sys.argv[2]
LOG = open(out_dir / f"d6_kiem_le_{nhan}.log", "w", encoding="utf-8")
p = lambda *a: print(*a, file=LOG)
tb = json.loads((DS / "v3_tb_tong_hop_baseline.json").read_text(encoding="utf-8"))
p("1. val_check (NDCG@20 val) theo mô hình:")
for k, v in tb["val_check"].items():
    xs = {s: d for s, d in v.items()}
    keys = sorted({kk for d in xs.values() for kk in d})
    for kk in keys:
        vals = [d[kk] for d in xs.values() if isinstance(d.get(kk), (int, float))]
        if vals:
            p(f"   {k:28s} {kk:14s} n={len(vals)} TB={statistics.mean(vals):.5f} ĐLC={statistics.stdev(vals) if len(vals) > 1 else 0:.5f}")
p("\n2. giây / epoch trong result.json (Kaggle):")
for f in sorted(KP.glob("*/results/*/result.json")):
    if not re.search(r"simgcl_e1_lam3e-05|kgin_hops1|ultragcn_g1|bprmf_l2-1e-05", f.parent.name):
        continue
    r = json.loads(f.read_text(encoding="utf-8"))
    ks = {k: r[k] for k in r if "sec" in k.lower() or "time" in k.lower()}
    p(f"   {f.parent.parent.parent.name}/{f.parent.name}: " + json.dumps({k: (round(v, 2) if isinstance(v, float) else v) for k, v in ks.items() if not isinstance(v, (list, dict))}, ensure_ascii=False)[:300])
p("\n3. Số của Bảng 2.31, 2.32, 2.35 trong CHANGELOG/STATUS (dạng Việt):")
t = (DOC / "CHANGELOG.md").read_text(encoding="utf-8") + (DOC / "STATUS.md").read_text(encoding="utf-8")
for so in ["0,88–0,93", "2,43–2,46", "6,31–6,34", "77,2–78,0", "0,0374–0,0380", "2,39–3,41", "1,81–2,00", "4,58–5,34",
           "93,5–94,0", "0,0318–0,0350", "+0,0077", "−0,0100", "+0,0265", "+0,0055", "−0,0885", "−0,1139", "−0,0619",
           "0,04044", "+0,0048", "−0,0037", "+0,0136", "0,04040", "0,04053", "0,04046", "0,1315", "+0,0105", "−0,0183",
           "+0,0393", "0,1415", "+0,0156", "+0,0443", "0,1280", "−0,0085", "−0,0338", "+0,0169", "0,957", "2,40", "1,13"]:
    i = t.find(so)
    alt = so.replace("−", "-")
    j = t.find(alt) if i < 0 else i
    ctx = t[max(0, j - 80): j + 40].replace("\n", " ") if j >= 0 else ""
    p(f"   {so:16s} {'CÓ' if j >= 0 else 'KHÔNG'}  {ctx[:150]}")
LOG.close()
