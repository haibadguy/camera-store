"""so_do_dao_dong.py -- So CRC v3 sau quy tắc "bỏ lần rút rỗng" (08/11, kế hoạch chấm test 8.5) với lần chạy trước đó.

  --moi: thư mục --seed-only mới (summary_s1..5.json có n_bo); --cu: thư mục lần trước (Kaggle lần 1).
Tiêu chí:
  1. mọi khóa ngoài "variability" và "seconds" phải GIỐNG HỆT (so ==);
  2. trong "variability", α nào có 0 lần bỏ (cả A và C) thì các trường cũ phải GIỐNG HỆT;
  3. α có lần bỏ: liệt kê số cũ -> mới, số lần bỏ / số lần, > 1 % -> HẠN CHẾ.
Khác ở (1) hoặc (2) -> EXIT 1. Log: <moi>/so_do_dao_dong_<stamp>.log (tên mới, không ghi đè). Chỉ đọc JSON.
"""
import argparse
import json
import sys
import time
from pathlib import Path

OLD_FIELDS = ("lamA_p5", "lamA_p50", "lamA_p95", "riskA_mean", "se_cluster", "riskA_max_h", "frac_over", "pass_",
              "riskC_mean", "lamC_p50")

ap = argparse.ArgumentParser()
ap.add_argument("--moi", required=True)
ap.add_argument("--cu", required=True)
ap.add_argument("--seeds", type=int, nargs="+", default=[1, 2, 3, 4, 5])
a = ap.parse_args()
NEW, OLD = Path(a.moi), Path(a.cu)
STAMP = time.strftime("%Y%m%d_%H%M%S")
while (NEW / f"so_do_dao_dong_{STAMP}.log").exists():
    time.sleep(1.1)
    STAMP = time.strftime("%Y%m%d_%H%M%S")
LOG = open(NEW / f"so_do_dao_dong_{STAMP}.log", "w", encoding="utf-8")


def log(*x):
    s = " ".join(str(v) for v in x)
    print(s, flush=True)
    LOG.write(s + "\n")
    LOG.flush()


def same(x, y):
    return x == y or (isinstance(x, float) and isinstance(y, float) and x != x and y != y)


def diff(x, y, path, out):
    if isinstance(x, dict) and isinstance(y, dict):
        for k in sorted(set(x) | set(y)):
            if k not in x or k not in y:
                out.append(f"{path}/{k}: chỉ có ở {'mới' if k in x else 'cũ'}")
            else:
                diff(x[k], y[k], f"{path}/{k}", out)
    elif isinstance(x, list) and isinstance(y, list):
        if len(x) != len(y):
            out.append(f"{path}: độ dài {len(x)} != {len(y)}")
        for i, (p, q) in enumerate(zip(x, y)):
            diff(p, q, f"{path}[{i}]", out)
    elif not same(x, y):
        out.append(f"{path}: mới {x!r} != cũ {y!r}")


log(f"so_do_dao_dong.py | {STAMP} | mới {NEW} | cũ {OLD}")
ok = True
for s in a.seeds:
    n = json.loads((NEW / f"summary_s{s}.json").read_text(encoding="utf-8"))
    o = json.loads((OLD / f"summary_s{s}.json").read_text(encoding="utf-8"))
    d = []
    diff({k: v for k, v in n.items() if k not in ("variability", "seconds")},
         {k: v for k, v in o.items() if k not in ("variability", "seconds")}, "", d)
    ok &= not d
    log(f"\nseed {s}: ngoài variability: {'GIỐNG HỆT' if not d else f'KHÁC {len(d)} chỗ'}")
    for x in d[:30]:
        log("   ", x)
    for k, v in n["variability"].items():
        ov = o["variability"][k]
        bo = f"bỏ A {v['n_bo']}/{v['n_draws']}, C {v['n_boC']}/{v['n_drawsC']}"
        hc = v["n_bo"] > 0.01 * v["n_draws"] or v["n_boC"] > 0.01 * v["n_drawsC"]
        if v["n_bo"] == 0 and v["n_boC"] == 0:
            bad = [f for f in OLD_FIELDS if not same(v[f], ov[f])]
            ok &= not bad
            log(f"  [{k}] {bo} -> các trường cũ {'GIỐNG HỆT' if not bad else 'KHÁC: ' + str(bad)}")
        else:
            ch = " ; ".join(f"{f} {ov[f]!r} -> {v[f]!r}" for f in OLD_FIELDS if not same(v[f], ov[f]))
            log(f"  [{k}] {bo}{' -> HẠN CHẾ (> 1%)' if hc else ''} | đổi: {ch or '(không đổi)'}")
log(f"\nKẾT LUẬN: {'ĐẠT' if ok else 'KHÔNG ĐẠT'} (ngoài variability giống hệt; α không bỏ lần nào giống hệt)")
LOG.close()
sys.exit(0 if ok else 1)
