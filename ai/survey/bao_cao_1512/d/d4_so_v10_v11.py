# -*- coding: utf-8 -*-
"""Phiên D (16/12/2026): liệt kê mọi dòng stdout khác nhau giữa notebook Kaggle version 10 và
version 12 (= mã v11 của repo, log kmain_out_v11), rồi đánh dấu dòng nào chứa số mà chương 2 v5 dẫn.
Chỉ đọc. Chạy: ai\\.venv\\Scripts\\python.exe -X utf8 d4_so_v10_v11.py <thư mục log> <nhãn>
"""
import difflib
import json
import re
import sys
from pathlib import Path

K = Path(r"E:\DATN\kaggle_pkg\pipeline_v4")
CH = Path(r"E:\DATN\baocao\do_an\chuong_2_v5.md")
out_dir = Path(sys.argv[1])
nhan = sys.argv[2]
LOG = open(out_dir / f"d4_so_v10_v11_{nhan}.log", "w", encoding="utf-8")


def p(*a):
    print(*a, file=LOG)


def stdout(v):
    d = json.loads((K / f"kmain_out_{v}" / "camera-store-pipeline.log").read_text(encoding="utf-8"))
    return "".join(x["data"] for x in d if x.get("stream_name") == "stdout").splitlines()


a = stdout("v10")
b = [l for l in stdout("v11") if not l.startswith("  + file:")]
p(f"v10 {len(a)} dòng; v11 (bỏ dòng '+ file:') {len(b)} dòng")

ch = CH.read_text(encoding="utf-8").split("## Tài liệu tham khảo")[0]
# số của chương dạng máy để so: 0,53632 -> 0.53632; 61,8 -> 61.8
so_ch = set()
for m in re.finditer(r"(?<![\d,.])(\d{1,3}(?:\.\d{3})+|\d+)(?:,(\d+))?", ch):
    n = m.group(1).replace(".", "")
    so_ch.add(n + ("." + m.group(2) if m.group(2) else ""))

sm = difflib.SequenceMatcher(a=a, b=b, autojunk=False)
n = 0
for tag, i1, i2, j1, j2 in sm.get_opcodes():
    if tag == "equal":
        continue
    n += 1
    p(f"\n-- khác #{n} ({tag}) v10 dòng {i1 + 1}–{i2}, v11 dòng {j1 + 1}–{j2}")
    for l in a[i1:i2]:
        so = [x for x in re.findall(r"\d+(?:\.\d+)?", l.replace(",", "")) if x in so_ch and len(x) >= 3]
        p(f"   v10: {l[:220]}" + (f"   <- số có trong chương: {so}" if so else ""))
    for l in b[j1:j2]:
        p(f"   v11: {l[:220]}")
p(f"\nTổng số đoạn khác: {n}")

# file out/ chung khác nhau (csv nhỏ)
p("\nFile out/ chung, khác byte:")
for f in sorted((K / "kmain_out_v10" / "out").glob("*")):
    g = K / "kmain_out_v11" / "out" / f.name
    if f.is_file() and g.exists() and f.read_bytes() != g.read_bytes():
        p(f"   {f.name}")
        if f.suffix == ".csv":
            for x, y in zip(f.read_text(encoding="utf-8-sig").splitlines(), g.read_text(encoding="utf-8-sig").splitlines()):
                if x != y:
                    p(f"      v10: {x[:200]}\n      v11: {y[:200]}")
LOG.close()
