# -*- coding: utf-8 -*-
"""B1 (16/12/2026): tìm vài từ khóa không ra kết quả, mô phỏng SanPhamDAO.timKiem như b1_lay_so.py mục [5].
CHỈ ĐỌC tblSanPham.csv của repo (đã kiểm sha256 ở b1_lay_so lan3).
Chạy: E:/DATN/camera-store/ai/.venv/Scripts/python.exe -I -X utf8 b1_tim_khong_ra.py <log mới>
"""
import csv
import hashlib
import pathlib
import sys

CSV = pathlib.Path(__file__).resolve().parents[4] / "results/csdl/du_lieu_csdl_v1/tblSanPham.csv"
SHA = "4f986a76af140d6d9086e6a9b8a65dd6398b3f9f7c3ed9d559109d69b8c00548"  # csdl_manifest.json
log = pathlib.Path(sys.argv[1])
if log.exists():
    sys.exit("log đã có, không ghi đè")
out = open(log, "w", encoding="utf-8")


def p(*a):
    s = " ".join(str(x) for x in a)
    print(s)
    out.write(s + "\n")


h = hashlib.sha256(CSV.read_bytes()).hexdigest()
p("tblSanPham.csv sha256", h, "khớp manifest =", h == SHA)
sp = []
with open(CSV, encoding="utf-8", newline="") as f:
    for r in csv.DictReader(f):
        sp.append((int(r["id"]), r["ten"], r["loai"]))


def tim(tu_khoa, loai):
    tu = [t for t in tu_khoa.strip().lower().split() if t]
    return sorted((s for s in sp if all(t in s[1].lower() for t in tu) and (not loai or s[2] == loai)),
                  key=lambda s: s[0])


for tk, lo in (("d3100", "than"), ("d3101", "than"), ("d3100x", "than"), ("nikon z9", "than"),
               ("nikon 35mm 1.8g", "ong"), ("nikon 36mm", "ong"), ("canon 35mm 1.8g", "ong"),
               ("nikon 35mm", "ong"), ("nikon 35mm", "")):
    kq = tim(tk, lo)
    p(f"từ khóa '{tk}', loại '{lo or 'tất cả'}': {len(kq)} sản phẩm")
    for s in kq[:3]:
        p(f"   id {s[0]} | {s[2]} | {s[1]}")
out.close()
