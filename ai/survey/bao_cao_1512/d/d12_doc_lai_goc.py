# -*- coding: utf-8 -*-
"""Phiên D, tiếp (16/12/2026): đọc lại từ file kết quả gốc (E:\\DATN\\camera-store, chỉ đọc) các số của chương 2 v5
mà phiên D trước chỉ khớp với docs/STATUS.md hoặc docs/CHANGELOG.md: Bảng 2.6; 0,957 / 2,40 / 1,13 (2.7.2);
dòng LightGCN của Bảng 2.35; Bảng 2.32. Cách so như d5_doi_chieu_chat.py (làm tròn về số chữ số của chương).
Chạy: ai\\.venv\\Scripts\\python.exe -X utf8 d12_doc_lai_goc.py <thư mục log> <nhãn>"""
import re, sys
from decimal import Decimal, ROUND_HALF_UP
from pathlib import Path
CH = Path(r"E:\DATN\baocao\do_an\chuong_2_v5.md")
R = Path(r"E:\DATN\camera-store")
out_dir, nhan = Path(sys.argv[1]), sys.argv[2]
LOG = open(out_dir / f"d12_doc_lai_goc_{nhan}.log", "w", encoding="utf-8")
p = lambda *a: print(*a, file=LOG)
RE = re.compile(r"[-−+]?\d+(?:\.\d+)?(?:e[-+]?\d+)?")
def tap_so(files):
    s = {}
    for f in files:
        if not f.exists():
            p(f"   (thiếu {f})"); continue
        t = f.read_text(encoding="utf-8", errors="ignore")
        toks = [m.group(0) for m in RE.finditer(t)]
        toks += [m.group(0).replace(",", "") for m in re.finditer(r"(?<![\d.])\d{1,3}(?:,\d{3})+(?:\.\d+)?(?![\d])", t)]
        for tok in toks:
            try:
                d = abs(Decimal(tok.replace("−", "-")))
            except Exception:
                continue
            if not d.is_finite() or d.adjusted() > 15 or d.adjusted() < -12:
                continue
            dec = max(0, -d.as_tuple().exponent)
            for k in range(0, min(dec, 8) + 1):
                s.setdefault(k, set()).add(d.quantize(Decimal(1).scaleb(-k), rounding=ROUND_HALF_UP))
            if d < 1 and dec >= 2:
                for k in range(0, min(dec - 2, 6) + 1):
                    s.setdefault(k, set()).add((d * 100).quantize(Decimal(1).scaleb(-k), rounding=ROUND_HALF_UP))
    return s
RE_VI = re.compile(r"(?<![\w,.])[−-]?(\d{1,3}(?:\.\d{3})+|\d+)(?:,(\d+))?")
def so_trong(text):
    res = []
    for m in RE_VI.finditer(re.sub(r"\$[^$]*\$|`[^`]*`|10⁻\S*", " ", text)):
        n, le = m.group(1).replace(".", ""), m.group(2)
        if len(n.lstrip("0")) + (len(le) if le else 0) < 3:
            continue
        res.append((m.group(0), Decimal(n + ("." + le if le else "")), len(le) if le else 0))
    return res
def dong_bang(so_bang, loc=None):
    lines = CH.read_text(encoding="utf-8").splitlines()
    i = next(k for k, l in enumerate(lines) if l.startswith(f"*Bảng {so_bang}."))
    rows = []
    for l in lines[i + 1:]:
        if l.startswith("|"):
            rows.append(l)
        elif rows:
            break
    rows = rows[2:]
    return [r for r in rows if (loc is None or loc in r)]
def kiem(ten, text, files):
    s = tap_so(files)
    so = so_trong(text)
    khop = [x for x in so if x[1].quantize(Decimal(1).scaleb(-x[2])) in s.get(min(x[2], 8), set())]
    p(f"\n== {ten}: {len(khop)}/{len(so)} khớp | nguồn: {[str(f.relative_to(R)) for f in files]}")
    for x in so:
        if x not in khop:
            p(f"   không khớp: {x[0]}")
n3 = R / "ai/data/survey/n3_lan3"
kiem("Bảng 2.6", "\n".join(dong_bang("2.6")), [n3 / "holdout_lan3_20261008.json", n3 / "holdout_lan3_20261008.csv",
     n3 / "run_eval_holdout_lan3_20261008.log", n3 / "holdout_bang_so_20261008.csv"])
kiem("2.7.2: 0,957; 2,40; 1,13", "0,957 2,40 1,13", [R / "ai/data/survey/cakg_v2/run_chan_doan_v2_20261016_lan1.log"])
ex = R / "results/final_system/explain_test_20261016"
kiem("Bảng 2.35, ba dòng LightGCN", "\n".join(dong_bang("2.35", "LightGCN")),
     [ex / "summary.json", *sorted(ex.glob("*.log")), *sorted(ex.glob("lightgcn_s*/*.json"))])
v2 = R / "results/cakg/val_sweep_v2_20261016"
v2s = R / "results/cakg/val_sweep_v2seeds_20261016"
kiem("Bảng 2.32", "\n".join(dong_bang("2.32")),
     [v2 / "summary_v2_20261016_134118.json", *sorted((v2 / "select_20261016_134128").glob("*.*")),
      v2s / "summary_v2seeds_20261016_195702.json", *sorted(v2s.glob("dung2_*/*.*"))])
LOG.close()
