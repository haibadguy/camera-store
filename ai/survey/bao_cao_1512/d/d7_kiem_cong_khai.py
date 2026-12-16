# -*- coding: utf-8 -*-
"""Phiên D (16/12/2026): kiểm notebook, output và dataset trước khi để Public. Chỉ đọc.

(a) Dò khóa API, token, mật khẩu, đường dẫn máy cá nhân, email, tên thành viên, mã người dùng gốc
    Amazon (28 ký tự bắt đầu bằng A) trong:
    - mã notebook của repo nộp: kaggle/pipeline_v4/camera_store_pipeline_v10.py, _v11.py, _v11.ipynb, 00_loc_linh_vuc.py
    - output: kmain_out_v10, kmain_out_v11 (log + file văn bản trong out/, bỏ file > 8 MB và file nén),
      notebook Nam tải (_tai_lieu/notebook/*.ipynb)
    - dataset camera-store-pipeline-data (file văn bản) và git bundle trong đó (tác giả commit, cây HEAD).
(b) Liệt kê file của dataset, kích thước.
Bundle được clone vào thư mục tạm cho trước (tham số 3), không đụng repo.

Chạy: ai\\.venv\\Scripts\\python.exe -X utf8 d7_kiem_cong_khai.py <thư mục log> <nhãn> <thư mục tạm>
"""
import re
import subprocess
import sys
from collections import Counter, defaultdict
from pathlib import Path

REPO = Path(__file__).resolve().parents[4]
K = Path(r"E:\DATN\kaggle_pkg\pipeline_v4")
DS = K / "camera-store-pipeline-data"
NB = Path(r"E:\DATN\baocao\do_an\_tai_lieu\notebook")
out_dir, nhan, tam = Path(sys.argv[1]), sys.argv[2], Path(sys.argv[3])
LOG = open(out_dir / f"d7_kiem_cong_khai_{nhan}.log", "w", encoding="utf-8")


def p(*a):
    print(*a, file=LOG)


MAU = {
    "khóa/token/mật khẩu": re.compile(r"(?i)\b(api[_-]?key|access[_-]?token|auth[_-]?token|password|passwd|secret|bearer|authorization|kaggle_key)\b\s*[:=]"),
    "chuỗi giống khóa": re.compile(r"\b(ghp_[A-Za-z0-9]{20,}|github_pat_[A-Za-z0-9_]{20,}|sk-[A-Za-z0-9]{20,}|hf_[A-Za-z0-9]{20,}|AKIA[0-9A-Z]{16}|xox[bp]-[A-Za-z0-9-]{10,})"),
    "kaggle.json": re.compile(r"kaggle\.json|\"key\"\s*:\s*\"[0-9a-f]{32}\""),
    "đường dẫn Windows": re.compile(r"\b[A-Za-z]:\\\\?[A-Za-z_]"),
    "thư mục người dùng": re.compile(r"(?i)(C:\\\\?Users\\\\?|/home/[a-z]|/Users/[A-Za-z]|LAPTOP)"),
    "email": re.compile(r"\b[\w.+-]+@[\w-]+\.[A-Za-z]{2,}\b"),
    "tên thành viên / GVHD": re.compile(r"(Trần Phương Nam|Phương Nam|\bNam\b|\bHải\b|\bQuyền\b|Đỗ Thị Liên|\bcô Liên\b)"),
    "tài khoản Kaggle": re.compile(r"namtran143"),
    "mã người dùng Amazon đủ 28 ký tự": re.compile(r"\bA[A-Z0-9]{27}\b"),
}


def quet(ten, text, ket):
    for k, rg in MAU.items():
        hits = [m.group(0) for m in rg.finditer(text)]
        if hits:
            dong = []
            for line in text.splitlines():
                if rg.search(line):
                    dong.append(line.strip()[:170])
                    if len(dong) >= 3:
                        break
            ket[ten][k] = (len(hits), Counter(hits).most_common(4), dong)


def doc(f):
    try:
        return f.read_text(encoding="utf-8", errors="ignore")
    except Exception:
        return ""


def log_text(f):
    import json
    try:
        d = json.loads(doc(f))
        return "".join(x.get("data", "") for x in d)
    except Exception:
        return doc(f)


nhom = {
    "mã notebook (repo nộp)": [REPO / "kaggle/pipeline_v4" / n for n in (
        "camera_store_pipeline_v10.py", "camera_store_pipeline_v11.py", "camera_store_pipeline_v11.ipynb",
        "00_loc_linh_vuc.py", "kmain/kernel-metadata.json", "k00/kernel-metadata.json")],
    "notebook Nam tải (có output)": sorted(NB.glob("*.ipynb")),
    "output bản 10": [K / "kmain_out_v10/camera-store-pipeline.log"] + sorted((K / "kmain_out_v10/out").rglob("*")),
    "output bản 11 (Kaggle version 12)": [K / "kmain_out_v11/camera-store-pipeline.log"] + sorted((K / "kmain_out_v11/out").rglob("*")),
    "dataset (file văn bản)": sorted(DS.glob("*")),
}
for tieu_de, files in nhom.items():
    ket = defaultdict(dict)
    bo = []
    for f in files:
        if not f.is_file():
            continue
        if f.suffix in (".gz", ".pt", ".npz", ".bundle", ".npy") or f.stat().st_size > 8_000_000:
            bo.append(f"{f.name} ({f.stat().st_size:,} B)")
            continue
        t = log_text(f) if f.suffix == ".log" else doc(f)
        quet(f.name, t, ket)
    p(f"\n===== {tieu_de}: {len([f for f in files if f.is_file()])} file; bỏ qua (nhị phân hoặc > 8 MB): {bo}")
    for ten, d in ket.items():
        for k, (n, top, dong) in d.items():
            p(f"  {ten} | {k}: {n} lần; hay gặp {top}")
            for l in dong:
                p(f"      > {l}")

# file nhị phân lớn có văn bản: dò mã Amazon trong user_map, D_xem_nhanh
p("\n===== Mã người dùng Amazon trong file lớn của output bản 11")
for n in ("M1_user_map.json", "D_xem_nhanh_1000_dong_reviews.csv", "E1_hang_tung_nguoi.csv"):
    f = K / "kmain_out_v11/out" / n
    if f.exists():
        t = doc(f)
        p(f"  {n}: {len(MAU['mã người dùng Amazon đủ 28 ký tự'].findall(t)):,} chuỗi dạng mã người dùng Amazon")

# (b) danh sách file dataset
p("\n===== (b) File trong dataset camera-store-pipeline-data (bản trên máy, 07/12/2026)")
tong = 0
for f in sorted(DS.iterdir()):
    tong += f.stat().st_size
    p(f"  {f.name:40s} {f.stat().st_size:>12,} B")
p(f"  tổng {len(list(DS.iterdir()))} file, {tong:,} B")

# bundle
p("\n===== Git bundle camera-store.bundle")
dich = tam / "bundle_clone"
if not dich.exists():
    subprocess.run(["git", "clone", "-q", str(DS / "camera-store.bundle"), str(dich)], check=True)
g = lambda *a: subprocess.run(["git", "-C", str(dich), *a], capture_output=True, text=True, encoding="utf-8").stdout
p("  heads: " + subprocess.run(["git", "bundle", "list-heads", str(DS / "camera-store.bundle")],
                                capture_output=True, text=True).stdout.strip().replace("\n", " | "))
p(f"  số commit trong bundle: {g('rev-list', '--count', 'HEAD').strip()}")
tac_gia = Counter(g("log", "--format=%an <%ae>", "HEAD").splitlines())
p(f"  tác giả commit (tên <email>): {tac_gia.most_common()}")
cay = g("ls-tree", "-r", "--name-only", "HEAD").splitlines()
p(f"  số file ở HEAD: {len(cay)}")
nhay = [x for x in cay if re.search(r"(?i)(\.env|secret|credential|kaggle\.json|id_rsa|\.pem$|\.key$|settings\.local)", x)]
p(f"  file tên nhạy cảm ở HEAD: {nhay}")
p(f"  thư mục cấp 1: {sorted(Counter(x.split('/')[0] for x in cay).items())}")
for k in ("khóa/token/mật khẩu", "chuỗi giống khóa", "email", "thư mục người dùng"):
    rg = MAU[k].pattern
    r = g("grep", "-I", "-c", "-P", rg, "HEAD")
    dong = [x for x in r.splitlines() if x]
    p(f"  git grep [{k}] ở HEAD: {len(dong)} file; {dong[:12]}")
r = g("grep", "-I", "-n", "-P", MAU["chuỗi giống khóa"].pattern, "HEAD")
p("  chi tiết chuỗi giống khóa: " + (r[:1500] if r else "không có"))
r = g("grep", "-I", "-n", "-P", MAU["khóa/token/mật khẩu"].pattern, "HEAD")
p("  chi tiết khóa/token/mật khẩu (tối đa 40 dòng):")
for l in r.splitlines()[:40]:
    p("      " + l[:200])
r = g("grep", "-I", "-h", "-o", "-P", MAU["email"].pattern, "HEAD")
p(f"  email trong cây HEAD: {Counter(r.splitlines()).most_common(15)}")
LOG.close()
