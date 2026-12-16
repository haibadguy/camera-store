# -*- coding: utf-8 -*-
"""Phiên D, tiếp (16/12/2026): đếm tỉ lệ người có thân có sản phẩm cần đoán (R_test, cũng đếm R_val) theo loại
sản phẩm, cho câu "77% người có thân có sản phẩm cần đoán là phụ kiện" ở 2.7.2. Chỉ đọc.
Đầu vào: out/ của notebook Kaggle version 12 (kmain_out_v11): M1_train.txt, M1_val.txt, M1_test.txt (Tập tương tác),
M2_bang_thuoc_tinh.csv (cột loại), M3_body_index.json (537 thân của M).
"Người có thân" theo chương: có ít nhất một sản phẩm loại 'than' trong R_train (đếm cả hai định nghĩa: mọi thân,
và chỉ thân thuộc M), phải ra 10.406.
Chạy: ai\\.venv\\Scripts\\python.exe -X utf8 d10_dem_phu_kien.py <thư mục log> <nhãn>"""
import csv, hashlib, json, sys
from collections import Counter
from pathlib import Path
O = Path(r"E:\DATN\kaggle_pkg\pipeline_v4\kmain_out_v11\out")
out_dir, nhan = Path(sys.argv[1]), sys.argv[2]
LOG = open(out_dir / f"d10_dem_phu_kien_{nhan}.log", "w", encoding="utf-8")
p = lambda *a: print(*a, file=LOG)
for n in ("M1_train.txt", "M1_val.txt", "M1_test.txt", "M2_bang_thuoc_tinh.csv", "M3_body_index.json"):
    p(f"{n}: sha256 {hashlib.sha256((O / n).read_bytes()).hexdigest()[:16]}")
def doc(n):
    d = {}
    for l in (O / n).read_text(encoding="utf-8").split("\n"):
        if l.strip():
            x = list(map(int, l.split())); d[x[0]] = x[1:]
    return d
tr, va, te = doc("M1_train.txt"), doc("M1_val.txt"), doc("M1_test.txt")
rows = list(csv.DictReader(open(O / "M2_bang_thuoc_tinh.csv", encoding="utf-8-sig")))
loai = {int(r["iid"]): r["loại"] for r in rows}
asin = {int(r["iid"]): r["parent_asin"] for r in rows}
bidx = json.loads((O / "M3_body_index.json").read_text(encoding="utf-8"))
than_M = {i for i, a in asin.items() if a in bidx}
p(f"số người: train {len(tr)}, val {len(va)}, test {len(te)}; thân (loại 'than') {sum(v == 'than' for v in loai.values())}; thân trong M {len(than_M)}")
for ten, cothan in (("có thân bất kỳ trong R_train", lambda u: any(loai[i] == "than" for i in tr[u])),
                    ("có thân thuộc M trong R_train", lambda u: any(i in than_M for i in tr[u]))):
    us = [u for u in tr if cothan(u)]
    p(f"\n== Người {ten}: {len(us)}")
    for tap, d in (("R_test", te), ("R_val", va)):
        c = Counter(loai[d[u][0]] for u in us)
        tong = sum(c.values())
        p(f"   {tap}: " + "; ".join(f"{k} {v} ({v / tong:.1%})" for k, v in c.most_common()))
LOG.close()
