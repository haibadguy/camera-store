# -*- coding: utf-8 -*-
"""Phiên D (16/12/2026): truy vết số của chuong_2_v5.md, chỉ đọc.

Mỗi số trong chương (mục 2.1–2.7, kể cả bảng) được dò trong:
  NB10  output từng ô của notebook Kaggle version 10 (file .ipynb Nam tải về);
  NB12  output từng ô của notebook Kaggle version 12 (= mã v11 của repo);
  DS    file kết quả trong dataset camera-store-pipeline-data (bản trên máy);
  OUT10 file văn bản trong kmain_out_v10/out (csv, json; bỏ file lớn hơn 3 MB);
  LOGC  log của phiên C (script_1512/log/c*.log, bản dùng cho chương);
  NGUON nguon_so_v3.md (bảng nguồn số 13/11/2026).
Một số khớp khi nguồn có một số có ít nhất cùng số chữ số thập phân và làm tròn
về đúng số chữ số của chương thì bằng nhau (số nguyên: bằng đúng).

Chạy: ai\\.venv\\Scripts\\python.exe -X utf8 d2_truy_vet_so.py <thư mục log> <nhãn>
"""
import json
import re
import sys
from collections import defaultdict
from decimal import Decimal, ROUND_HALF_UP
from pathlib import Path

CH = Path(r"E:\DATN\baocao\do_an\chuong_2_v5.md")
NB_DIR = Path(r"E:\DATN\baocao\do_an\_tai_lieu\notebook")
DS = Path(r"E:\DATN\kaggle_pkg\pipeline_v4\camera-store-pipeline-data")
OUT10 = Path(r"E:\DATN\kaggle_pkg\pipeline_v4\kmain_out_v10\out")
LOGC = Path(r"E:\DATN\baocao\do_an\script_1512\log")
NGUON = Path(r"E:\DATN\baocao\do_an\nguon_so_v3.md")

out_dir = Path(sys.argv[1])
nhan = sys.argv[2]
LOG = open(out_dir / f"d2_truy_vet_so_{nhan}.log", "w", encoding="utf-8")


def p(*a):
    print(*a, file=LOG)


# ---------- số trong nguồn (dạng máy: 1,234.5 hoặc 1234.5 hoặc 1.2e-05) ----------
RE_SRC = re.compile(r"(?<![\w.])[-−+]?\d{1,3}(?:,\d{3})+(?:\.\d+)?(?![\d])|(?<![\w.])[-−+]?\d+(?:\.\d+)?(?:e[-+]?\d+)?(?![\d])")


def src_numbers(text):
    res = []
    for m in RE_SRC.finditer(text):
        s = m.group(0).replace("−", "-").replace(",", "").lstrip("+")
        try:
            d = Decimal(s)
        except Exception:
            continue
        if not d.is_finite() or d.adjusted() > 15 or d.adjusted() < -12:
            continue
        dec = max(0, -d.as_tuple().exponent)
        res.append((abs(d), dec))
    return res


def index_text(name, text, idx):
    for d, dec in src_numbers(text):
        idx[d.normalize() if dec == 0 else d].append((name, dec))


# chỉ mục: giá trị tuyệt đối (Decimal) -> [(nơi, số chữ số thập phân)]
idx = defaultdict(list)
# để khớp làm tròn: theo số chữ số thập phân của chương, lưu giá trị đã làm tròn
round_idx = defaultdict(lambda: defaultdict(set))


def add_round(name, text):
    for d, dec in src_numbers(text):
        for k in range(0, min(dec, 8) + 1):
            try:
                q = d.quantize(Decimal(1).scaleb(-k), rounding=ROUND_HALF_UP)
            except Exception:
                continue
            round_idx[k][q].add(name)
        # phần trăm: 0.8698 -> 86.98
        if dec >= 2 and d < 1:
            for k in range(0, min(dec - 2, 6) + 1):
                try:
                    q = (d * 100).quantize(Decimal(1).scaleb(-k), rounding=ROUND_HALF_UP)
                except Exception:
                    continue
                round_idx[k][q].add(name + "(%)")


def src_out(c):
    parts = []
    for o in c.get("outputs", []):
        if o.get("output_type") == "stream":
            t = o.get("text", "")
            parts.append("".join(t) if isinstance(t, list) else t)
        elif o.get("output_type") in ("execute_result", "display_data"):
            t = o.get("data", {}).get("text/plain", "")
            parts.append("".join(t) if isinstance(t, list) else t)
    return "".join(parts)


def vi_to_machine(t):
    t = re.sub(r"(\d)\.(\d{3})(?!\d)", r"\1\2", t)
    t = re.sub(r"(\d)\.(\d{3})(?!\d)", r"\1\2", t)
    return re.sub(r"(\d),(\d)", r"\1.\2", t)


for tag, fname in (("NB10", "camera-store-pipeline version 10.ipynb"),
                   ("NB12", "camera-store-pipeline version 12.ipynb")):
    nb = json.loads((NB_DIR / fname).read_text(encoding="utf-8"))
    for i, c in enumerate(nb["cells"], 1):
        if c["cell_type"] == "code":
            add_round(f"{tag}:ô{i}", src_out(c))

for f in sorted(DS.glob("v3_*")) + [DS / "ckpt_cakg_s1_result.json", DS / "ckpt_lightgcn_s1_result.json"]:
    add_round(f"DS:{f.name}", f.read_text(encoding="utf-8", errors="ignore"))
for f in sorted(OUT10.glob("*")):
    if f.is_file() and f.suffix in (".csv", ".json") and f.stat().st_size < 3_000_000:
        add_round(f"OUT10:{f.name}", f.read_text(encoding="utf-8-sig", errors="ignore"))
for f in ["c1_record_d1_d2_20261216_lan1.log", "c2_dem_do_thi_20261216_lan1.log",
          "c3_do_thi_con_409_20261216_lan1.log", "c4_so_m6_m8_409_20261216_lan4.log",
          "c9_doc_kiem_history_20261216_lan2.log"]:
    t_ = (LOGC / f).read_text(encoding="utf-8", errors="ignore")
    add_round(f"LOGC:{f.split('_2026')[0]}", t_)
    add_round(f"LOGC:{f.split('_2026')[0]}", vi_to_machine(t_))   # log phiên C in số kiểu Việt

# REPO: kết quả có trong repo nộp nhưng notebook không đọc (test lần 1, chọn biến thể, đếm tham số SimGCL)
RP = Path(__file__).resolve().parents[4] / "results"
REPO_FILES = [RP / "n5/test_final_20261009/summary_test_20261009_125536.json",
              RP / "cakg/test_final_20261015/summary_test_20261015_183745.json",
              RP / "cakg/test_final_20261015/compare_test_20261015_183817.json",
              RP / "cakg/val_sweep_v2_20261016/summary_v2_20261016_134118.json",
              RP / "cakg/val_sweep_v2seeds_20261016/summary_v2seeds_20261016_195702.json",
              Path(r"E:\DATN\baocao\do_an\scripts\dem_tham_so\run_dem_tham_so_simgcl_20261208_lan1.log")]
REPO_FILES += sorted(RP.glob("cakg/test_final_20261015/explain_s*/summary.json"))
for f in REPO_FILES:
    add_round(f"REPO:{f.parent.name}/{f.name}", f.read_text(encoding="utf-8", errors="ignore"))
# DOC: STATUS.md, CHANGELOG.md của repo nộp (số kiểu Việt), chỉ để trỏ nguồn gốc
for f in (Path(__file__).resolve().parents[4] / "docs" / "STATUS.md", Path(__file__).resolve().parents[4] / "docs" / "CHANGELOG.md"):
    add_round(f"DOC:{f.name}", vi_to_machine(f.read_text(encoding="utf-8", errors="ignore")))

# NGUON: số dạng Việt -> chuyển
ng = NGUON.read_text(encoding="utf-8")


add_round("NGUON", vi_to_machine(ng))

# ---------- số trong chương ----------
RE_VI = re.compile(r"(?<![\w,.])([−-]?)(\d{1,3}(?:\.\d{3})+|\d+)(?:,(\d+))?(?:\s*[×x]\s*10\^?\{?([⁻−-]?[⁰¹²³⁴⁵⁶⁷⁸⁹\d]+))?")
SUP = str.maketrans("⁰¹²³⁴⁵⁶⁷⁸⁹⁻", "0123456789-")

text = CH.read_text(encoding="utf-8")
cut = text.find("## Tài liệu tham khảo")
text = text[:cut]
lines = text.splitlines()

muc = ""
bang = ""
ket_qua = []
for ln, line in enumerate(lines, 1):
    if line.startswith("#"):
        muc = line.lstrip("#").strip()[:60]
        bang = ""
    m = re.match(r"\*(Bảng|Hình|Thuật toán) (\d+\.\d+)", line)
    if m:
        bang = f"{m.group(1)} {m.group(2)}"
    elif line.strip() and not line.startswith("|") and not line.startswith("*"):
        if not line.startswith("$$") and not line.startswith("!"):
            bang = "" if not line.startswith("```") else bang
    if line.startswith("!") or line.startswith("$$"):
        continue
    # bỏ đường dẫn, mã băm, url, nhãn (2.x), mục 2.x, Bảng 2.x
    clean = re.sub(r"https?://\S+", " ", line)
    clean = re.sub(r"`[^`]*`", " ", clean)
    clean = re.sub(r"\((?:\d\.\d+|[A-Z]\.\d+)\)", " ", clean)
    clean = re.sub(r"(Bảng|Hình|mục|Thuật toán|phương trình|chương|Phụ lục)\s+\d+(\.\d+)*", " ", clean)
    clean = re.sub(r"\[\d+(?:,\s*\d+)*\]", " ", clean)
    clean = re.sub(r"\\tag\{[^}]*\}", " ", clean)
    clean = re.sub(r"\b(C\d|S\d|E\d|M\d+|H\d|CH\d)\b", " ", clean)
    for m in RE_VI.finditer(clean):
        sign, nguyen, le, mu = m.groups()
        nguyen_s = nguyen.replace(".", "")
        s = nguyen_s + ("." + le if le else "")
        try:
            d = Decimal(s)
        except Exception:
            continue
        dec = len(le) if le else 0
        if mu:
            e = int(mu.translate(SUP).replace("−", "-"))
            d = d.scaleb(e)
            dec = max(0, dec - e)
        so_chu_so = len(nguyen_s.lstrip("0")) + (len(le) if le else 0)
        if so_chu_so < 3 and not mu:
            continue          # số ngắn (0,5; 10; 2.048 vẫn giữ) bỏ để tránh khớp ngẫu nhiên
        if dec == 0 and 1900 <= d <= 2100 and len(nguyen_s) == 4:
            continue          # năm
        try:
            key = d.quantize(Decimal(1).scaleb(-dec)) if dec else d
        except Exception:
            key = d
        noi = sorted(round_idx[min(dec, 8)].get(key, set()))
        ket_qua.append((ln, muc, bang, m.group(0).strip(), noi))

# ---------- báo cáo ----------
p(f"Chương: {CH} ({len(lines)} dòng tới hết mục 2.8)")
tong = len(ket_qua)
co = sum(1 for r in ket_qua if r[4])
p(f"Số được tách: {tong}; tìm thấy ở ít nhất một nguồn: {co}; không thấy: {tong - co}\n")

theo_muc = defaultdict(list)
for r in ket_qua:
    theo_muc[(r[1], r[2])].append(r)

def loai(noi):
    if any(x.startswith("NB10") for x in noi):
        return "NB10"
    if any(x.startswith(("DS", "OUT10")) for x in noi):
        return "FILE"
    if any(x.startswith("LOGC") for x in noi):
        return "LOGC"
    if any(x.startswith("NB12") for x in noi):
        return "NB12"
    if any(x.startswith("REPO") for x in noi):
        return "REPO"
    if any(x.startswith("DOC") for x in noi):
        return "DOC"
    if noi:
        return "NGUON"
    return "KHONG"


p("Tóm tắt theo bảng (số lượng theo nguồn ưu tiên: NB10 > FILE (dataset, out/) > LOGC > NB12 > NGUON > không thấy):")
for (muc_, bang_), rs in theo_muc.items():
    dem = defaultdict(int)
    for r in rs:
        dem[loai(r[4])] += 1
    p(f"  {muc_[:40]:40s} | {bang_ or 'chữ':12s} | " + ", ".join(f"{k} {v}" for k, v in sorted(dem.items())))
p("")
for (muc_, bang_), rs in theo_muc.items():
    n_co = sum(1 for r in rs if r[4])
    p(f"\n==== {muc_} | {bang_ or 'chữ'}: {n_co}/{len(rs)} tìm thấy")
    for ln, _, _, so, noi in rs:
        uu = ([x for x in noi if x.startswith("NB10")] or [x for x in noi if x.startswith(("DS", "OUT10", "LOGC"))]
              or [x for x in noi if x.startswith(("REPO", "DOC"))] or noi)
        p(f"  d{ln:4d} {so:>18s} | {loai(noi):5s} | {'; '.join(uu[:4]) if uu else 'KHÔNG THẤY'}"
          + (f" (+{len(noi) - 4})" if len(uu) > 4 else ""))
LOG.close()
