# -*- coding: utf-8 -*-
"""Phiên D (16/12/2026): kiểm Gói mô hình bản 9/10/11 và vài số lẻ của chương 2, chỉ đọc.

1. So sha256 từng file trong out/goi_mo_hinh của kmain_out_v9, v10, v11 và với embeddings.npz
   mà dịch vụ dùng (results/service/emb_v3_s1_goi của repo nộp).
2. Đếm số ống trong M có ít nhất một nhãn mục đích (chương: 787 / 1.033).
3. In các dòng Bảng thuộc tính (out/M2_bang_thuoc_tinh.csv bản 10) của 6 sản phẩm ở Bảng 2.5.
4. In pairs_by_rule của mount_compat_stats.json trong gói bản 10 (Bảng 2.8).

Chạy: ai\\.venv\\Scripts\\python.exe -X utf8 d3_goi_va_so_le.py <thư mục log> <nhãn>
"""
import csv
import hashlib
import json
import sys
from pathlib import Path

K = Path(r"E:\DATN\kaggle_pkg\pipeline_v4")
SV = Path(__file__).resolve().parents[4] / "results" / "service" / "emb_v3_s1_goi"
out_dir = Path(sys.argv[1])
nhan = sys.argv[2]
LOG = open(out_dir / f"d3_goi_va_so_le_{nhan}.log", "w", encoding="utf-8")


def p(*a):
    print(*a, file=LOG)


def sha(f):
    h = hashlib.sha256()
    with open(f, "rb") as fh:
        for b in iter(lambda: fh.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


# 1. Gói mô hình
goi = {v: K / f"kmain_out_{v}" / "out" / "goi_mo_hinh" for v in ("v9", "v10", "v11")}
ten = sorted(set().union(*[{f.name for f in d.iterdir()} for d in goi.values()]))
p("1. Gói mô hình: sha256 (16 ký tự) theo bản; '=' là trùng bản 9")
khac = {}
for t in ten:
    s = {v: (sha(goi[v] / t)[:16] if (goi[v] / t).exists() else "—") for v in goi}
    dau = " ".join(f"{v}:{'=' if s[v] == s['v9'] else s[v]}" for v in ("v10", "v11"))
    p(f"   {t:40s} v9:{s['v9']} {dau}")
    if s["v10"] != s["v9"] or s["v11"] != s["v9"]:
        khac[t] = s
p(f"   File khác nhau giữa ba bản: {list(khac)}")
for t in ("meta.json",):
    for v in goi:
        m = json.loads((goi[v] / t).read_text(encoding="utf-8"))
        p(f"   {v} meta.json created = {m.get('created')}")
for t in ("embeddings.npz", "meta.json", "manifest.json"):
    if (SV / t).exists():
        s = sha(SV / t)[:16]
        trung = [v for v in goi if (goi[v] / t).exists() and sha(goi[v] / t)[:16] == s]
        p(f"   Dịch vụ (repo nộp) {t}: {s} trùng bản {trung}")
gn = json.loads((SV / "goi_noi_dung.json").read_text(encoding="utf-8"))
p(f"   goi_noi_dung.json của dịch vụ ghi goi_dir = {gn.get('goi_dir')}")

# 2. Số ống trong M có nhãn mục đích
o10 = K / "kmain_out_v10" / "out"
lens_idx = json.loads((o10 / "M3_lens_index.json").read_text(encoding="utf-8"))
p(f"\n2. M3_lens_index.json: kiểu {type(lens_idx).__name__}, {len(lens_idx)} phần tử; mẫu: {str(lens_idx)[:200]}")
rows = list(csv.DictReader(open(o10 / "M2_bang_thuoc_tinh.csv", encoding="utf-8-sig")))
p(f"   M2_bang_thuoc_tinh.csv: {len(rows)} dòng; cột: {list(rows[0].keys())}")
cot_iid = list(rows[0].keys())[0]
cot_md = [c for c in rows[0] if "mục" in c or "muc" in c.lower()]
p(f"   cột mục đích: {cot_md}")
by_iid = {r[cot_iid]: r for r in rows}
by_asin = {r["parent_asin"]: r for r in rows}
iids = list(lens_idx.keys())            # khóa là parent_asin của ống
co_nhan = [a for a in iids if a in by_asin and by_asin[a][cot_md[0]].strip()]
p(f"   ống trong M tìm thấy trong Bảng thuộc tính: {sum(1 for a in iids if a in by_asin)}")
p(f"   ống trong M: {len(iids)}; có ít nhất một nhãn mục đích: {len(co_nhan)}")
ong_all = [r for r in rows if r.get("loại", r.get("loai", "")) == "ong"]
p(f"   mọi ống (1.339): có nhãn {sum(1 for r in ong_all if r[cot_md[0]].strip())} / {len(ong_all)}")

# 3. Dòng Bảng 2.5
p("\n3. Dòng Bảng thuộc tính của các sản phẩm ở Bảng 2.5 (tìm theo iid và theo tiêu đề):")
for i in ("9022", "155", "13212", "15485", "93"):
    p(f"   {by_iid.get(i)}")
for r in rows:
    tt = r.get("tiêu đề", "")
    if "Tamron AF 28-80" in tt and "Nikon" in tt:
        p(f"   {r}")

# 4. pairs_by_rule
st = json.loads((o10 / "goi_mo_hinh" / "mount_compat_stats.json").read_text(encoding="utf-8"))
p("\n4. mount_compat_stats.json (gói bản 10): pairs_by_rule")
for k, v in st["pairs_by_rule"].items():
    p(f"   {k:50s} {v:>8,}")
p(f"   tổng {sum(st['pairs_by_rule'].values()):,}; pairs_by_level {st.get('pairs_by_level')}")
LOG.close()
