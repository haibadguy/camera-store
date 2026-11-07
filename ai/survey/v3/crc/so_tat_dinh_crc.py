"""so_tat_dinh_crc.py -- Kiểm tất định CRC v3 seed 1 (kế hoạch chấm test 8.5).

Seed 1 đã chạy ở 2 lần b4 cũ (đều chết vì access violation, nhưng seed 1 xong ở lần 2):
  lan1 results/v3/crc/run_crc_v3_final_20261108_014609/run.log   (dừng sau lần triển khai seed 1)
  lan2 results/v3/crc/run_crc_v3_final_20261108_015743/run.log + summary_s1.json (đủ seed 1)
Lần mới (run_crc_v3.py --seed-only 1) phải ra GIỐNG HỆT:
  (a) summary_s1.json mới == lan2 summary_s1.json, so chính xác mọi giá trị (số thực so ==), chỉ bỏ khóa "seconds";
  (b) đoạn log seed 1 (từ "nhúng v3 seed 1" tới hết phép kiểm test) mới == lan2, và lan1 là phần đầu của đoạn mới.
      Chuẩn hóa trước khi so: thời gian "<số>.<số> s" -> "<t> s"; bỏ dòng "[RAM" (lan1 có đo RAM, lan2/lần mới không),
      dòng "[canh chuỗi", dòng trống cuối.
Khác ở bất kỳ đâu -> EXIT 1. Log ra <out-dir>/tat_dinh_s1_<stamp>.log (tên mới mỗi lần).
"""
import argparse
import json
import re
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[4]
CRC = ROOT / "results" / "v3" / "crc"
LAN1 = CRC / "run_crc_v3_final_20261108_014609"
LAN2 = CRC / "run_crc_v3_final_20261108_015743"

ap = argparse.ArgumentParser()
ap.add_argument("--out-dir", required=True)
args = ap.parse_args()
OUT = (ROOT / args.out_dir) if not Path(args.out_dir).is_absolute() else Path(args.out_dir)
STAMP = time.strftime("%Y%m%d_%H%M%S")
while (OUT / f"tat_dinh_s1_{STAMP}.log").exists():      # không ghi đè log cũ
    time.sleep(1.1)
    STAMP = time.strftime("%Y%m%d_%H%M%S")
LOGP = OUT / f"tat_dinh_s1_{STAMP}.log"
LOG = open(LOGP, "w", encoding="utf-8")


def log(*a):
    s = " ".join(str(x) for x in a)
    print(s, flush=True)
    LOG.write(s + "\n")
    LOG.flush()


def diff_json(a, b, path, out):
    if isinstance(a, dict) and isinstance(b, dict):
        for k in sorted(set(a) | set(b)):
            if path == "" and k == "seconds":
                continue
            if k not in a or k not in b:
                out.append(f"{path}/{k}: chỉ có ở {'mới' if k in a else 'lan2'}")
            else:
                diff_json(a[k], b[k], f"{path}/{k}", out)
    elif isinstance(a, list) and isinstance(b, list):
        if len(a) != len(b):
            out.append(f"{path}: độ dài {len(a)} != {len(b)}")
        for i, (x, y) in enumerate(zip(a, b)):
            diff_json(x, y, f"{path}[{i}]", out)
    elif not (a == b or (a != a and b != b)):          # NaN == NaN coi là bằng
        out.append(f"{path}: mới {a!r} != lan2 {b!r}")


TIME = re.compile(r"\d+\.\d+ ?s\b")


def section(p):
    """Đoạn seed 1: từ dòng 'nhúng v3 seed 1:' tới trước 'nhúng v3 seed 2' / '-> ' / 'seed 1 xong' / hết file."""
    lines = p.read_text(encoding="utf-8").splitlines()
    i0 = next(i for i, x in enumerate(lines) if x.startswith("nhúng v3 seed 1:"))
    out = []
    for x in lines[i0:]:
        if x.startswith(("nhúng v3 seed 2", "-> ", "seed 1 xong")):
            break
        if "[RAM" in x or "[canh chuỗi" in x:
            continue
        out.append(TIME.sub("<t> s", x.rstrip()))
    while out and out[-1] == "":
        out.pop()
    return out


log(f"so_tat_dinh_crc.py | {STAMP} | thư mục mới {OUT}")
ok = True

# (a) JSON
fn, f2 = OUT / "summary_s1.json", LAN2 / "summary_s1.json"
a, b = json.loads(fn.read_text(encoding="utf-8")), json.loads(f2.read_text(encoding="utf-8"))
d = []
diff_json(a, b, "", d)
log(f"\n(a) {fn} so với {f2} (bỏ 'seconds': mới {a.get('seconds')} s, lan2 {b.get('seconds')} s)")
if d:
    ok = False
    log(f"  KHÁC {len(d)} chỗ:")
    for x in d[:50]:
        log("   ", x)
else:
    log("  GIỐNG HỆT (mọi khóa, mọi giá trị)")

# (b) log: lấy log seed 1 mới nhất đã chạy XONG (có dòng '-> ...summary_s1.json')
cands = sorted(p for p in OUT.glob("run_s1_*.log") if "summary_s1.json" in p.read_text(encoding="utf-8"))
assert cands, "chưa có log seed 1 nào chạy xong"
newlog = cands[-1]
sn, s2, s1 = section(newlog), section(LAN2 / "run.log"), section(LAN1 / "run.log")
log(f"\n(b) đoạn log seed 1 (chuẩn hóa thời gian, bỏ [RAM / [canh chuỗi): mới {newlog.name} {len(sn)} dòng | "
    f"lan2 {len(s2)} dòng | lan1 {len(s1)} dòng (lan1 dừng sau lần triển khai)")
for nm, ref, prefix in (("lan2", s2, False), ("lan1", s1, True)):
    cmp = sn[:len(ref)] if prefix else sn
    if cmp == ref and (prefix or len(sn) == len(ref)):
        log(f"  mới vs {nm}: GIỐNG HỆT{' (lan1 là phần đầu, ' + str(len(ref)) + ' dòng)' if prefix else ''}")
    else:
        ok = False
        bad = [i for i in range(max(len(cmp), len(ref)))
               if i >= len(cmp) or i >= len(ref) or cmp[i] != ref[i]]
        log(f"  mới vs {nm}: KHÁC ở {len(bad)} dòng; 5 dòng đầu:")
        for i in bad[:5]:
            log(f"    dòng {i + 1}: mới  {cmp[i] if i < len(cmp) else '<hết>'}")
            log(f"    dòng {i + 1}: {nm} {ref[i] if i < len(ref) else '<hết>'}")

log(f"\nKẾT LUẬN: {'ĐẠT — seed 1 tất định (giống hệt 2 lần cũ)' if ok else 'KHÔNG ĐẠT'} | log {LOGP}")
LOG.close()
sys.exit(0 if ok else 1)
