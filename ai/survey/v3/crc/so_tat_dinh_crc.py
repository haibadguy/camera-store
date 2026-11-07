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

Quyết định nhóm 08/11 (kế hoạch 8.5): lệch <= 1 bước float32 ở các phân vị /cos_dist/ (bảng mô tả) được CHẤP NHẬN,
ghi riêng; mọi chỗ lệch khác vẫn KHÔNG ĐẠT. --bo-khoa variability: bỏ phần độ dao động (JSON + các dòng độ dao động
trong log) khi so với lần chạy trước quy tắc "bỏ lần rút rỗng".
"""
import argparse
import json
import re
import sys
import time
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[4]
CRC = ROOT / "results" / "v3" / "crc"
LAN1 = CRC / "run_crc_v3_final_20261108_014609"
LAN2 = CRC / "run_crc_v3_final_20261108_015743"

ap = argparse.ArgumentParser()
ap.add_argument("--out-dir", required=True)
ap.add_argument("--ref-dir", action="append", default=[],
                help="(08/11) thư mục --seed-only đã có (vd lan3): seed nào có ở cả hai thì so JSON + đoạn log như (a)/(b)")
ap.add_argument("--bo-khoa", action="append", default=[], help="khóa cấp 1 bỏ qua khi so (vd variability)")
args = ap.parse_args()
BO = set(args.bo_khoa)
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
            if path == "" and (k == "seconds" or k in BO):
                continue
            if k not in a or k not in b:
                out.append(f"{path}/{k}: chỉ có ở {'mới' if k in a else 'tham chiếu'}")
            else:
                diff_json(a[k], b[k], f"{path}/{k}", out)
    elif isinstance(a, list) and isinstance(b, list):
        if len(a) != len(b):
            out.append(f"{path}: độ dài {len(a)} != {len(b)}")
        for i, (x, y) in enumerate(zip(a, b)):
            diff_json(x, y, f"{path}[{i}]", out)
    elif not (a == b or (a != a and b != b)):          # NaN == NaN coi là bằng
        if (path.startswith("/cos_dist/") and isinstance(a, float) and isinstance(b, float)
                and abs(a - b) <= float(np.spacing(np.float32(max(abs(a), abs(b)))))):
            ACCEPT.append(f"{path}: {a!r} / {b!r} (lệch {abs(a - b):.3e} <= 1 bước float32)")
            return
        out.append(f"{path}: mới {a!r} != tham chiếu {b!r}")
        if isinstance(a, (int, float)) and isinstance(b, (int, float)) and not isinstance(a, bool):
            NUMS.append((abs(a - b), abs(a - b) / max(abs(a), abs(b)), path))


ACCEPT = []    # lệch <= 1 bước float32 ở /cos_dist/: chấp nhận theo quyết định nhóm 08/11, chỉ ghi lại
NUMS = []      # (lệch tuyệt đối, lệch tương đối, đường dẫn) của các giá trị số khác nhau — chỉ để BÁO, không nới tiêu chí


def report_nums(tag):
    """Kaggle 08/11: khác máy thì có thể lệch ở mức số thực -> báo độ lệch; vẫn KHÔNG ĐẠT (không tự chấp nhận)."""
    if NUMS:
        ma, mr = max(NUMS), max(NUMS, key=lambda x: x[1])
        log(f"  [{tag}] độ lệch số: {len(NUMS)} giá trị khác; lệch tuyệt đối lớn nhất {ma[0]:.3e} ({ma[2]}); "
            f"lệch tương đối lớn nhất {mr[1]:.3e} ({mr[2]})")
    NUMS.clear()
    if ACCEPT:
        log(f"  [{tag}] CHẤP NHẬN (quyết định 08/11) {len(ACCEPT)} chỗ lệch <= 1 bước float32 ở cos_dist:")
        for x in ACCEPT:
            log("     ", x)
    ACCEPT.clear()


TIME = re.compile(r"\d+\.\d+ ?s\b")


def section(p, s=1):
    """Đoạn seed s: từ dòng 'nhúng v3 seed s:' tới trước 'nhúng v3 seed s+1' / '-> ' / 'seed s xong' / hết file."""
    lines = p.read_text(encoding="utf-8").splitlines()
    i0 = next(i for i, x in enumerate(lines) if x.startswith(f"nhúng v3 seed {s}:"))
    out, in_var = [], False
    for x in lines[i0:]:
        if x.startswith((f"nhúng v3 seed {s + 1}", "-> ", f"seed {s} xong")):
            break
        if "variability" in BO:                 # bỏ khối "== ĐỘ DAO ĐỘNG ..." tới dòng trống
            if x.startswith("== ĐỘ DAO ĐỘNG"):
                in_var = True
            if in_var:
                in_var = x.strip() != ""
                if in_var:
                    continue
        if "[RAM" in x or "[canh chuỗi" in x:
            continue
        out.append(TIME.sub("<t> s", x.rstrip()))
    while out and out[-1] == "":
        out.pop()
    return out


log(f"so_tat_dinh_crc.py | {STAMP} | thư mục mới {OUT} | bỏ khóa {sorted(BO)}")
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
    log("  GIỐNG HỆT (mọi khóa, mọi giá trị; trừ các chỗ ghi CHẤP NHẬN nếu có)")
report_nums("seed 1 vs lan2")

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



def done_log(d, s):
    """Log seed s mới nhất đã chạy XONG trong thư mục --seed-only (có dòng '-> ...summary_s<s>.json')."""
    c = sorted(p for p in d.glob(f"run_s{s}_*.log") if f"summary_s{s}.json" in p.read_text(encoding="utf-8"))
    return c[-1] if c else None


# (c) so với các thư mục tham chiếu (vd lan3, chạy trước khi đổi số luồng): mọi seed có ở cả hai
for rd in args.ref_dir:
    rd = (ROOT / rd) if not Path(rd).is_absolute() else Path(rd)
    seeds = sorted(int(q.stem[len("summary_s"):]) for q in rd.glob("summary_s*.json")
                   if q.stem[len("summary_s"):].isdigit() and (OUT / q.name).exists())
    log(f"\n(c) so với {rd.name}: seed có ở cả hai {seeds}")
    if not seeds:
        ok = False
        log("  không có seed chung -> KHÔNG ĐẠT")
    for s in seeds:
        a = json.loads((OUT / f"summary_s{s}.json").read_text(encoding="utf-8"))
        b = json.loads((rd / f"summary_s{s}.json").read_text(encoding="utf-8"))
        d = []
        diff_json(a, b, "", d)
        ln, lr = done_log(OUT, s), done_log(rd, s)
        sa, sb = section(ln, s), section(lr, s)
        same_log = sa == sb
        ok = ok and not d and same_log
        log(f"  seed {s}: JSON {'GIỐNG HỆT' if not d else f'KHÁC {len(d)} chỗ'} (bỏ 'seconds': {a['seconds']} / "
            f"{b['seconds']} s) | đoạn log ({ln.name} {len(sa)} dòng / {lr.name} {len(sb)} dòng) "
            f"{'GIỐNG HỆT' if same_log else 'KHÁC'}")
        for x in d[:20]:
            log("   ", x)
        report_nums(f"seed {s} vs {rd.name}")
        if not same_log:
            for i in [i for i in range(max(len(sa), len(sb))) if i >= len(sa) or i >= len(sb) or sa[i] != sb[i]][:5]:
                log(f"    dòng {i + 1}: mới {sa[i] if i < len(sa) else '<hết>'}")
                log(f"    dòng {i + 1}: ref {sb[i] if i < len(sb) else '<hết>'}")

log(f"\nKẾT LUẬN: {'ĐẠT — tất định (giống hệt các lần cũ)' if ok else 'KHÔNG ĐẠT'} | log {LOGP}")
LOG.close()
sys.exit(0 if ok else 1)
