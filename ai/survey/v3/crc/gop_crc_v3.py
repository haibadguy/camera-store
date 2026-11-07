"""gop_crc_v3.py -- Gộp CRC v3 qua seed, CHỈ đọc summary_s<seed>.json đã lưu (không torch, không dữ liệu).

Dùng sau khi b4 chạy từng seed bằng run_crc_v3.py --seed-only (kế hoạch chấm test 8.5). Mỗi file seed phải đủ các
phần (SEED_KEYS); thiếu seed nào là dừng, không gộp thiếu. Code gộp ở crc_gop.py (tách nguyên văn từ run_crc_v3).
Ra (tên mới mỗi lần, không ghi đè): <out-dir>/summary_gop_<stamp>.json và gop_<stamp>.log.

  python gop_crc_v3.py --out-dir results/v3/crc/run_crc_v3_final_lan3 --seeds 1 2 3 4 5
"""
import argparse
import hashlib
import json
import subprocess
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
sys.path.insert(0, str(HERE))
import crc_gop as G  # noqa: E402

SEED_KEYS = ("name", "H0", "H_size", "sim_L_norm0", "deploy", "policies_val", "variability", "test", "seconds")

ap = argparse.ArgumentParser()
ap.add_argument("--out-dir", required=True)
ap.add_argument("--seeds", type=int, nargs="+", default=[1, 2, 3, 4, 5])
args = ap.parse_args()
OUT = (ROOT / args.out_dir) if not Path(args.out_dir).is_absolute() else Path(args.out_dir)
STAMP = time.strftime("%Y%m%d_%H%M%S")
while (OUT / f"gop_{STAMP}.log").exists():      # không ghi đè log cũ
    time.sleep(1.1)
    STAMP = time.strftime("%Y%m%d_%H%M%S")
LOGP = OUT / f"gop_{STAMP}.log"
LOG = open(LOGP, "w", encoding="utf-8")


def log(*a):
    s = " ".join(str(x) for x in a)
    print(s, flush=True)
    LOG.write(s + "\n")
    LOG.flush()


def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def git_state():
    def g(*c):
        return subprocess.run(["git", *c], cwd=ROOT, capture_output=True, text=True).stdout.strip()
    return {"head": g("rev-parse", "HEAD"), "dirty": bool(g("status", "--porcelain", "--untracked-files=no"))}


git = git_state()
log(f"gop_crc_v3.py | {STAMP} | git {git} | crc_gop sha256 {sha(HERE / 'crc_gop.py')[:12]} | thư mục {OUT}")
results, files, bad = {}, {}, []
for s in args.seeds:
    p = OUT / f"summary_s{s}.json"
    if not p.exists():
        bad.append(f"seed {s}: thiếu {p.name}")
        continue
    d = json.loads(p.read_text(encoding="utf-8"))
    miss = [k for k in SEED_KEYS if k not in d] + ([] if "policies" in d.get("test", {}) else ["test.policies"])
    if miss:
        bad.append(f"seed {s}: {p.name} thiếu {miss}")
        continue
    if d["name"] != f"LightGCN v3 seed {s}":
        bad.append(f"seed {s}: name = {d['name']!r}")
        continue
    results[f"s{s}"] = d
    files[f"s{s}"] = {"file": p.name, "sha256": sha(p)}
    log(f"  seed {s}: {p.name} sha256 {files[f's{s}']['sha256'][:12]} | |H| {d['H_size']} | {d['seconds']} s")
if bad:
    for b in bad:
        log("THIẾU/HỎNG:", b)
    log("KHÔNG GỘP (thiếu seed). EXIT 1")
    LOG.close()
    sys.exit(1)

agg = G.aggregate(results, log)
fo = OUT / f"summary_gop_{STAMP}.json"
assert not fo.exists()
fo.write_text(json.dumps({"stamp": STAMP, "git": git, "args": vars(args), "seed_files": files, "seeds": results,
                          "aggregate": agg}, ensure_ascii=False, indent=1), encoding="utf-8")
log(f"\n-> {fo}\n-> {LOGP}")
LOG.close()
