"""Nguồn của notebook Kaggle camera-store-pipeline, bản 11 (đổi sang .ipynb bằng py_sang_ipynb.py)."""
# %% [markdown]
# # camera-store-pipeline — pipeline tổng, từ dữ liệu thô tới gợi ý có giải thích
#
# Đề tài: *Xây dựng hệ thống tư vấn cá nhân hóa lựa chọn thiết bị nhiếp ảnh trong thương mại điện tử bằng mô hình gợi ý
# lai có ràng buộc và giải thích được.*
#
# Notebook đi đúng hình pipeline, từ trên xuống: **nạp dữ liệu thô D1, D2 → M1 → … → M8 → E1 … E8 (xuất Gói mô hình) →
# M9 → M10 → M11 → tổng kết**. Mỗi khối mở đầu bằng một ô chữ cùng mẫu:
#
# - **Đầu vào**: tên chuẩn, lấy từ khối nào, file, dạng, kích thước;
# - **Xử lý**: kỹ thuật dùng và vì sao chọn;
# - **Đầu ra**: tên chuẩn, file, dạng, kích thước;
# - **Code**: file và hàm trong mã nguồn của nhóm.
#
# Ô cuối mỗi khối in đúng đầu ra đã nêu (dòng `ĐẦU RA …`) và tên file đã lưu (các dòng `+ file: out/…`). Mọi đầu ra
# của khối nằm trong thư mục `out/` ở tab **Output** của notebook, tên file mở đầu bằng mã khối: `D_` (nạp dữ liệu thô),
# `M1_` … `M11_`, `E1_` … `E8_`. File `.gz` và file vector `.npz` có thêm bảng `…_xem_nhanh_….csv` (1.000 dòng đầu) để
# mở xem ngay trên Kaggle. Người dùng mã **409** là ví dụ xuyên suốt.
#
# **Đầu vào của hệ thống** chỉ có hai nguồn dữ liệu thô: **D1 Đánh giá Amazon Electronics** và **D2 Thông tin sản
# phẩm**, cùng đi vào M1. Từ M2 trở đi, mỗi khối chỉ nhận đầu ra của các khối trước. Bộ 22 luật ngàm viết từ tài liệu
# của hãng không phải dữ liệu đầu vào mà là phần xử lý của M3.
#
# | Giai đoạn | Khối | Đầu vào → Đầu ra | Chương 2 |
# |---|---|---|---|
# | Dữ liệu thô | **Nạp dữ liệu thô D1, D2** | trang Amazon Reviews 2023 → D1, D2 thuộc lĩnh vực máy ảnh | 2.2 |
# | 1. Huấn luyện (offline) | **M1. Tiền xử lý dữ liệu hành vi** | D1, D2 → **Tập tương tác**, **Danh mục sản phẩm** | 2.2, (2.1), Thuật toán 2.1 |
# | | **M2. Trích xuất thuộc tính kỹ thuật** | Danh mục sản phẩm → **Bảng thuộc tính** | 2.3.1, (2.2) |
# | | **M3. Dựng ma trận tương thích** | Bảng thuộc tính → **Ma trận tương thích** | 2.3.2, Bảng 2.7, 2.8, Phụ lục B |
# | | **M4. Dựng đồ thị tri thức** | Tập tương tác, Bảng thuộc tính, Ma trận tương thích → **Đồ thị tri thức** (G, H) | 2.3.3, Bảng 2.9 |
# | | **M5. Kênh hành vi – LightGCN** | Tập tương tác → **Vector hành vi** | 2.4.1, (2.3), (2.4) |
# | | **M6. Kênh phần cứng – RGAT** | Đồ thị tri thức (H), Tập tương tác → **Vector phần cứng** | 2.4.2, (2.5), (2.6) |
# | | **M7. Hợp nhất hai kênh** | Vector hành vi, Vector phần cứng → **Điểm dự đoán** | 2.4.3, (2.7), (2.8) |
# | | **M8. Huấn luyện có ràng buộc** | Điểm dự đoán, Tập tương tác, Ma trận tương thích → mô hình đã học | 2.4.4, (2.9)–(2.11) |
# | | **E1** Độ chính xác · **E2** Ràng buộc · **E3** Mô hình đối chứng · **E4** Ablation · **E5** Kiểm định · **E6** Giải thích · **E7** Nhóm người dùng thưa · **E8** So sánh và chọn mô hình | mô hình đã học, R_test → bảng kết quả; E8 → **Gói mô hình** | 2.6, 2.7 |
# | 2. Tư vấn (online), Recommendation Service | **M9. Chấm điểm và xếp hạng** | Gói mô hình, mã người dùng u → ứng viên có điểm | 2.5.1 |
# | | **M10. Lọc ràng buộc – mặt nạ cứng** | ứng viên, Ma trận tương thích (trong gói) → top-K hợp lệ | 2.5.2, (2.12), (2.13) |
# | | **M11. Giải thích** | top-K, Đồ thị tri thức, Bảng thuộc tính (trong gói) → top-K kèm câu giải thích | 2.5.3, (2.14) |
#
# **Chạy thật hay đọc kết quả có sẵn.** Nạp D1, D2 và M1–M4 chạy thật từ dữ liệu thô; mọi file sinh ra được so sha256
# với bản các mô hình đã dùng khi huấn luyện. M5–M8: không huấn luyện lại đủ (mỗi mô hình vài giờ trên GPU); notebook
# huấn luyện thật 2 epoch đầu để kiểm loss trùng lần huấn luyện chính, rồi **nạp checkpoint của lần huấn luyện chính**
# (seed 1, chọn trên val), kiểm sha256. E1, E2, E6, E7 chấm thật trên tập kiểm tra bằng mô hình đã nạp; E8 xuất Gói mô
# hình thật. E3, E4, E5 và các cột 5 seed của E8 **đọc kết quả 5 seed đã chạy**, mỗi bảng ghi rõ nguồn (file, sha256,
# máy chạy, ngày, script). M9–M11 chỉ đọc Gói mô hình do E8 xuất, như Recommendation Service.

# %% [markdown]
# ## Cài đặt
#
# Mã nguồn của nhóm lấy từ git bundle trong dataset `camera-store-pipeline-data` (đúng một commit, cây sạch). Chỉ cài
# torch, torch-geometric đúng phiên bản của `kaggle/requirements-kaggle.txt` (lấy từ file lock của nhóm); numpy, scipy,
# pandas dùng bản có sẵn của Kaggle, phiên bản thật in ở ô dưới và ghi vào `tong_ket.json`. torch-geometric chỉ nạp từ
# M4, sau khi đã đọc xong dữ liệu thô. Các khối làm việc trên file ở `/tmp/cs` (mất sau khi chạy); đầu ra của từng khối
# được lưu thêm một bản vào `/kaggle/working/out` (tab Output), cùng bảng kết quả và Gói mô hình.

# %%
import hashlib, json, os, subprocess, sys, time, shutil, gzip, csv, random, importlib, gc, re, tomllib
from pathlib import Path
from collections import Counter
T0 = time.time()
INP, TMP, OUT = Path("/kaggle/input"), Path("/tmp/cs"), Path("/kaggle/working/out")
TMP.mkdir(parents=True, exist_ok=True); OUT.mkdir(parents=True, exist_ok=True)

def tim(ten):
    """Tìm đúng một file tên `ten` trong các input của notebook."""
    c = sorted(INP.rglob(ten))
    assert len(c) == 1, f"không tìm thấy đúng một {ten}: {c}"
    return c[0]

REPO = TMP / "camera-store"
if not REPO.exists():
    subprocess.run(["git", "clone", "--quiet", str(tim("camera-store.bundle")), str(REPO)], check=True)
COMMIT = subprocess.run(["git", "-C", str(REPO), "rev-parse", "HEAD"], capture_output=True, text=True).stdout.strip()
assert COMMIT == tim("COMMIT.txt").read_text().strip()
print("commit mã nguồn:", COMMIT)
goi = [l.strip() for l in open(REPO / "kaggle/requirements-kaggle.txt") if l.startswith(("torch", "--extra"))]
r = subprocess.run([sys.executable, "-m", "pip", "install", "-q", *sum([g.split() for g in goi], [])], capture_output=True, text=True)
print("pip:", "xong" if r.returncode == 0 else r.stderr[-2000:])

# %%
import numpy as np, pandas as pd, scipy, torch, torch.nn.functional as F
os.chdir(REPO)                                   # các script của nhóm dùng đường dẫn tương đối từ gốc repo
sys.path.insert(0, str(REPO / "ai" / "pipeline"))
DATA = REPO / "ai" / "data"
for d in ("processed", "interim", "kg"):
    (DATA / d).mkdir(parents=True, exist_ok=True)
DEV = torch.device("cuda" if torch.cuda.is_available() else "cpu")
MOI_TRUONG = {"python": sys.version.split()[0], "torch": torch.__version__,
              "numpy": np.__version__, "scipy": scipy.__version__, "pandas": pd.__version__,
              "gpu": torch.cuda.get_device_name(0) if torch.cuda.is_available() else "không có"}
print(MOI_TRUONG, "| torch-geometric nạp từ M4, khi cần đồ thị")
pd.set_option("display.width", 250); pd.set_option("display.max_columns", 30); pd.set_option("display.max_colwidth", 60)
REF = json.loads(tim("ref_sha256_v3.json").read_text())       # sha256 các file dữ liệu mà lần huấn luyện chính đã dùng

def sha_lf(p):
    """sha256 sau khi đổi CRLF -> LF (bản dùng huấn luyện ghi trên Windows, ở đây ghi trên Linux)."""
    return hashlib.sha256(Path(p).read_bytes().replace(b"\r\n", b"\n")).hexdigest()

def sha_tep(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 22), b""):
            h.update(b)
    return h.hexdigest()

def kiem_v3(*rel):
    """So file vừa sinh (ai/data/<rel>) với bản mà các mô hình của lần huấn luyện chính đã dùng."""
    for r_ in rel:
        ok = sha_lf(DATA / r_) == REF[r_]["sha256_lf"]
        print(f"  {r_:<40} {'TRÙNG bản dùng huấn luyện' if ok else 'KHÁC bản dùng huấn luyện'}")
        KIEM[r_] = ok

def kt(p):
    return f"{Path(p).stat().st_size:,} B"

def dau_ra(khoi, *dong, file=()):
    """In đầu ra của một khối theo đúng tên chuẩn đã nêu ở ô chữ đầu khối, rồi tên các file đã lưu vào OUT."""
    print(f"\nĐẦU RA {khoi}:")
    for d_ in dong:
        print("  - " + d_)
    for ten in file:
        print(f"  + file: out/{ten}" + (f", {kt(OUT / ten)}" if (OUT / ten).exists() else ""))


# %%
KIEM = {}
U409 = 409                                        # ví dụ xuyên suốt

# Bốn hàm lưu đầu ra của khối vào OUT; mỗi hàm trả về tên file để đưa cho dau_ra(file=…)
def luu_ban(nguon, ten):
    """Lưu một bản y nguyên từng byte của file đã có."""
    shutil.copyfile(nguon, OUT / ten)
    assert sha_tep(nguon) == sha_tep(OUT / ten), f"bản lưu khác file gốc: {ten}"
    return ten

def luu_bang(ten, df):
    """Lưu một bảng dạng CSV."""
    df.to_csv(OUT / ten, index=False)
    return ten

def luu_mang(ten, /, nen=False, **mang):
    """Lưu các mảng vào một file .npz (đọc lại bằng np.load, không cần pickle)."""
    mang = {k: v.detach().cpu().numpy() if torch.is_tensor(v) else np.asarray(v) for k, v in mang.items()}
    assert all(v.dtype != object for v in mang.values()), f"mảng kiểu object trong {ten}"
    (np.savez_compressed if nen else np.savez)(OUT / ten, **mang)
    return ten

def xem_nhanh_vector(ten, cot, ma, V, n=1000):
    """Bảng CSV n vector đầu để mở xem trên Kaggle; `ma` là mã của từng hàng."""
    V = V[:n].detach().cpu().numpy()
    bang = pd.DataFrame(V, columns=[f"d{k}" for k in range(V.shape[1])])
    bang.insert(0, cot, list(ma)[:len(V)])
    return luu_bang(ten, bang)

# %% [markdown]
# ---
# ## Nạp dữ liệu thô D1, D2 (chương 2, mục 2.2)
#
# | | |
# |---|---|
# | Đầu vào | **D1 Đánh giá Amazon Electronics**: `Electronics.jsonl.gz`, 6.474.438.619 B, mỗi dòng một đánh giá dạng JSON (user_id, parent_asin, asin, rating, timestamp, …). **D2 Thông tin sản phẩm**: `meta_Electronics.jsonl.gz`, 1.312.900.427 B, mỗi dòng một sản phẩm dạng JSON (parent_asin, title, categories, store, details, …). Tải thẳng từ trang Amazon Reviews 2023 của McAuley Lab (UCSD): `https://mcauleylab.ucsd.edu/public_datasets/data/amazon_2023/raw/review_categories/Electronics.jsonl.gz` (sha256 `17b2c5f3736d4c0cb874859076436ebd4513f4c2396c528440a63204084e6a28`) và `…/raw/meta_categories/meta_Electronics.jsonl.gz` (sha256 `a4a196a1c8e443e0942d8a5c79b5a5d2d68e29d483f2badec1126690b4b2790d`). Hai file gốc quá lớn nên không lưu lại; URL, số byte, sha256, số dòng ghi ở `out/D_dau_vao.csv` |
# | Xử lý | Tải, kiểm số byte và sha256 với bản nhóm tải ngày 07/10/2026, để chắc dữ liệu thô không đổi. Lọc lĩnh vực máy ảnh (bước đầu của M1): giữ sản phẩm có danh mục hoặc tiêu đề chứa một trong 13 từ khóa máy ảnh và không chứa một trong 11 cụm loại trừ; giữ các đánh giá của những sản phẩm đó có đủ mã người dùng và thời điểm. Đọc từng dòng, không nạp cả file vào bộ nhớ, vì D1 có 43,9 triệu dòng |
# | Đầu ra | D1 thuộc lĩnh vực: `camera_reviews_domain.csv.gz`, bảng 4.042.112 dòng × 5 cột (user_id, parent_asin, asin, rating, timestamp), đúng thứ tự file gốc, chưa gộp trùng. D2 thuộc lĩnh vực: `camera_meta_domain.jsonl.gz`, 253.260 sản phẩm (parent_asin, title, categories, store, …). Cả hai đưa cho M1. File lưu: `out/D_camera_reviews_domain.csv.gz`, `out/D_camera_meta_domain.jsonl.gz` (nguyên hai file trên), `out/D_xem_nhanh_1000_dong_reviews.csv`, `out/D_xem_nhanh_1000_dong_meta.csv` (1.000 dòng đầu, mở xem được trên Kaggle), `out/D_bang_thong_ke.csv` (số dòng, số cột, số byte, sha256) |
# | Code | `ai/pipeline/01_filter_camera_domain.py`: `is_camera_product`, `CAMERA_KEYWORDS`, `EXCLUDE_KEYWORDS`. Vòng đọc từng dòng viết trong ô, cùng logic `step_1_filter_metadata`, `step_2_filter_interactions` của file đó |
#
# Ví dụ: sản phẩm "Nikon D3100 DSLR Camera …" có danh mục "Camera & Photo" nên được giữ; một camera hành trình có cụm
# "dash cam" thì bị loại dù tiêu đề có chữ camera.

# %%
URL = "https://mcauleylab.ucsd.edu/public_datasets/data/amazon_2023/raw/"
GOC = {  # tên file -> (đường dẫn trên trang, số byte, sha256 nhóm ghi khi tải lần đầu 07/10/2026)
    "Electronics.jsonl.gz": ("review_categories/Electronics.jsonl.gz", 6_474_438_619,
                             "17b2c5f3736d4c0cb874859076436ebd4513f4c2396c528440a63204084e6a28"),
    "meta_Electronics.jsonl.gz": ("meta_categories/meta_Electronics.jsonl.gz", 1_312_900_427,
                                  "a4a196a1c8e443e0942d8a5c79b5a5d2d68e29d483f2badec1126690b4b2790d")}
import urllib.request

def tai(ten):
    duong, nbyte, sha_mong = GOC[ten]
    dich = TMP / ten
    h = hashlib.sha256()
    t = time.time()
    req = urllib.request.Request(URL + duong, headers={"User-Agent": "camera-store-thesis/0.1 (research script)"})
    with urllib.request.urlopen(req) as r_, open(dich, "wb") as f:
        while True:
            b = r_.read(1 << 22)
            if not b:
                break
            h.update(b)
            f.write(b)
    sha = h.hexdigest()
    ok = dich.stat().st_size == nbyte and sha == sha_mong
    print(f"{ten}: {dich.stat().st_size:,} B, sha256 {sha[:16]}…, {time.time() - t:.0f}s -> "
          f"{'trùng bản nhóm tải 07/10/2026' if ok else 'KHÁC bản nhóm đã dùng'}")
    assert ok, "file tải về khác bản nhóm đã dùng"
    KIEM["D1, D2 thô: " + ten] = ok
    return dich

RAW_META, RAW_REV = tai("meta_Electronics.jsonl.gz"), tai("Electronics.jsonl.gz")

# %%
# Bước đầu của M1, phần D2: giữ sản phẩm thuộc lĩnh vực máy ảnh (quy tắc đọc từ chính hàm của nhóm)
f01 = importlib.import_module("01_filter_camera_domain")
print(f"{len(f01.CAMERA_KEYWORDS)} từ khóa:", sorted(f01.CAMERA_KEYWORDS))
print(f"{len(f01.EXCLUDE_KEYWORDS)} cụm loại trừ:", sorted(f01.EXCLUDE_KEYWORDS))
t = time.time()
n_meta, cam_meta = 0, {}
with gzip.open(RAW_META, "rt", encoding="utf-8") as f:
    for line in f:
        n_meta += 1
        it = json.loads(line)
        asin = it.get("parent_asin") or it.get("asin")
        if asin and f01.is_camera_product(it):
            d_ = it.get("details") or {}
            cam_meta[asin] = {  # giữ như 01 (bản cuối cùng thắng) + trường store, Compatible Mountings cho M2
                "parent_asin": asin, "title": it.get("title", ""), "brand": it.get("store") or d_.get("Brand", ""),
                "categories": it.get("categories", []), "average_rating": it.get("average_rating"),
                "rating_number": it.get("rating_number"), "price": it.get("price"),
                "store": it.get("store") or "", "cm_raw": d_.get("Compatible Mountings") or ""}
print(f"D2: {n_meta:,} sản phẩm có thông tin; thuộc lĩnh vực máy ảnh: {len(cam_meta):,} ({time.time() - t:.0f}s)")

# %%
# Phần D1: giữ đánh giá của sản phẩm thuộc lĩnh vực; đồng thời đếm số mã người dùng của toàn bộ Electronics (đếm đúng
# bằng tập chuỗi)
t = time.time()
n_rev, n_thieu, users_all, rows = 0, 0, set(), []
with gzip.open(RAW_REV, "rt", encoding="utf-8") as f:
    for line in f:
        n_rev += 1
        r_ = json.loads(line)
        uid = r_.get("user_id")
        if uid:
            users_all.add(uid)
        asin = r_.get("parent_asin") or r_.get("asin")
        if asin in cam_meta:
            ts, rating = r_.get("timestamp"), r_.get("rating")
            if uid and ts:
                rows.append((uid, asin, r_.get("asin"), float(rating) if rating is not None else 5.0, int(ts)))
            else:
                n_thieu += 1
n_users_all = len(users_all)
del users_all
print(f"D1: {n_rev:,} đánh giá, {n_users_all:,} mã người dùng khác nhau ({time.time() - t:.0f}s)")
print(f"Thuộc lĩnh vực: {len(rows):,} đánh giá; bỏ {n_thieu:,} đánh giá thiếu mã người dùng hoặc thời điểm")

# %%
df_dom = pd.DataFrame(rows, columns=["user_id", "parent_asin", "asin", "rating", "timestamp"])
del rows
P_REV, P_META = TMP / "camera_reviews_domain.csv.gz", TMP / "camera_meta_domain.jsonl.gz"
df_dom.to_csv(P_REV, index=False, compression={"method": "gzip", "mtime": 0})
with gzip.GzipFile(P_META, "wb", mtime=0) as g_:
    for it in cam_meta.values():
        g_.write((json.dumps(it, ensure_ascii=False) + "\n").encode("utf-8"))
TK_D = {"raw_electronics_reviews": n_rev, "raw_electronics_metadata": n_meta,
        "raw_electronics_users_exact": n_users_all, "raw_camera_items": len(cam_meta),
        "raw_camera_interactions": len(df_dom), "raw_camera_users": int(df_dom.user_id.nunique()),
        "raw_camera_items_with_interaction": int(df_dom.parent_asin.nunique()), "dropped_missing_user_or_ts": n_thieu}
# sha256 của hai file này ở lần lọc trước (notebook camera-store-00-loc-linh-vuc, 07/12/2026), cùng code, cùng dữ liệu
SHA_LOC_TRUOC = {"camera_reviews_domain.csv.gz": "293a226df0b4ebb64179637d33b51e1b90b214150cafdf8949c93da725d7bed3",
                 "camera_meta_domain.jsonl.gz": "efec4799ca8b16a0a7a9ccdf6db047d9363ba0219a6674f0e2bf2922bc474b88"}
for p in (P_REV, P_META):
    ok = sha_tep(p) == SHA_LOC_TRUOC[p.name]
    print(f"{p.name}: {kt(p)} | sha256 {'trùng' if ok else 'khác'} lần lọc trước (07/12/2026)")
    KIEM["lọc lĩnh vực: " + p.name] = ok
print("Mẫu 3 dòng đầu của D1 thuộc lĩnh vực (mã người dùng rút gọn):")
print(df_dom.head(3).assign(user_id=lambda x: x.user_id.str[:6] + "…").to_string(index=False))
# Lưu đầu ra vào OUT: nguyên hai file, 1.000 dòng đầu dạng CSV, bảng thống kê, bảng đầu vào (D1, D2 gốc không lưu)
F_D = [luu_ban(P_REV, "D_" + P_REV.name), luu_ban(P_META, "D_" + P_META.name),
       luu_bang("D_xem_nhanh_1000_dong_reviews.csv", df_dom.head(1000)),
       luu_bang("D_xem_nhanh_1000_dong_meta.csv", pd.DataFrame(list(cam_meta.values())[:1000]).assign(
           categories=lambda x: x.categories.map(" > ".join))),
       luu_bang("D_bang_thong_ke.csv", pd.DataFrame(
           [{"file": "D_" + p.name, "nội dung": nd, "số dòng": n, "số cột": c, "byte": p.stat().st_size, "sha256": sha_tep(p)}
            for p, nd, n, c in ((P_REV, "D1 thuộc lĩnh vực máy ảnh", len(df_dom), df_dom.shape[1]),
                                (P_META, "D2 thuộc lĩnh vực máy ảnh", len(cam_meta), len(next(iter(cam_meta.values())))))])),
       luu_bang("D_dau_vao.csv", pd.DataFrame(
           [{"nguồn": ng, "file": t_, "URL": URL + GOC[t_][0], "byte": GOC[t_][1], "sha256 (đã kiểm khi tải)": GOC[t_][2],
             "số dòng": n} for ng, t_, n in (("D1", "Electronics.jsonl.gz", n_rev), ("D2", "meta_Electronics.jsonl.gz", n_meta))]))]
del df_dom, cam_meta
RAW_REV.unlink(); RAW_META.unlink()             # giải phóng 7,8 GB đĩa và bộ nhớ trước M1
gc.collect()
dau_ra("NẠP D1, D2",
       f"D1 thuộc lĩnh vực: {P_REV.name}, bảng {TK_D['raw_camera_interactions']:,} dòng × 5 cột, {kt(P_REV)} -> M1",
       f"D2 thuộc lĩnh vực: {P_META.name}, {TK_D['raw_camera_items']:,} sản phẩm (JSON từng dòng), {kt(P_META)} -> M1",
       file=F_D)

# %% [markdown]
# ---
# # GIAI ĐOẠN 1 — HUẤN LUYỆN (offline)
# ## M1. Tiền xử lý dữ liệu hành vi (chương 2, mục 2.2)
#
# | | |
# |---|---|
# | Đầu vào | D1, D2 thuộc lĩnh vực máy ảnh từ khối **Nạp dữ liệu thô D1, D2**: `camera_reviews_domain.csv.gz` (4.042.112 dòng × 5 cột) và `camera_meta_domain.jsonl.gz` (253.260 sản phẩm) |
# | Xử lý | Gộp bản ghi trùng: mỗi cặp (người, sản phẩm) chỉ giữ bản sớm nhất, vì một người đánh giá lại cùng sản phẩm không phải một lần mua mới. Lọc 5-core lặp tới khi tập không đổi (Thuật toán 2.1), để mỗi người và mỗi sản phẩm có đủ tương tác cho mô hình học. Chia theo thời gian từng người (2.1): món cuối là test, kế cuối là val, còn lại là train, để không dùng tương lai đoán quá khứ. Lấy tiêu đề, danh mục, nơi bán (D2) và số mã con (D1) của các sản phẩm còn lại |
# | Đầu ra | **Tập tương tác**: R_train `train.txt` (460.193 cặp), R_val `val.txt`, R_test `test.txt` (67.661 cặp mỗi tập; dạng văn bản, mỗi dòng "uid iid1 iid2 …"), bảng mã `user_map.json` (67.661 người), `item_map.json` (27.940 sản phẩm); đưa cho M4, M5, M6, M8, E1–E8, M9. **Danh mục sản phẩm**: `out/M1_danh_muc_san_pham.csv`, 27.940 dòng × 6 cột (iid, parent_asin, title, categories, store, n_child_asin); đưa cho M2. File lưu của Tập tương tác: `out/M1_train.txt`, `out/M1_val.txt`, `out/M1_test.txt`, `out/M1_user_map.json`, `out/M1_item_map.json`; bảng quy mô dữ liệu qua từng bước: `out/M1_bang_2_3.csv` |
# | Code | Gộp trùng, 5-core: viết lại trong ô, cùng logic `ai/pipeline/01_filter_camera_domain.py`: `step_2b_dedup_user_item`, `step_3_iterative_k_core`. Chia tập: cùng logic `ai/pipeline/02_split_time_aware.py`: `main`. Danh mục sản phẩm: cùng cách đọc của `ai/pipeline/03_mount_compat.py` |

# %%
t = time.time()
df = pd.read_csv(P_REV, dtype={"user_id": str, "parent_asin": str, "asin": str, "rating": float, "timestamp": "int64"})
print(f"Đọc {len(df):,} đánh giá thuộc lĩnh vực ({time.time() - t:.0f}s); người dùng {df.user_id.nunique():,}, "
      f"sản phẩm có đánh giá {df.parent_asin.nunique():,}")
# Gộp bản ghi trùng: sắp theo (người, sản phẩm, thời điểm, số sao), dòng đầu của mỗi cặp là bản sớm nhất
d = df.sort_values(["user_id", "parent_asin", "timestamp", "rating"], kind="mergesort").reset_index(drop=True)
cung_cap = d.user_id.eq(d.user_id.shift()) & d.parent_asin.eq(d.parent_asin.shift())
ban_sao = cung_cap & d.timestamp.eq(d.timestamp.shift()) & d.rating.eq(d.rating.shift())
Y0 = d.loc[~cung_cap, ["user_id", "parent_asin", "rating", "timestamp"]]
print(f"Gộp trùng: bỏ {int(cung_cap.sum()):,} dòng = {int(ban_sao.sum()):,} bản sao y hệt + "
      f"{int((cung_cap & ~ban_sao).sum()):,} đánh giá lại -> còn {len(Y0):,} tương tác")

# %%
# Lọc 5-core lặp (Thuật toán 2.1): giữ (u, i) khi u và i đều còn >= 5 tương tác trong tập của vòng trước
K_CORE, Y, vong = 5, Y0, 0
while True:
    vong += 1
    bac_u = Y.user_id.map(Y.user_id.value_counts())
    bac_i = Y.parent_asin.map(Y.parent_asin.value_counts())
    Y_moi = Y[(bac_u >= K_CORE) & (bac_i >= K_CORE)]
    print(f"Vòng {vong:>2}: {len(Y_moi):>9,} tương tác | {Y_moi.user_id.nunique():>9,} người | "
          f"{Y_moi.parent_asin.nunique():>7,} sản phẩm")
    if len(Y_moi) == len(Y):
        break
    Y = Y_moi
n_u, n_i, n_r = Y.user_id.nunique(), Y.parent_asin.nunique(), len(Y)
print(f"Hội tụ sau {vong} vòng | độ thưa {(1 - n_r / (n_u * n_i)) * 100:.3f}% | TB {n_r / n_u:.2f} tương tác / người")
Y.to_csv(DATA / "processed/camera_interactions_k5.csv", index=False)
kiem_v3("processed/camera_interactions_k5.csv")

# %%
BANG_2_3 = [  # (bước, số notebook, số Bảng 2.3 chương 2)
    ("Electronics: tương tác", TK_D["raw_electronics_reviews"], 43_886_944),
    ("Electronics: người dùng", TK_D["raw_electronics_users_exact"], 18_286_191),
    ("Electronics: sản phẩm có thông tin", TK_D["raw_electronics_metadata"], 1_610_012),
    ("Lĩnh vực: tương tác", len(df), 4_042_112), ("Lĩnh vực: người dùng", df.user_id.nunique(), 2_502_236),
    ("Lĩnh vực: sản phẩm có đánh giá", df.parent_asin.nunique(), 253_208),
    ("Sau gộp trùng: tương tác", len(Y0), 3_990_913), ("5-core: người dùng", n_u, 67_661),
    ("5-core: sản phẩm", n_i, 27_940), ("5-core: tương tác", n_r, 595_515), ("5-core: số vòng", vong, 14)]
bang23 = pd.DataFrame(BANG_2_3, columns=["Bước", "Notebook", "Chương 2"])
bang23["Lệch"] = bang23.Notebook - bang23["Chương 2"]
print("Quy mô dữ liệu qua từng bước (Bảng 2.3 chương 2):")
print(bang23.to_string(index=False))
bang23.to_csv(OUT / "M1_bang_2_3.csv", index=False)

# %%
# Chia tập theo thời gian (2.1) — đúng logic của ai/pipeline/02_split_time_aware.py (đọc lại file 5-core như script)
k5 = pd.read_csv(DATA / "processed/camera_interactions_k5.csv")
user_to_id = {u: k for k, u in enumerate(sorted(k5.user_id.unique()))}
item_to_id = {i: k for k, i in enumerate(sorted(k5.parent_asin.unique()))}
json.dump(user_to_id, open(DATA / "processed/user_map.json", "w"), indent=2)
json.dump(item_to_id, open(DATA / "processed/item_map.json", "w"), indent=2)
k5["uid"], k5["iid"] = k5.user_id.map(user_to_id), k5.parent_asin.map(item_to_id)
lich_su = {uid: g.sort_values(by="timestamp")["iid"].tolist() for uid, g in k5.groupby("uid")}
random.seed(42)
tat_ca = set(range(len(item_to_id)))
tr_l, va_l, te_l, va_neg, te_neg = [], [], [], {}, {}
for uid, its in lich_su.items():
    tr_l.append(f"{uid} " + " ".join(map(str, its[:-2])) + "\n")   # train_u = (i_1 … i_{n-2})
    va_l.append(f"{uid} {its[-2]}\n")                               # val_u = i_{n-1}
    te_l.append(f"{uid} {its[-1]}\n")                               # test_u = i_n
    con = list(tat_ca - set(its))                                   # 99 âm mẫu (chỉ cho số phụ sampled)
    va_neg[str(uid)], te_neg[str(uid)] = random.sample(con, 99), random.sample(con, 99)
for ten, dong in (("train.txt", tr_l), ("val.txt", va_l), ("test.txt", te_l)):
    open(DATA / "processed" / ten, "w").writelines(dong)
json.dump(va_neg, open(DATA / "processed/val_negatives.json", "w"))
json.dump(te_neg, open(DATA / "processed/test_negatives.json", "w"))
kiem_v3(*[f"processed/{f}" for f in ("train.txt", "val.txt", "test.txt", "user_map.json", "item_map.json",
                                     "val_negatives.json", "test_negatives.json")])

# %%
R_train = {int(l.split()[0]): [int(x) for x in l.split()[1:]] for l in tr_l}
R_val = {int(l.split()[0]): int(l.split()[1]) for l in va_l}
R_test = {int(l.split()[0]): int(l.split()[1]) for l in te_l}
n_train = sum(map(len, R_train.values()))
id_to_asin = {v: k for k, v in item_to_id.items()}
print("Kiểm rò rỉ: val trùng test", sum(R_val[u] == R_test[u] for u in R_val), "| test trong train",
      sum(R_test[u] in set(R_train[u]) for u in R_test), "| val trong train", sum(R_val[u] in set(R_train[u]) for u in R_val))
KICH_THUOC = pd.DataFrame([
    {"tập": "R_train", "file": "train.txt", "số người": len(R_train), "số cặp (người, sản phẩm)": n_train,
     "byte": (DATA / "processed/train.txt").stat().st_size},
    {"tập": "R_val", "file": "val.txt", "số người": len(R_val), "số cặp (người, sản phẩm)": len(R_val),
     "byte": (DATA / "processed/val.txt").stat().st_size},
    {"tập": "R_test", "file": "test.txt", "số người": len(R_test), "số cặp (người, sản phẩm)": len(R_test),
     "byte": (DATA / "processed/test.txt").stat().st_size}])
print(f"\nKích thước ba tập (R_train = 595.515 − 2 × 67.661 = {595_515 - 2 * 67_661:,}):")
print(KICH_THUOC.to_string(index=False))
print("Dạng file train.txt, 3 dòng đầu (mã người, rồi các mã sản phẩm):", [l.strip()[:40] for l in tr_l[:3]])
tap_cua = lambda u, i: "test" if R_test[u] == i else ("val" if R_val[u] == i else "train")
mau = k5[k5.uid.isin([0, 1, U409])].sort_values(["uid", "timestamp"], kind="mergesort")
BANG_TT = pd.DataFrame({"mã người (uid)": mau.uid.values, "mã sản phẩm (iid)": mau.iid.values,
                        "asin gốc": mau.parent_asin.values,
                        "thời điểm": pd.to_datetime(mau.timestamp, unit="ms").dt.strftime("%Y-%m-%d %H:%M").values,
                        "số sao": mau.rating.values, "tập": [tap_cua(u, i) for u, i in zip(mau.uid, mau.iid)]})
print("\nTập tương tác dạng bảng (người 0, 1 và 409, theo thời gian):")
print(BANG_TT.to_string(index=False))
assert len(R_train) == len(R_val) == len(R_test) == len(user_to_id) and n_train == 460_193
assert set(item_to_id) == set(k5.parent_asin)
g409 = k5[k5.uid == U409].sort_values("timestamp")

# %%
# Người 409 truy từ dữ liệu thô: mã gốc trên Amazon <-> mã 409; số phận từng dòng đánh giá thô qua các bước của M1
ma_goc = next(u for u, k in user_to_id.items() if k == U409)
tap = {i: tap_cua(U409, i) for i in g409.iid}
print(f"Mã người dùng gốc trên Amazon: {ma_goc}  <->  mã trong Tập tương tác (user_map.json): {user_to_id[ma_goc]}")
tho = df[df.user_id == ma_goc].sort_values(["parent_asin", "timestamp", "rating"], kind="mergesort").copy()
tho["gộp trùng"] = np.where(tho.parent_asin.duplicated(), "bỏ (trùng cặp)", "giữ")    # cùng quy tắc ô gộp trùng
con_k5 = set(k5.loc[k5.user_id == ma_goc, "parent_asin"])
tho["5-core"] = [("giữ" if a in con_k5 else "bỏ") if g == "giữ" else "—" for a, g in zip(tho.parent_asin, tho["gộp trùng"])]
tho["tập"] = [tap[item_to_id[a]] if k == "giữ" else "—" for a, k in zip(tho.parent_asin, tho["5-core"])]
tho["thời điểm"] = pd.to_datetime(tho.timestamp, unit="ms").dt.strftime("%Y-%m-%d %H:%M")
tho = tho.sort_values("timestamp", kind="mergesort")
print(f"Dòng thô của người này trong D1 thuộc lĩnh vực máy ảnh: {len(tho)} dòng")
print(tho[["thời điểm", "parent_asin", "asin", "rating", "gộp trùng", "5-core", "tập"]].to_string(index=False))
n_gop = int((tho["gộp trùng"] == "giữ").sum()); n_k5 = int((tho["5-core"] == "giữ").sum())
print(f"Thô {len(tho)} dòng -> sau gộp trùng {n_gop} -> sau 5-core {n_k5} -> train {sum(t == 'train' for t in tho['tập'])}, "
      f"val {sum(t == 'val' for t in tho['tập'])}, test {sum(t == 'test' for t in tho['tập'])}")
print("Đánh giá của người này cho sản phẩm Electronics ngoài lĩnh vực máy ảnh đã bị bỏ ở bước lọc lĩnh vực.")
assert n_gop == int((Y0.user_id == ma_goc).sum()) and n_k5 == len(g409)
assert set(tho.loc[tho["tập"] != "—", "parent_asin"]) == set(g409.parent_asin)

# %%
# Đầu ra thứ hai của M1 — Danh mục sản phẩm: sản phẩm còn lại sau 5-core, kèm tiêu đề, danh mục, nơi bán (D2)
# và số mã con (biến thể, đếm trong D1). Đây là toàn bộ đầu vào của M2.
items, users = set(item_to_id), set(user_to_id)
meta = {}
with gzip.open(P_META, "rt", encoding="utf-8") as f:
    for line in f:
        m_ = json.loads(line)
        if m_["parent_asin"] in items:
            meta[m_["parent_asin"]] = {"parent_asin": m_["parent_asin"], "title": m_.get("title") or "",
                                       "categories": m_.get("categories") or [], "store": m_.get("store") or "",
                                       "cm_raw": m_.get("cm_raw") or ""}
assert set(meta) == items, f"thiếu thông tin {len(items - set(meta))} sản phẩm"
con = df[df.parent_asin.isin(items) & df.user_id.isin(users)].groupby("parent_asin").asin.agg(lambda s: sorted(set(s)))
child = con.to_dict()
ref_child = json.loads(tim("ref_child_asins_k5.json").read_text())
print(f"Số mã con: {len(child):,} sản phẩm; trùng bản dùng huấn luyện: {child == ref_child}")
KIEM["interim/child_asins_k5.json (so nội dung)"] = child == ref_child
with open(DATA / "interim/meta_k5_min.jsonl", "w", encoding="utf-8") as f:     # bộ nhớ đệm như 03_mount_compat
    for r_ in meta.values():
        f.write(json.dumps(r_, ensure_ascii=False) + "\n")
json.dump(child, open(DATA / "interim/child_asins_k5.json", "w", encoding="utf-8"))
DANH_MUC = pd.DataFrame([{"iid": item_to_id[a], "parent_asin": a, "title": meta[a]["title"],
                          "categories": " > ".join(meta[a]["categories"]), "store": meta[a]["store"],
                          "n_child_asin": len(child.get(a, []))} for a in sorted(items, key=item_to_id.get)])
DANH_MUC.to_csv(OUT / "M1_danh_muc_san_pham.csv", index=False)
rut = lambda x: x.assign(title=x.title.str[:48], categories=x.categories.str[:40])
print("Danh mục sản phẩm, 3 dòng đầu:")
print(rut(DANH_MUC.head(3)).to_string(index=False))
print("Người 409 — các sản phẩm trong lịch sử, theo Danh mục sản phẩm:")
print(rut(DANH_MUC[DANH_MUC.iid.isin(g409.iid)]).to_string(index=False))
assert len(DANH_MUC) == len(item_to_id) == 27_940
del df, d, Y0, Y, Y_moi
gc.collect()
dau_ra("M1",
       f"Tập tương tác: R_train train.txt {n_train:,} cặp ({kt(DATA / 'processed/train.txt')}), R_val val.txt "
       f"{len(R_val):,} cặp, R_test test.txt {len(R_test):,} cặp; user_map.json {len(user_to_id):,} người, "
       f"item_map.json {len(item_to_id):,} sản phẩm -> M4, M5, M6, M8, E1–E8, M9",
       f"Danh mục sản phẩm: out/M1_danh_muc_san_pham.csv, {len(DANH_MUC):,} dòng × {DANH_MUC.shape[1]} cột, "
       f"{kt(OUT / 'M1_danh_muc_san_pham.csv')} -> M2",
       file=[luu_ban(DATA / "processed" / f, "M1_" + f) for f in ("train.txt", "val.txt", "test.txt", "user_map.json",
             "item_map.json")] + ["M1_danh_muc_san_pham.csv", "M1_bang_2_3.csv"])

# %% [markdown]
# ## M2. Trích xuất thuộc tính kỹ thuật (chương 2, mục 2.3.1)
#
# | | |
# |---|---|
# | Đầu vào | **Danh mục sản phẩm** từ M1: `M1_danh_muc_san_pham.csv`, 27.940 dòng (tiêu đề, danh mục, nơi bán, số mã con) |
# | Xử lý | Luật đọc tiêu đề và danh mục (viết tay, kiểm trên tập giữ lại, Bảng 2.6): loại sản phẩm (thân / ống / phụ kiện / máy khác), ngàm, khổ cảm biến, cờ máy phim, cờ "không chắc" cho ống hãng thứ ba bán nhiều biến thể ngàm. Với ống: tiêu cự và khẩu độ đọc từ tiêu đề, xếp vào khoảng tiêu cự (2.2) và nhóm khẩu độ; nhãn mục đích chụp theo luật trên tiêu cự, khẩu độ. Chọn luật thay vì học máy vì tiêu đề Amazon có mẫu rõ (tên dòng máy, "18-55mm f/3.5-5.6") và cần giải thích được từng nhãn |
# | Đầu ra | **Bảng thuộc tính**: `out/M2_bang_thuoc_tinh.csv`, 27.940 dòng × 13 cột (iid, parent_asin, loại, ngàm, khổ, máy phim, không chắc, tiêu cự (mm), khoảng tiêu cự, khẩu độ, nhóm khẩu độ, mục đích, tiêu đề); đưa cho M3, M4, M11. Phần loại, ngàm, khổ, cờ được ghi thêm ở dạng code các bước sau đọc: `ai/data/kg/item_attributes.csv` (27.940 × 14), lưu ở `out/M2_item_attributes.csv` |
# | Code | `ai/pipeline/mount_detect.py`: `classify_item`; `ai/pipeline/lens_specs.py`: `read_title`, `focal_nodes`, `aperture_node`; `ai/pipeline/usecase_labels.py`: `UsecaseRules.label_lens` (luật trong `ai/config/usecase_rules.toml`) |
#
# Ví dụ: "Nikon D3100 DSLR Camera with 18-55mm…" khớp luật dòng máy "D3100" → **thân**, ngàm `nikon_f`, khổ `apsc`.

# %%
from mount_detect import classify_item
A = []
for asin in sorted(items, key=lambda a: item_to_id[a]):
    m_ = meta[asin]
    a = classify_item(m_["title"], m_["categories"], len(child.get(asin, [])))      # luật đọc tiêu đề + danh mục
    a.update(iid=item_to_id[asin], parent_asin=asin, n_child_asin=len(child.get(asin, [])), cm_raw=m_["cm_raw"],
             categories=" > ".join(m_["categories"]), title=m_["title"])
    A.append(a)
COT = ["iid", "parent_asin", "item_type", "mount", "khung", "may_phim", "mount_source", "evidence", "uncertain",
       "uncertain_reason", "n_child_asin", "cm_raw", "categories", "title"]
with open(DATA / "kg/item_attributes.csv", "w", encoding="utf-8", newline="") as f:
    w = csv.DictWriter(f, fieldnames=COT); w.writeheader()
    for a in A:
        w.writerow({c: a[c] for c in COT})
kiem_v3("kg/item_attributes.csv")
loai = pd.Series([a["item_type"] for a in A]).value_counts()
print("Loại sản phẩm (chương 2, mục 2.3.1: phụ kiện 24.301 / máy khác 1.757 / ống 1.339 / thân 543):")
print("  " + " | ".join(f"{k} {v:,} ({v / len(A) * 100:.2f}%)" for k, v in loai.items()))

# %%
import lens_specs as LS
from usecase_labels import UsecaseRules
UC = UsecaseRules()
so = lambda x: "" if x is None else f"{x:g}"
dong = []
for a in A:
    s = LS.read_title(a["title"]) if a["item_type"] == "ong" else None    # tiêu cự, khẩu độ: chỉ đọc cho ống
    tc = kh = ktc = nkh = ""
    if s:
        f1, f2, ap1, ap2 = s
        tc = so(f1) + ("-" + so(f2) if f2 else "")
        kh = "f/" + so(ap1) + ("-" + so(ap2) if ap2 else "")
        ktc, nkh = ", ".join(LS.focal_nodes(f1, f2)), LS.aperture_node(ap1)
    md = (", ".join(sorted(UC.label_lens(a["title"], a["mount"], a["khung"]), key=UC.labels.index))
          if a["item_type"] == "ong" else "")
    dong.append({"iid": a["iid"], "parent_asin": a["parent_asin"], "loại": a["item_type"], "ngàm": a["mount"],
                 "khổ": a["khung"], "máy phim": bool(a["may_phim"]), "không chắc": bool(a["uncertain"]),
                 "tiêu cự (mm)": tc, "khoảng tiêu cự": ktc, "khẩu độ": kh, "nhóm khẩu độ": nkh, "mục đích": md,
                 "tiêu đề": a["title"]})
BANG_TT2 = pd.DataFrame(dong)
BANG_TT2.to_csv(OUT / "M2_bang_thuoc_tinh.csv", index=False)
ong = BANG_TT2[BANG_TT2["loại"] == "ong"]
print(f"Ống đọc được tiêu cự + khẩu độ: {(ong['tiêu cự (mm)'] != '').sum():,} / {len(ong):,}; ống có ít nhất một "
      f"nhãn mục đích: {(ong['mục đích'] != '').sum():,}")
print("Ví dụ (2.2): ống 18-55mm chạm các khoảng", LS.focal_nodes(18, 55), "| khẩu độ f/3.5 ->", LS.aperture_node(3.5))
A_by_iid = {a["iid"]: a for a in A}
D3100 = next(i for i in g409.iid if A_by_iid[i]["item_type"] == "than")
hien = lambda x: x.assign(**{"tiêu đề": x["tiêu đề"].str[:40]}).drop(columns="parent_asin").to_string(index=False)
print("\nBảng thuộc tính — các sản phẩm trong lịch sử của người 409:")
print(hien(BANG_TT2[BANG_TT2.iid.isin(g409.iid)]))
vd_ong = [13212, 15485] + [int(BANG_TT2[(BANG_TT2["loại"] == "ong") & (BANG_TT2["ngàm"] == m) &
                                       (BANG_TT2["mục đích"] != "")].iid.iloc[0]) for m in ("canon_ef", "sony_e", "mft")]
print("\nBảng thuộc tính — vài ống (hai ống đứng đầu gợi ý của 409 và ống đầu tiên có nhãn mục đích của ba ngàm khác):")
print(hien(BANG_TT2[BANG_TT2.iid.isin(vd_ong)]))
assert len(A) == len(item_to_id) and A_by_iid[D3100]["mount"] == "nikon_f"
dau_ra("M2", f"Bảng thuộc tính: out/M2_bang_thuoc_tinh.csv, {len(BANG_TT2):,} dòng × {BANG_TT2.shape[1]} cột, "
             f"{kt(OUT / 'M2_bang_thuoc_tinh.csv')} -> M3, M4, M11",
       f"dạng code các bước sau đọc: ai/data/kg/item_attributes.csv, {len(A):,} dòng × {len(COT)} cột, "
       f"{kt(DATA / 'kg/item_attributes.csv')}",
       file=["M2_bang_thuoc_tinh.csv", luu_ban(DATA / "kg/item_attributes.csv", "M2_item_attributes.csv")])

# %% [markdown]
# ## M3. Dựng ma trận tương thích (chương 2, mục 2.3.2)
#
# | | |
# |---|---|
# | Đầu vào | Cột loại, ngàm, khổ, máy phim, không chắc của **Bảng thuộc tính** (M2): 537 thân và 1.167 ống đọc ra đúng một ngàm; 134 ống "không chắc" không vào ma trận |
# | Xử lý | Với mỗi cặp (thân b, ống l): duyệt 22 luật ngàm từ trên xuống, **luật đầu tiên khớp quyết định mức**; không luật nào khớp → `incompatible`. Mỗi ô nhận một trong 5 mức: `compatible_with` (lắp trực tiếp), `crops_sensor` (lắp trực tiếp, bị cắt khung), `requires_adapter` (cần ngàm chuyển), `incompatible` (không lắp được), `unknown` (chưa biết). "Lắp được" = hai mức đầu, tập 𝒬⁺ = {compatible_with, crops_sensor}; 𝒬⁻ = {requires_adapter, incompatible} là chắc chắn không lắp trực tiếp; `unknown` không thuộc hai tập. Dùng luật vì so tên ngàm là không đủ: cùng hãng chưa chắc lắp được (ống EF-S không lắp lên thân EF), khác ngàm vẫn có thể lắp được (ống EF lắp lên thân EF-S) hoặc lắp qua ngàm chuyển (ống Sony A lên thân Sony E), thân máy phim cùng ngàm chưa biết có đo sáng, lấy nét được không; những điều này chỉ có trong tài liệu của hãng. 22 luật nằm trong `ai/config/mount_rules.toml`, là phần xử lý của M3, không phải dữ liệu đầu vào |
# | Đầu ra | **Ma trận tương thích M**: 537 hàng (thân) × 1.033 cột (ống), int8, mỗi ô một mã mức 0–4; `out/M3_ma_tran_M.npz` (kèm tên mức, asin của hàng và cột), `out/M3_ma_tran_M.csv`, `out/M3_body_index.json`, `out/M3_lens_index.json`; đưa cho M4, M8, M10, E2. Hai dạng suy ra từ M cho các bước sau (code các bước sau đọc): `compatibility_matrix.npz` (ô = 1 khi M_bl ∈ 𝒬⁺), `unknown_mask.npz` (ô = 1 khi M_bl = `unknown`), chỉ là hai cách lưu của cùng ma trận M; mức của mọi cặp kể cả ống "không chắc": `compat_pairs.csv`. File lưu của ba phần này: `out/M3_compatibility_matrix.npz`, `out/M3_unknown_mask.npz`, `out/M3_compat_pairs.csv`. Kèm bảng 22 luật `out/M3_bang_luat.csv` và một mảnh 8 × 8 của M `out/M3_manh_8x8.csv` |
# | Code | `ai/pipeline/03_mount_compat.py`: lớp `Rules` (`Rules.level`); dựng M viết trong ô |

# %%
m03 = importlib.import_module("03_mount_compat")
luat = m03.Rules("ai/config/mount_rules.toml")
cfg_luat = tomllib.load(open("ai/config/mount_rules.toml", "rb"))
from urllib.parse import urlparse
KC = {"dinh_nghia": "định nghĩa (cùng ngàm, vòng ảnh phủ cảm biến)", "quyet_dinh_nhom": "quyết định của nhóm"}
ghep = lambda v: v if isinstance(v, str) else " / ".join(v)

def nguon_rut_gon(r_):
    cc = r_.get("can_cu", [])
    ten_mien = sorted({urlparse(cfg_luat["sources"][c["source"]]["url"]).netloc.removeprefix("www.") for c in cc})
    return "; ".join(ten_mien) + (f" ({KC[r_['kiem_chung']]})" if r_.get("kiem_chung") in KC else "") if ten_mien \
        else KC.get(r_.get("kiem_chung"), "")

BANG_LUAT = pd.DataFrame([{
    "thứ tự": k + 1, "id": r_["id"],
    "ngàm thân": ghep(r_["body_mount"]) + (" (thân máy phim)" if r_.get("body_film") else "")
                 + (f" (khung {ghep(r_['body_khung'])})" if r_.get("body_khung", "*") != "*" else ""),
    "ngàm ống": "cùng ngàm thân" if r_["lens_mount"] == "=" else ghep(r_["lens_mount"]),
    "khung ống": "phủ khổ thân" if r_["lens_khung"] == "covers_body" else ghep(r_["lens_khung"]),
    "mức": r_["level"], "nguồn rút gọn": nguon_rut_gon(r_)} for k, r_ in enumerate(luat.rules)])
BANG_LUAT.to_csv(OUT / "M3_bang_luat.csv", index=False)
print(f"Bộ {len(luat.rules)} luật dùng trong xử lý M3, viết từ tài liệu hãng (ai/config/mount_rules.toml); luật đầu "
      f"tiên khớp quyết định mức; không luật nào khớp -> {luat.default}:")
print(BANG_LUAT.to_string(index=False))
assert len(luat.rules) == 22

# %%
mot_ngam = lambda m: m not in ("khong_co", "khong_ro", "nhieu", "") and ">" not in m
than = [a for a in A if a["item_type"] == "than" and mot_ngam(a["mount"])]
ong_all = [a for a in A if a["item_type"] == "ong" and mot_ngam(a["mount"])]
ong_M = [a for a in ong_all if not a["uncertain"]]
print(f"Thân vào M {len(than):,} | ống 1 ngàm {len(ong_all):,}, trong đó 'không chắc' {len(ong_all) - len(ong_M)} "
      f"-> ống vào M {len(ong_M):,}")
b_idx = {a["parent_asin"]: k for k, a in enumerate(than)}
l_idx = {a["parent_asin"]: k for k, a in enumerate(ong_M)}
MA = {"incompatible": 0, "compatible_with": 1, "crops_sensor": 2, "requires_adapter": 3, "unknown": 4}   # mã <-> mức
MUC = list(MA)
M = np.zeros((len(than), len(ong_M)), dtype=np.int8)
dem_muc, dem_luat, n_cu = Counter(), Counter(), 0
with open(DATA / "kg/compat_pairs.csv", "w", encoding="utf-8", newline="") as f:
    w = csv.writer(f)
    w.writerow(["body_asin", "body_iid", "lens_asin", "lens_iid", "level", "rule_id", "lens_uncertain", "crop_unknown"])
    for b in than:
        for l in ong_all:
            muc, rid, cu = luat.level(b["mount"], b["khung"] or "khong_ro", l["mount"], l["khung"] or "khong_ro",
                                      b["may_phim"])
            if l["uncertain"]:
                dem_muc["(ống không chắc) " + muc] += 1
            else:
                M[b_idx[b["parent_asin"]], l_idx[l["parent_asin"]]] = MA[muc]       # một ô của M
                dem_muc[muc] += 1; dem_luat[rid or "(mặc định)"] += 1; n_cu += cu
            if muc != "incompatible":
                w.writerow([b["parent_asin"], b["iid"], l["parent_asin"], l["iid"], muc, rid, int(l["uncertain"]), int(cu)])
from scipy.sparse import csr_matrix, save_npz, load_npz
M_sp = csr_matrix(((M == 1) | (M == 2)).astype(np.int8))     # dạng suy ra 1: lắp được
U_sp = csr_matrix((M == 4).astype(np.int8))                   # dạng suy ra 2: chưa biết
save_npz(DATA / "kg/compatibility_matrix.npz", M_sp); save_npz(DATA / "kg/unknown_mask.npz", U_sp)
json.dump(b_idx, open(DATA / "kg/body_index.json", "w", encoding="utf-8"), indent=1)
json.dump(l_idx, open(DATA / "kg/lens_index.json", "w", encoding="utf-8"), indent=1)
np.savez_compressed(OUT / "M3_ma_tran_M.npz", M=M, muc=np.array(MUC), body_asin=np.array([a["parent_asin"] for a in than]),
                    lens_asin=np.array([a["parent_asin"] for a in ong_M]))
shutil.copyfile(DATA / "kg/body_index.json", OUT / "M3_body_index.json")
shutil.copyfile(DATA / "kg/lens_index.json", OUT / "M3_lens_index.json")
pd.DataFrame(M, index=pd.Index([a["iid"] for a in than], name="body_iid \\ lens_iid"),
             columns=[a["iid"] for a in ong_M]).to_csv(OUT / "M3_ma_tran_M.csv")
print(f"M: {M.shape[0]} × {M.shape[1]:,}, kiểu {M.dtype}, {M.nbytes:,} B trong bộ nhớ. Chú giải mã ↔ mức: "
      + ", ".join(f"{k} = {m}" for m, k in MA.items()))

# %%
ten_ngan = lambda a: re.sub(r"\s+", " ", a["title"]).strip()[:22]
nhan_than = lambda a: f"{ten_ngan(a)} [{a['mount']}/{a['khung'] or '?'}{'/phim' if a['may_phim'] else ''}]"
nhan_ong = lambda a: f"{a['iid']} {ten_ngan(a)[:16]} [{a['mount']}/{a['khung'] or '?'}]"
chon = lambda ds, dk: next((a for a in ds if dk(a)), None)
B8 = [A_by_iid[D3100],
      chon(than, lambda a: a["mount"] == "canon_efs" and not a["may_phim"]),
      chon(than, lambda a: a["mount"] == "canon_ef" and a["khung"] == "ff" and not a["may_phim"]),
      chon(than, lambda a: a["may_phim"] and a["mount"] == "nikon_f") or chon(than, lambda a: a["may_phim"]),
      chon(than, lambda a: a["mount"] == "nikon_f" and a["khung"] == "ff" and not a["may_phim"]),
      chon(than, lambda a: a["mount"] == "sony_e" and a["khung"] == "ff"),
      chon(than, lambda a: a["mount"] == "canon_rf"),
      chon(than, lambda a: a["mount"] == "mft")]
L8 = [A_by_iid[13212], A_by_iid[15485],
      chon(ong_M, lambda a: a["mount"] == "canon_ef" and a["khung"] == "ff"),
      chon(ong_M, lambda a: a["mount"] == "canon_efs"),
      chon(ong_M, lambda a: a["mount"] == "nikon_f" and a["khung"] == "ff"),
      chon(ong_M, lambda a: a["mount"] == "sony_a"),
      chon(ong_M, lambda a: a["mount"] == "sony_e" and a["khung"] == "apsc"),
      chon(ong_M, lambda a: a["mount"] == "mft")]
B8, L8 = [a for a in B8 if a], [a for a in L8 if a]
MANH = pd.DataFrame([[MUC[M[b_idx[b["parent_asin"]], l_idx[l["parent_asin"]]]] for l in L8] for b in B8],
                    index=[nhan_than(b) for b in B8], columns=[f"ống {k + 1}" for k in range(len(L8))])
print(f"Một mảnh {len(B8)} thân × {len(L8)} ống của M (ô ghi tên mức). Các ống ở cột:")
for k, l in enumerate(L8):
    print(f"  ống {k + 1}: {nhan_ong(l)} | {l['title'][:70]}")
print(MANH.to_string())
MANH.to_csv(OUT / "M3_manh_8x8.csv")

# %%
tong = M.size
print("Đếm 5 mức trên M (Bảng 2.7 chương 2):")
BANG_2_7 = {"compatible_with": 70_472, "crops_sensor": 2_248, "requires_adapter": 16_301, "incompatible": 459_854,
            "unknown": 5_846}
for m, k in MA.items():
    n = int((M == k).sum())
    print(f"  mã {k} {m:<17} {n:>8,} ô ({n / tong * 100:5.2f}%) | Bảng 2.7 {BANG_2_7[m]:>8,} | "
          f"{'KHỚP' if n == BANG_2_7[m] else 'LỆCH'}")
ngam_b = np.array([a["mount"] for a in than], dtype=object); ngam_l = np.array([a["mount"] for a in ong_M], dtype=object)
cung = ngam_b[:, None] == ngam_l[None, :]
lap = (M == 1) | (M == 2)
print(f"Cặp lắp được, M_bl ∈ 𝒬⁺ (mã 1, 2): {int(lap.sum()):,} = cùng ngàm {int((lap & cung).sum()):,} + khác ngàm "
      f"{int((lap & ~cung).sum()):,}. Cặp cùng ngàm: không lắp được {int((cung & (M == 0)).sum()):,}, "
      f"chưa biết (unknown) {int((cung & (M == 4)).sum()):,}")
r_, c_ = np.nonzero(lap & ~cung)
print("Cặp khác ngàm vẫn lắp được (vì sao cần luật hãng):", dict(Counter(zip(ngam_b[r_], ngam_l[c_]))))
r_, c_ = np.nonzero(cung & (M == 4))
print("Cặp cùng ngàm chưa biết, theo ngàm (thân máy phim, luật 1):", dict(Counter(ngam_b[r_])))
r_, c_ = np.nonzero(M == 3)
print("Cặp cần ngàm chuyển (thân, ống):", dict(Counter(zip(ngam_b[r_], ngam_l[c_]))))

# %%
r409 = b_idx[id_to_asin[D3100]]
print(f"Người 409 — hàng của D3100 (iid {D3100}, hàng {r409}) trong M:")
for m, k in MA.items():
    cot_ = np.flatnonzero(M[r409] == k)
    print(f"  {m:<17} {len(cot_):>4} ống" + (f", vd: {[nhan_ong(ong_M[c]) for c in cot_[:3]]}" if len(cot_) else ""))
# Kiểm: hai dạng suy ra từ M trùng từng ô với file các bước sau đọc và với bản dùng huấn luyện
M_doc, U_doc = load_npz(DATA / "kg/compatibility_matrix.npz").toarray(), load_npz(DATA / "kg/unknown_mask.npz").toarray()
M_ref, U_ref = load_npz(tim("ref_compatibility_matrix.npz")).toarray(), load_npz(tim("ref_unknown_mask.npz")).toarray()
ok1 = np.array_equal(M_doc == 1, np.isin(M, [1, 2])) and np.array_equal(M_doc, M_ref)
ok2 = np.array_equal(U_doc == 1, M == 4) and np.array_equal(U_doc, U_ref)
print(f"compatibility_matrix.npz = (M là lắp được) từng ô: {ok1} | unknown_mask.npz = (M là unknown) từng ô: {ok2} "
      "| cả hai trùng bản dùng huấn luyện")
KIEM["kg/compatibility_matrix.npz (so từng ô)"], KIEM["kg/unknown_mask.npz (so từng ô)"] = ok1, ok2
cp = pd.read_csv(DATA / "kg/compat_pairs.csv")
cp = cp[cp.lens_uncertain == 0]
ok3 = all(MUC[M[b_idx[b], l_idx[l]]] == m for b, l, m in zip(cp.body_asin, cp.lens_asin, cp.level)) \
      and len(cp) == int((M != 0).sum())
print(f"compat_pairs.csv (ống trong M) trùng mức từng ô của M: {ok3}")
stats3 = {"n_items": len(A), "item_type": dict(Counter(a["item_type"] for a in A)), "n_bodies_in_M": M.shape[0],
          "n_lenses_in_M": M.shape[1], "n_lenses_uncertain": len(ong_all) - len(ong_M), "M_nnz": int(M_sp.nnz),
          "unknown_nnz": int(U_sp.nnz), "pairs_total": tong, "M_crop_unknown": n_cu, "pairs_by_level": dict(dem_muc),
          "pairs_by_rule": dict(dem_luat), "rules_file": "ai/config/mount_rules.toml"}
json.dump(stats3, open(DATA / "kg/mount_compat_stats.json", "w", encoding="utf-8"), indent=2, ensure_ascii=False)
kiem_v3("kg/compat_pairs.csv", "kg/body_index.json", "kg/lens_index.json", "kg/mount_compat_stats.json")
assert ok1 and ok2 and ok3 and M.shape == (537, 1033)
dau_ra("M3", f"Ma trận tương thích M: {M.shape[0]} × {M.shape[1]:,}, int8, mã 0–4; out/M3_ma_tran_M.npz "
             f"({kt(OUT / 'M3_ma_tran_M.npz')}), out/M3_ma_tran_M.csv, out/M3_body_index.json, out/M3_lens_index.json "
             "-> M4, M8, M10, E2",
       f"hai dạng suy ra từ M: compatibility_matrix.npz ({M_sp.nnz:,} ô = 1), unknown_mask.npz ({U_sp.nnz:,} ô = 1); "
       f"compat_pairs.csv {len(pd.read_csv(DATA / 'kg/compat_pairs.csv')):,} dòng ({kt(DATA / 'kg/compat_pairs.csv')})",
       file=["M3_ma_tran_M.npz", "M3_ma_tran_M.csv", "M3_body_index.json", "M3_lens_index.json"]
            + [luu_ban(DATA / "kg" / f, "M3_" + f) for f in ("compatibility_matrix.npz", "unknown_mask.npz", "compat_pairs.csv")]
            + ["M3_bang_luat.csv", "M3_manh_8x8.csv"])

# %% [markdown]
# ## M4. Dựng đồ thị tri thức (chương 2, mục 2.3.3)
#
# | | |
# |---|---|
# | Đầu vào | R_train trong **Tập tương tác** (M1, `train.txt`, 460.193 cặp); **Bảng thuộc tính** (M2: loại, ngàm, khổ, tiêu cự, khẩu độ, mục đích); **Ma trận tương thích** (M3: các ô thuộc 𝒬⁺ và các ô requires_adapter, đọc qua `compat_pairs.csv`, `compatibility_matrix.npz`, `unknown_mask.npz`) |
# | Xử lý | Tạo 7 loại đỉnh (người, sản phẩm, ngàm, khổ, khoảng tiêu cự, nhóm khẩu độ, mục đích) và 9 loại cạnh xuôi, thêm chiều ngược cho mỗi loại (18 loại). Đồ thị dị loại vì cần nối hành vi (người–sản phẩm) với tri thức kỹ thuật (sản phẩm–thuộc tính, thân–ống) để kênh phần cứng học và để dựng câu giải thích. Tách đồ thị con phần cứng H (thân, ống, ngàm, khổ, mục đích) cho M6. Script tự kiểm 7 nhóm điều kiện toàn vẹn |
# | Đầu ra | **Đồ thị tri thức**: G = `kg_hetero.pt` (PyG HeteroData; 95.646 đỉnh, 1.116.950 cạnh, 18 loại), 9 file cạnh `kg_edges_*.csv`, `kg_node_index.json`; H (1.822 đỉnh, 186.338 cạnh, 14 quan hệ) dựng lúc chạy từ G; đưa cho M6 (H), M11 (G, H). File lưu: `out/M4_kg_hetero.pt`, 9 file `out/M4_kg_edges_*.csv`, `out/M4_kg_node_index.json`, `out/M4_H.npz` (edge_index, edge_type, tên quan hệ, loại và tên từng đỉnh của H), hai bảng đếm `out/M4_loai_dinh.csv`, `out/M4_loai_canh.csv` |
# | Code | `ai/pipeline/04_build_knowledge_graph.py`: `main` (đỉnh, cạnh khởi tạo ở BƯỚC 2–9, bảng dưới ghi số dòng); `ai/pipeline/cakg_model.py`: `build_h` |

# %%
r = subprocess.run([sys.executable, "ai/pipeline/04_build_knowledge_graph.py", "--run-label", "kaggle_pipeline",
                    "--overwrite"],  # bản clone có sẵn file đồ thị trong git: ghi đè bằng bản vừa dựng
                   capture_output=True, text=True)
dong = r.stdout.splitlines()
dau = next(k for k, l in enumerate(dong) if l.startswith("[interacted_with]"))
cuoi = next(k for k, l in enumerate(dong) if l.startswith("HeteroData:"))
print("Script dựng đồ thị, các bước tạo cạnh:")
print("\n".join(dong[dau:cuoi + 1]))
dat = Counter(int(m.group(1)) for l in dong if (m := re.search(r"\[(\d)\] ĐẠT", l)))
sai = [l.strip() for l in dong if "] SAI:" in l]
# Kiểm tra 7 của script chạy thử một lớp RGCNConv trên GPU; máy CPU chỉ trượt đúng điều kiện "thiết bị = cuda"
# (đầu ra đã ghi đủ, đọc lại khớp từng tensor). Khi đó so kg_hetero.pt với bản dùng huấn luyện từng tensor ở dưới.
chi_vi_cpu = (len(sai) == 1 and sai[0].startswith("[7]") and "khớp từng tensor: True" in sai[0] and "trên cpu" in sai[0])
assert (r.returncode == 0 and not sai) or chi_vi_cpu, "\n".join(sai) + r.stderr[-3000:]
print(f"\nKiểm tra toàn vẹn của script, nhóm 1–6: {sum(dat[k] for k in range(1, 7))} điều kiện ĐẠT, 0 điều kiện sai")
kiem_v3("kg/kg_node_index.json", "kg/kg_stats.json", *[f"kg/kg_edges_{x}.csv" for x in (
    "interacted_with", "compatible_with", "crops_sensor", "requires_adapter", "has_spec_mount",
    "has_spec_sensor_format", "has_spec_focal_range", "has_spec_aperture_class", "suitable_for")])
G = torch.load(DATA / "kg/kg_hetero.pt", weights_only=False)
G_ref = torch.load(tim("ref_kg_hetero.pt"), weights_only=False)
G_trung = (set(G.edge_types) == set(G_ref.edge_types)
           and all(torch.equal(G[et].edge_index, G_ref[et].edge_index) for et in G_ref.edge_types)
           and all(torch.equal(G[nt].x, G_ref[nt].x) for nt in G_ref.node_types if "x" in G_ref[nt]))
KIEM["kg/kg_hetero.pt (so từng tensor)"] = G_trung
assert G_trung
if chi_vi_cpu:
    print("Kiểm tra 7 cần GPU, bỏ qua trên CPU; thay bằng so kg_hetero.pt từng tensor: trùng")
else:
    print("Kiểm tra 7 (GPU): ĐẠT; kg_hetero.pt so từng tensor với bản dùng huấn luyện: trùng")

# %%
src04 = open("ai/pipeline/04_build_knowledge_graph.py", encoding="utf-8").read().splitlines()
BUOC = {int(m.group(1)): k + 1 for k, l in enumerate(src04) if (m := re.search(r"BƯỚC (\d+):", l))}
cho = lambda b: f"04_build_knowledge_graph.py: main, BƯỚC {b} (dòng {BUOC[b]})"
LOAI_DINH = [("user", "người dùng", "M1: user_map.json (mọi người của Tập tương tác)", 9),
             ("item", "sản phẩm", "M1: item_map.json; đặc trưng x: loại (M2), tiêu cự, khẩu độ (M2)", 2),
             ("mount", "ngàm", "M2: cột ngàm (ngàm đơn và hai phía của ngàm chuyển)", 5),
             ("sensor_format", "khổ cảm biến", "M2: cột khổ (7 khổ cố định trong script)", 6),
             ("focal_range", "khoảng tiêu cự", "M2: khoảng tiêu cự (6 khoảng, lens_specs.FOCAL_BINS)", 7),
             ("aperture_class", "nhóm khẩu độ", "M2: nhóm khẩu độ (5 nhóm, lens_specs.APER_BINS)", 7),
             ("usecase", "mục đích chụp", "M2: mục đích (usecase_rules.toml)", 8)]
BANG_DINH = pd.DataFrame([{"loại đỉnh": nt, "nghĩa": ng, "số đỉnh": G[nt].num_nodes, "lấy từ": tu,
                           "khởi tạo trong code": cho(b) + (", tạo nút ở BƯỚC 9" if b != 9 else "")}
                          for nt, ng, tu, b in LOAI_DINH])
LOAI_CANH = [(("user", "interacted_with", "item"), "R_train của Tập tương tác (M1)", 3),
             (("item", "compatible_with", "item"), "ô mức compatible_with của M (M3, qua compat_pairs.csv)", 4),
             (("item", "crops_sensor", "item"), "ô mức crops_sensor của M (M3)", 4),
             (("item", "requires_adapter", "item"), "ô mức requires_adapter của M (M3)", 4),
             (("item", "has_spec", "mount"), "cột ngàm của Bảng thuộc tính (M2)", 5),
             (("item", "has_spec", "sensor_format"), "cột khổ (M2)", 6),
             (("item", "has_spec", "focal_range"), "khoảng tiêu cự (M2)", 7),
             (("item", "has_spec", "aperture_class"), "nhóm khẩu độ (M2)", 7),
             (("item", "suitable_for", "usecase"), "mục đích (M2)", 8)]
BANG_CANH = pd.DataFrame([{"loại cạnh": et[1], "từ → tới": f"{et[0]} → {et[2]}" + (
    " (thân → ống)" if et[0] == et[2] == "item" else ""), "số cạnh": G[et].num_edges, "dựng từ": tu,
    "khởi tạo trong code": cho(b)} for et, tu, b in LOAI_CANH])
print(f"G: {sum(G[nt].num_nodes for nt in G.node_types):,} đỉnh, {sum(G[et].num_edges for et in G.edge_types):,} "
      f"cạnh (cả chiều ngược), {len(G.edge_types)} loại cạnh. Bảy loại đỉnh:")
print(BANG_DINH.to_string(index=False))
print(f"\nChín loại cạnh xuôi (mỗi loại có thêm chiều ngược rev_*, thêm ở {cho(9)} bằng ToUndirected):")
print(BANG_CANH.to_string(index=False))
BANG_DINH.to_csv(OUT / "M4_loai_dinh.csv", index=False); BANG_CANH.to_csv(OUT / "M4_loai_canh.csv", index=False)
assert sum(G[nt].num_nodes for nt in G.node_types) == 95_646 and len(G.edge_types) == 18

# %%
# Kiểm tay: cạnh interacted_with = đúng các cặp của R_train; compatible_with ∪ crops_sensor = đúng các ô của M thuộc 𝒬⁺;
# cạnh has_spec tiêu cự, khẩu độ, suitable_for = đúng các cột tương ứng của Bảng thuộc tính (M2)
ei = G["user", "interacted_with", "item"].edge_index
assert set(zip(ei[0].tolist(), ei[1].tolist())) == {(u, i) for u, its in R_train.items() for i in its}
m1 = set()
for rel in ("compatible_with", "crops_sensor"):
    e_ = G["item", rel, "item"].edge_index
    m1 |= set(zip(e_[0].tolist(), e_[1].tolist()))
thanM = {k: item_to_id[a] for a, k in b_idx.items()}; ongM = {k: item_to_id[a] for a, k in l_idx.items()}
assert m1 == {(thanM[r_], ongM[c_]) for r_, c_ in zip(*np.nonzero(np.isin(M, [1, 2])))}
ke = {x: pd.read_csv(DATA / f"kg/kg_edges_{x}.csv") for x in ("interacted_with", "has_spec_mount",
      "has_spec_sensor_format", "has_spec_focal_range", "has_spec_aperture_class", "suitable_for", "compatible_with",
      "crops_sensor", "requires_adapter")}
tach = lambda cot: {(i, v) for i, s in zip(BANG_TT2.iid, BANG_TT2[cot]) if s for v in s.split(", ")}
ok_m2 = {"tiêu cự": set(zip(ke["has_spec_focal_range"].iid, ke["has_spec_focal_range"].focal_range)) == tach("khoảng tiêu cự"),
         "khẩu độ": set(zip(ke["has_spec_aperture_class"].iid, ke["has_spec_aperture_class"].aperture_class)) == tach("nhóm khẩu độ"),
         "mục đích": set(zip(ke["suitable_for"].iid, ke["suitable_for"].usecase)) == tach("mục đích")}
print("Kiểm tay: interacted_with = R_train (460.193 cặp) ĐÚNG; compatible_with ∪ crops_sensor = ô của M thuộc 𝒬⁺ ĐÚNG")
print("Cạnh has_spec / suitable_for trùng Bảng thuộc tính (M2):", ok_m2)
assert all(ok_m2.values())

# %%
# Đồ thị con phần cứng H; người 409 và D3100 trong G; lưu đầu ra của M4
import torch_geometric
import cakg_model as CK
MOI_TRUONG["pyg"] = torch_geometric.__version__
print("torch-geometric", MOI_TRUONG["pyg"])
H = CK.build_h()
print(f"\nH: {H.n_nodes:,} đỉnh ({len(H.item_loc):,} sản phẩm, {len(H.node_names['mount'])} ngàm, "
      f"{len(H.node_names['sensor_format'])} khổ, {len(H.node_names['usecase'])} mục đích), {H.ei.size(1):,} cạnh, "
      f"{len(H.rel_names)} quan hệ; khởi tạo ở cakg_model.py: build_h")
print("  cạnh xuôi của H:", H.counts)
print("\nNgười 409 và D3100 trong G:")
print("  409 —interacted_with→", ke["interacted_with"].query("uid == @U409").iid.tolist(), "(chỉ các món train)")
for x, cot in (("has_spec_mount", "mount"), ("has_spec_sensor_format", "sensor_format")):
    print(f"  D3100 —{x}→", ke[x].query("iid == @D3100")[cot].tolist())
for x in ("compatible_with", "crops_sensor", "requires_adapter"):
    print(f"  D3100 —{x}→ {len(ke[x].query('body_iid == @D3100')):,} ống, vd {ke[x].query('body_iid == @D3100').lens_iid.tolist()[:5]}")
for l in (13212, 15485):
    print(f"  ống {l} —has_spec→", [ke[x].query("iid == @l")[c].tolist() for x, c in (("has_spec_focal_range", "focal_range"),
          ("has_spec_aperture_class", "aperture_class"))], "—suitable_for→", ke["suitable_for"].query("iid == @l").usecase.tolist())
print("  D3100 trong H: đỉnh cục bộ", H.item_loc[D3100])
assert H.n_nodes == 1822 and H.ei.size(1) == 186_338 and D3100 in H.item_loc
# Loại và tên từng đỉnh của H theo số thứ tự cục bộ (sản phẩm: tên = iid), lưu cùng cạnh của H
LOAI_H = ["item"] * len(H.item_loc) + [t_ for t_ in ("mount", "sensor_format", "usecase") for _ in H.node_names[t_]]
TEN_H = [str(i) for i in sorted(H.item_loc, key=H.item_loc.get)] + [x for t_ in ("mount", "sensor_format", "usecase")
                                                                    for x in H.node_names[t_]]
assert len(LOAI_H) == len(TEN_H) == H.n_nodes and all(H.off[t_] == LOAI_H.index(t_) for t_ in H.off)
F_M4 = [luu_ban(p, "M4_" + p.name) for p in (DATA / "kg/kg_hetero.pt", *sorted((DATA / "kg").glob("kg_edges_*.csv")),
                                             DATA / "kg/kg_node_index.json")]
F_M4.append(luu_mang("M4_H.npz", nen=True, edge_index=H.ei, edge_type=H.et, rel_names=H.rel_names, loai_dinh=LOAI_H,
                     ten_dinh=TEN_H))
dau_ra("M4", f"Đồ thị tri thức G: kg_hetero.pt ({kt(DATA / 'kg/kg_hetero.pt')}), "
             f"{sum(G[nt].num_nodes for nt in G.node_types):,} đỉnh, {sum(G[et].num_edges for et in G.edge_types):,} "
             f"cạnh, {len(G.edge_types)} loại; 9 file kg_edges_*.csv; kg_node_index.json -> M11",
       f"H: {H.n_nodes:,} đỉnh, {H.ei.size(1):,} cạnh, {len(H.rel_names)} quan hệ (dựng lúc chạy) -> M6, M11",
       file=F_M4 + ["M4_loai_dinh.csv", "M4_loai_canh.csv"])

# %% [markdown]
# ## M5. Kênh hành vi – LightGCN (chương 2, mục 2.4.1)
#
# | | |
# |---|---|
# | Đầu vào | R_train trong **Tập tương tác** (M1, `train.txt`, 460.193 cặp), dựng thành đồ thị hai phía người–sản phẩm |
# | Xử lý | Ma trận kề chuẩn hóa Â (cạnh u–i có trọng số 1/√(\|N_u\|·\|N_i\|)); lan truyền 3 lớp (2.3); lấy trung bình 4 lớp (2.4); điểm hành vi ŷ = e_uᵀe_i. Chọn LightGCN vì chỉ giữ phép lan truyền trên đồ thị, không có ma trận biến đổi hay hàm kích hoạt, nên ít tham số và hợp dữ liệu thưa |
# | Đầu ra | **Vector hành vi**: e_u (67.661 × 64), e_i (27.940 × 64), float32, cùng một không gian; điểm là tích vô hướng, không chuẩn hóa. Đưa cho M7, M11. File lưu: `out/M5_vector_lightgcn.npz` (e_u, e_i của LightGCN đối chứng), `out/M5_vector_cakg.npz` (e_u, e_i kênh hành vi của CaKG-Rec), kèm 4 bảng `out/M5_xem_nhanh_*.csv` (1.000 vector đầu) |
# | Code | `ai/pipeline/05b_lightgcn_train.py`: `build_norm_adj`, lớp `LightGCN` (`propagate`); lan truyền viết lại trong ô để so |
#
# Tham số lớp 0 (e⁽⁰⁾) là thứ M8 học. Để in **giá trị đã học**, ô thứ hai nạp checkpoint của lần huấn luyện chính (đầu
# ra của M8, kiểm sha256 ở đây và tổng kết ở M8). Hai mô hình được nạp: **LightGCN đối chứng** (huấn luyện độc lập, là
# mô hình đóng vào Gói mô hình ở E8) và **CaKG-Rec** (có kênh hành vi LightGCN bên trong).

# %%
import common_05 as C, eval_05 as E, train_05 as T, eval_cakg as EC
L05B = importlib.import_module("05b_lightgcn_train")
CKT = importlib.import_module("06_cakg_train")
train = C.load_train()
assert train == {u: set(v) for u, v in R_train.items()}          # đầu vào M5 = R_train của M1
N_U, N_I = C.N_USERS, C.N_ITEMS
pu, pi_ = T.train_pairs(train)
hang = np.concatenate([pu, N_U + pi_]); cot = np.concatenate([N_U + pi_, pu])
bac = np.bincount(hang, minlength=N_U + N_I).astype(np.float64)              # |N_u|, |N_i|
dis = np.zeros(N_U + N_I); dis[bac > 0] = bac[bac > 0] ** -0.5
A_hat = torch.sparse_coo_tensor(torch.as_tensor(np.stack([hang, cot])),
                                torch.as_tensor(dis[hang] * dis[cot], dtype=torch.float32), (N_U + N_I,) * 2).coalesce().to(DEV)
A_ref = L05B.build_norm_adj(train, N_U, N_I).to(DEV)
assert torch.equal(A_hat.indices(), A_ref.indices()) and torch.allclose(A_hat.values(), A_ref.values())
print(f"Â: {N_U + N_I:,} đỉnh, {A_hat._nnz():,} phần tử khác 0 (= 2 × 460.193), trùng build_norm_adj của repo. "
      f"Ví dụ cạnh 409–D3100: 1/√({int(bac[U409])}·{int(bac[N_U + D3100])}) = {dis[U409] * dis[N_U + D3100]:.5f}")

def lan_truyen_lightgcn(A_hat, E0, n_lop=3):
    """(2.3): e^(l+1) = Â e^(l)  (tổng tin từ hàng xóm, chia √(|N_u||N_i|));  (2.4): e = trung bình các lớp 0..n_lop."""
    tong, Ek = E0, E0
    for _ in range(n_lop):
        Ek = torch.sparse.mm(A_hat, Ek)
        tong = tong + Ek
    return tong / (n_lop + 1)

# %%
# Nạp checkpoint của lần huấn luyện chính (seed 1, chọn trên val), kiểm sha256 với sha ghi ở lần chấm test
SHA_GHI = {"lightgcn": json.loads(tim("v3_c9lg_s1_summary.json").read_text())["best_pt_sha256"],
           "cakg": json.loads(tim("v3_c9_cakg_s1_summary.json").read_text())["best_pt_sha256"]}
CKPT, CKPT_BANG = {}, []
thu_muc = lambda argv: argv[argv.index("--run-dir") + 1].split("camera-store\\")[-1].replace("\\", "/")
for ten in ("lightgcn", "cakg"):
    p = tim(f"ckpt_{ten}_s1_best.pt")
    sha = sha_tep(p)
    CKPT[ten] = torch.load(p, map_location=DEV, weights_only=False)
    cfg_ = json.loads(tim(f"ckpt_{ten}_s1_config.json").read_text())
    CKPT_BANG.append({"file": p.name, "byte": p.stat().st_size, "sha256": sha[:16] + "…",
                      "= sha ghi ở lần chấm test": sha == SHA_GHI[ten], "epoch tốt nhất": CKPT[ten]["epoch"],
                      "val NDCG@20": round(CKPT[ten]["val_ndcg@20"], 6), "thiết bị huấn luyện": cfg_["device"],
                      "thư mục lần chạy đầu (máy nhóm)": thu_muc(cfg_["argv"]),
                      "chạy tiếp (max_epoch_changes)": "; ".join(f"{c['from']}→{c['to']} epoch: {thu_muc(c['argv'])}"
                                                                 for c in cfg_.get("max_epoch_changes", []))})
    KIEM[f"checkpoint {p.name}: sha256 = lần chấm test"] = sha == SHA_GHI[ten]
    assert sha == SHA_GHI[ten]
cfg_lg = json.loads(tim("ckpt_lightgcn_s1_config.json").read_text())["cfg"]
cfg_ck = json.loads(tim("ckpt_cakg_s1_config.json").read_text())["cfg"]
lg = L05B.LightGCN(N_U, N_I, cfg_lg["dim"], cfg_lg["n_layers"], A_hat, cfg_lg["l2"]).to(DEV)
lg.load_state_dict(CKPT["lightgcn"]["model"]); lg.eval()
ck = CKT.build_cakg(cfg_ck, train, log=lambda *a: None)
ck.load_state_dict(CKPT["cakg"]["model"]); ck.eval()
print(pd.DataFrame(CKPT_BANG).to_string(index=False))
with torch.no_grad():
    E_cuoi = lan_truyen_lightgcn(A_hat, torch.cat([lg.user_emb.weight, lg.item_emb.weight]))
    eU_lg, eI_lg = lg.propagate()
    eUc, eIc = ck.behaviour()
print("Lan truyền viết trong ô trùng LightGCN.propagate của repo (tham số đã học):",
      torch.allclose(E_cuoi[:N_U], eU_lg, atol=1e-5) and torch.allclose(E_cuoi[N_U:], eI_lg, atol=1e-5))

# %%
def thong_ke(mo_hinh, ten, V):
    V = V.detach().float().cpu(); n = V.norm(dim=1)
    return {"mô hình": mo_hinh, "đại lượng": ten, "kích thước": f"{V.shape[0]:,} × {V.shape[1]}",
            "kiểu": str(V.dtype).replace("torch.", ""), "min": float(V.min()), "max": float(V.max()),
            "TB": float(V.mean()), "ĐLC": float(V.std()), "‖·‖ min": float(n.min()), "‖·‖ TB": float(n.mean()),
            "‖·‖ max": float(n.max())}

TK_VEC = [thong_ke("LightGCN đối chứng", "e_u", eU_lg), thong_ke("LightGCN đối chứng", "e_i", eI_lg),
          thong_ke("CaKG-Rec (kênh hành vi)", "e_u", eUc), thong_ke("CaKG-Rec (kênh hành vi)", "e_i", eIc)]
print("Vector hành vi đã học (phần tử: min, max, trung bình, độ lệch chuẩn; ‖·‖: chuẩn L2 của từng vector):")
print(pd.DataFrame(TK_VEC).to_string(index=False, float_format="%.4f"))
e_u = eU_lg[U409].double().cpu()
print(f"\nNgười 409, LightGCN đối chứng: ‖e_409‖ = {float(e_u.norm()):.4f}; e_409[:5] = {np.round(e_u[:5].numpy(), 4)}")
for ten, i in (("D3100 (train)", D3100), ("ống 13212", 13212), ("test", R_test[U409])):
    e_i = eI_lg[i].double().cpu()
    tich = [float(e_u[k] * e_i[k]) for k in range(e_u.numel())]
    print(f"  ŷ(409, {i}) [{ten}] = Σ_k e_409[k]·e_i[k] = ({e_u[0]:+.4f})({e_i[0]:+.4f}) + ({e_u[1]:+.4f})({e_i[1]:+.4f}) "
          f"+ … ({len(tich)} số hạng) = {sum(tich):+.4f} | máy: e_uᵀe_i = {float(eU_lg[U409] @ eI_lg[i]):+.4f} | "
          f"cos (tham khảo) = {float(F.cosine_similarity(e_u, e_i, dim=0)):+.4f}")
y409 = (eU_lg[U409] @ eI_lg.T).cpu()
print(f"  ŷ(409, i) trên cả {N_I:,} sản phẩm: min {float(y409.min()):+.3f}, max {float(y409.max()):+.3f}, "
      f"TB {float(y409.mean()):+.3f} -> điểm không có miền cố định, chỉ dùng để so thứ tự")
assert eU_lg.shape == (N_U, 64) and eI_lg.shape == (N_I, 64)
dau_ra("M5", f"Vector hành vi (đã học, LightGCN đối chứng): e_u {tuple(eU_lg.shape)}, e_i {tuple(eI_lg.shape)}, "
             f"{str(eU_lg.dtype).replace('torch.', '')} -> M7, M11; lưu trong Gói mô hình (embeddings.npz) ở E8",
       f"kênh hành vi của CaKG-Rec: e_u {tuple(eUc.shape)}, e_i {tuple(eIc.shape)} -> M7",
       file=[luu_mang("M5_vector_lightgcn.npz", e_u=eU_lg, e_i=eI_lg), luu_mang("M5_vector_cakg.npz", e_u=eUc, e_i=eIc)]
            + [xem_nhanh_vector(f"M5_xem_nhanh_{ten}_{dl}.csv", cot_, range(len(V)), V) for ten, dl, cot_, V in (
                ("lightgcn", "e_u", "uid", eU_lg), ("lightgcn", "e_i", "iid", eI_lg), ("cakg", "e_u", "uid", eUc),
                ("cakg", "e_i", "iid", eIc))])

# %% [markdown]
# ## M6. Kênh phần cứng – RGAT (chương 2, mục 2.4.2)
#
# | | |
# |---|---|
# | Đầu vào | H trong **Đồ thị tri thức** (M4): 1.822 đỉnh, 186.338 cạnh, 14 quan hệ; tập thân B_u của mỗi người lấy từ R_train (M1) |
# | Xử lý | 2 lớp RGAT (2.5, Thuật toán 2.2): với mỗi quan hệ r, g = W^(r)h; hệ số chú ý thô = LeakyReLU(w1ᵀg_v + w2ᵀg_w); softmax trong từng quan hệ; cộng tin mọi quan hệ và phần tự giữ W0·h; ReLU sau lớp 1. Vector người h_u = trung bình h_b của các thân người đó có trong train và có đỉnh trong H (2.6). Chọn chú ý theo loại cạnh vì quan hệ "lắp trực tiếp", "cần ngàm chuyển", "cùng ngàm" có vai trò khác nhau |
# | Đầu ra | **Vector phần cứng**: h (1.822 × 64, mọi đỉnh của H; gồm h_b của thân, h_l của ống), h_u (10.359 người có thân trong H × 64), float32; đưa cho M7, M8 (L_comp), M11. File lưu: `out/M6_vector_phan_cung.npz` (h, h_u, uid của từng hàng h_u, loại và tên từng đỉnh), hai bảng `out/M6_xem_nhanh_h.csv`, `out/M6_xem_nhanh_h_u.csv` (1.000 vector đầu); thống kê chung M5, M6: `out/M5_M7_thong_ke_vector.csv` |
# | Code | `ai/pipeline/rgat_layer.py`: `HwEncoder`; `ai/pipeline/cakg_model.py`: `user_body_matrix`, `CaKGRec.hardware`; `ai/pipeline/06_cakg_train.py`: `build_cakg`; một lớp RGAT viết lại trong ô để so |

# %%
R = len(H.rel_names)

def rgat_lop(h, ei, et, W, w1, w2, o):
    src, dst = ei[0], ei[1]
    G_ = torch.einsum("nf,rfo->rno", h, W)                           # g_v^(r) = W^(r) h_v, mọi đỉnh, mọi quan hệ
    a_tho = F.leaky_relu((G_ * w1[:, None]).sum(-1)[et, dst] + (G_ * w2[:, None]).sum(-1)[et, src], 0.2)
    nhom = dst * R + et                                              # softmax trong từng (đỉnh nhận, quan hệ)
    a_max = torch.full((h.size(0) * R,), -1e30, device=h.device).scatter_reduce(0, nhom, a_tho, "amax")
    ex = torch.exp(a_tho - a_max[nhom])
    alpha = ex / torch.zeros_like(a_max).index_add(0, nhom, ex)[nhom]
    out = torch.zeros(h.size(0), G_.size(-1), device=h.device).index_add(0, dst, alpha[:, None] * G_[et, src])
    return out + o, alpha                                            # Σ_r Σ_w α g_w + o

def rgat(enc, ei, et):
    h = enc.x
    for k, (conv, W0) in enumerate(zip(enc.convs, enc.roots)):
        out, alpha = rgat_lop(h, ei, et, conv.weight, conv.q, conv.k, conv.bias)
        h = out + W0(h)                                              # + phần tự giữ W0 h_v
        if k == 0:
            h = F.relu(h)                                            # act_1 = ReLU, act_2 = đồng nhất
    return h, alpha

with torch.no_grad():
    h_, alpha_ = rgat(ck.enc, ck.ei, ck.et)
    h_ref, _ = ck.enc(ck.ei, ck.et)
    _, hU_ref, _ = ck.hardware()
print("RGAT viết trong ô trùng HwEncoder của repo (tham số đã học):", torch.allclose(h_, h_ref, atol=1e-5),
      f"(lệch lớn nhất {float((h_ - h_ref).abs().max()):.2e})")
item_type = C.load_item_type()
B_uH = {u: sorted(i for i in its if item_type[i] == 0 and i in H.item_loc) for u, its in train.items()}
B_uH = {u: bs for u, bs in B_uH.items() if bs}
with torch.no_grad():
    hU = torch.stack([h_[[H.item_loc[b] for b in B_uH[u]]].mean(0) for u in sorted(B_uH)])    # (2.6)
print(f"Người có h_u: {len(B_uH):,} | h_u viết trong ô trùng repo: {torch.allclose(hU, hU_ref[sorted(B_uH)], atol=1e-5)}")

# %%
TK_VEC += [thong_ke("CaKG-Rec (kênh phần cứng)", "h (mọi đỉnh của H)", h_),
           thong_ke("CaKG-Rec (kênh phần cứng)", "h_b (537 thân)", h_[[H.item_loc[item_to_id[a]] for a in b_idx]]),
           thong_ke("CaKG-Rec (kênh phần cứng)", "h_u", hU)]
print("Vector phần cứng đã học:")
print(pd.DataFrame(TK_VEC[4:]).to_string(index=False, float_format="%.4f"))
h_d = h_[H.item_loc[D3100]].cpu()
print(f"\nNgười 409: B_u^H = {B_uH[U409]} (D3100) -> h_409 = h_D3100; h_409[:5] = {np.round(h_d[:5].numpy(), 4)}, "
      f"‖h_409‖ = {float(h_d.norm()):.4f}")
for l in [a["iid"] for a in L8 if a["iid"] in H.item_loc][:4]:
    h_l = h_[H.item_loc[l]].cpu()
    print(f"  ống {l} [{A_by_iid[l]['mount']}]: h_409ᵀh_l = {float(h_d @ h_l):+.4f}, "
          f"cos = {float(F.cosine_similarity(h_d, h_l, dim=0)):+.4f} | M(D3100, {l}) = {MUC[M[r409, l_idx[id_to_asin[l]]]]}")
pd.DataFrame(TK_VEC).to_csv(OUT / "M5_M7_thong_ke_vector.csv", index=False)
assert len(B_uH) == int(ck.has_hu.sum()) and B_uH[U409] == [D3100]
dau_ra("M6", f"Vector phần cứng (đã học): h {tuple(h_.shape)} (thân, ống, ngàm, khổ, mục đích), h_u {tuple(hU.shape)}, "
             f"{str(h_.dtype).replace('torch.', '')} -> M7, M8, M11",
       file=[luu_mang("M6_vector_phan_cung.npz", h=h_, h_u=hU, uid_h_u=sorted(B_uH), loai_dinh=LOAI_H, ten_dinh=TEN_H),
             xem_nhanh_vector("M6_xem_nhanh_h.csv", "loại:tên đỉnh", [f"{a}:{b}" for a, b in zip(LOAI_H, TEN_H)], h_),
             xem_nhanh_vector("M6_xem_nhanh_h_u.csv", "uid", sorted(B_uH), hU), "M5_M7_thong_ke_vector.csv"])

# %% [markdown]
# ## M7. Hợp nhất hai kênh (chương 2, mục 2.4.3)
#
# | | |
# |---|---|
# | Đầu vào | **Vector hành vi** (M5: e_u, e_i của CaKG-Rec) và **Vector phần cứng** (M6: h, h_u) |
# | Xử lý | Cổng chú ý (2.7): ω = w_aᵀ tanh(W_a x + o_a) cho mỗi kênh, β = softmax(ω_e, ω_h), tham số riêng phía người và phía sản phẩm. Điểm (2.8): nếu u có h_u **và** i là ống có đỉnh trong H thì ŷ = β_{u,e}β_{i,e}e_uᵀe_i + β_{u,h}β_{i,h}h_uᵀh_i; còn lại ŷ = e_uᵀe_i. Dùng cổng để mỗi người, mỗi sản phẩm tự quyết dựa bao nhiêu vào hành vi, bao nhiêu vào phần cứng |
# | Đầu ra | **Điểm dự đoán** ŷ_ui (số thực, không có miền cố định; tính khi chấm, không lưu ma trận đầy đủ 67.661 × 27.940); đưa cho M8, E1–E7. File lưu: `out/M7_diem_4_nguoi.csv`, điểm của 4 người mẫu với cả 27.940 sản phẩm; bốn người được chọn ở M9 nên file ghi ở ô cuối của M9 |
# | Code | `ai/pipeline/cakg_model.py`: `CaKGRec.make_scorer`, `CaKGRec.components`; cổng và điểm viết lại trong ô để so |

# %%
def trong_so_kenh(gop, e, h, co_h):
    """(2.7): β_e, β_h; phía thiếu h thì β = (1; 0)."""
    w_e = gop.q(torch.tanh(gop.W(e)))
    w_h = torch.where(co_h[:, None], gop.q(torch.tanh(gop.W(h))), torch.tensor(-float("inf"), device=e.device))
    return torch.softmax(torch.cat([w_e, w_h], 1), 1)

def diem_cakg(m, u, its, eU, eI, h, hU_all):
    """(2.8) cho người u và danh sách sản phẩm its."""
    its = torch.as_tensor(its, device=eU.device)
    bu = trong_so_kenh(m.fu, eU[[u]], hU_all[[u]], m.has_hu[[u]])[0]
    loc = m.item_loc[its].clamp(min=0)
    bi = trong_so_kenh(m.fi, eI[its], h[loc], m.has_hi[its])
    hanh_vi, phan_cung = eI[its] @ eU[u], h[loc] @ hU_all[u]
    cong_mo = m.has_hu[u] & m.gate_i[its]                       # cổng: u có h_u và i là ống có đỉnh trong H
    gop = bu[0] * bi[:, 0] * hanh_vi + bu[1] * bi[:, 1] * phan_cung
    return torch.where(cong_mo, gop, hanh_vi), bu, bi, cong_mo, hanh_vi, phan_cung

with torch.no_grad():
    comps = ck.components()
    _, hU_all, _ = ck.hardware()
    its = [D3100, R_val[U409], R_test[U409], 13212, 15485]
    s, bu, bi, cong, hv, pc = diem_cakg(ck, U409, its, eUc, eIc, h_, hU_all)
    s_ref = ck.make_scorer(comps, ck.hidx)(torch.tensor([U409], device=DEV))[0, its]
print("Điểm (2.8) viết trong ô trùng bộ chấm của repo (tham số đã học):", torch.allclose(s, s_ref, atol=1e-5))
print(f"Người 409: β_409 = (hành vi {float(bu[0]):.4f}; phần cứng {float(bu[1]):.4f})")
for k, i in enumerate(its):
    print(f"  iid {i:>5} {A_by_iid[i]['item_type']:<8} cổng {'mở ' if bool(cong[k]) else 'đóng'} | "
          f"β_i = ({float(bi[k, 0]):.4f}; {float(bi[k, 1]):.4f}) | ŷ = {float(s[k]):+.4f}")
k = its.index(13212)
print(f"Tính tay ŷ(409, 13212), cổng mở: {float(bu[0]):.4f}·{float(bi[k, 0]):.4f}·({float(hv[k]):+.4f}) + "
      f"{float(bu[1]):.4f}·{float(bi[k, 1]):.4f}·({float(pc[k]):+.4f}) = "
      f"{float(bu[0] * bi[k, 0] * hv[k] + bu[1] * bi[k, 1] * pc[k]):+.4f}")
assert s.shape == (len(its),)
dau_ra("M7", "Điểm dự đoán ŷ_ui: hàm make_scorer của CaKG-Rec trả ma trận điểm (lô người × 27.940 sản phẩm), "
             f"ví dụ ŷ(409, ·) ở trên -> M8, E1–E7", file=["M7_diem_4_nguoi.csv (ghi ở M9, sau khi chọn 4 người mẫu)"])

# %% [markdown]
# ## M8. Huấn luyện có ràng buộc (chương 2, mục 2.4.4)
#
# | | |
# |---|---|
# | Đầu vào | **Điểm dự đoán** (M7); bộ ba (u, món đã tương tác, món chưa) lấy từ R_train (M1); **Ma trận tương thích** (M3: J⁺ = {(b, l): M_bl ∈ 𝒬⁺} là cặp dương, J⁻(b) = {l: M_bl ∈ 𝒬⁻} là ống âm của L_comp; ô `unknown` không vào hai tập); R_val (M1, cho dừng sớm) |
# | Xử lý | L = L_BPR + λ1·L_comp + λ2·chuẩn hóa (2.9)–(2.11). L_BPR: với mỗi cặp (u, i) trong train lấy một sản phẩm âm j, phạt −ln σ(ŷ_ui − ŷ_uj). L_comp: với mỗi cặp (b, l) ∈ J⁺ (72.720 cặp) kéo h_b gần h_l, đẩy xa mọi ống l⁻ ∈ J⁻(b); ô `unknown` không bị đẩy. λ1 = 0,1, λ2 = 10⁻³, τ = 0,2, Adam lr 10⁻³, lô 2.048. Vòng lặp (Thuật toán 2.3): mỗi 10 epoch chấm NDCG@20 trên R_val, 5 lần liền không tăng thì dừng, giữ checkpoint tốt nhất. Ràng buộc đưa vào hàm mất mát (thay vì chỉ lọc sau) để vector thân nằm gần vector ống lắp được |
# | Đầu ra | Mô hình CaKG-Rec đã học `ckpt_cakg_s1_best.pt` (25,5 MB) và LightGCN đối chứng `ckpt_lightgcn_s1_best.pt` (24,5 MB), mỗi file là state_dict PyTorch + epoch + NDCG@20 val; đưa cho E1–E8. File lưu: `out/M8_ckpt_cakg_s1_best.pt`, `out/M8_ckpt_lightgcn_s1_best.pt`; loss 2 epoch chạy thật: `out/M8_loss_2_epoch.csv` |
# | Code | `ai/pipeline/train_05.py`: `run`, `NegSampler`; `ai/pipeline/cakg_model.py`: `CaKGRec.loss`, `l_comp`; hàm mất mát và vòng huấn luyện viết lại trong ô để so |
#
# **Trong notebook:** không huấn luyện lại đủ (mỗi mô hình dừng sớm sau 520–670 epoch, vài giờ trên GPU). Notebook
# huấn luyện thật **2 epoch** trên CPU từ đúng khởi tạo seed 1 (cùng thứ tự âm mẫu) và so loss với lần huấn luyện
# chính, rồi dùng checkpoint của lần huấn luyện chính (đã nạp ở M5, kiểm sha256).
#
# Ví dụ L_comp: thân D3100, một ống Nikon DX lắp được và một ống Canon EF không lắp được. Nếu cos(h_D3100, h_DX) = 0,5 và
# cos(h_D3100, h_EF) = 0,1 thì s = 2,5 và 0,5, phần phạt = −ln(e^2,5 / (e^2,5 + e^0,5)) = 0,127; nếu ống EF lại gần hơn
# (cos 0,6, s = 3) thì phạt tăng lên 0,974.

# %%
def l_comp_o(h, M_, U_, bl, ll, tau):
    """(2.10): s(b, l) = cos(h_b, h_l)/τ; mỗi cặp dương (b, l⁺): −ln e^{s(b,l⁺)} / (e^{s(b,l⁺)} + Σ_{l⁻} e^{s(b,l⁻)})."""
    s_ = F.normalize(h[bl], dim=1) @ F.normalize(h[ll], dim=1).T / tau      # 537 × 1033
    am = ~M_ & ~U_                                                       # J⁻(b): M_bl ∈ 𝒬⁻
    log_tong_am = torch.logsumexp(s_.masked_fill(~am, -float("inf")), dim=1)
    hang_, cot_ = M_.nonzero(as_tuple=True)
    s_duong = s_[hang_, cot_]
    return (torch.logaddexp(s_duong, log_tong_am[hang_]) - s_duong).mean()

def mat_mat_cakg(m, u, i, j):
    """(2.11): L = L_BPR (2.9) + λ1 L_comp + λ2 · ½(‖e_u⁰‖² + ‖e_i⁰‖² + ‖e_j⁰‖²)/|lô|."""
    eU, eI = m.behaviour(); h, hU_, _ = m.hardware()
    def diem(uu, ii):
        zu, _ = m.fu(eU[uu], hU_[uu], m.has_hu[uu]); zi, _ = m.fi(eI[ii], h[m.item_loc[ii].clamp(min=0)], m.has_hi[ii])
        return torch.where(m.has_hu[uu] & m.gate_i[ii], (zu * zi).sum(-1), (eU[uu] * eI[ii]).sum(-1))
    bpr = F.softplus(-(diem(u, i) - diem(u, j))).mean()                     # −ln σ(ŷ_ui − ŷ_uj)
    lc = l_comp_o(h, m.M, m.U, m.bl, m.ll, m.tau)
    reg = 0.5 * (m.user_emb(u).pow(2).sum() + m.item_emb(i).pow(2).sum() + m.item_emb(j).pow(2).sum()) / len(u)
    return bpr + m.lam1 * lc + m.l2 * reg, bpr, lc

torch.manual_seed(1)
lg0 = L05B.LightGCN(N_U, N_I, 64, 3, A_hat, 1e-3).to(DEV)          # khởi tạo seed 1, chưa học
torch.manual_seed(1)
ck0 = CKT.build_cakg(cfg_ck, train)                                 # khởi tạo seed 1, chưa học
M_t = torch.as_tensor(np.isin(M, [1, 2])); U_t = torch.as_tensor(M == 4)
assert torch.equal(ck0.M.cpu(), M_t) and torch.equal(ck0.U.cpu(), U_t)       # mô hình dùng đúng hai dạng suy ra từ M
uu = torch.as_tensor(pu[:2048], device=DEV); ii = torch.as_tensor(pi_[:2048], device=DEV)
jj = torch.as_tensor(T.NegSampler(pu, pi_, N_I).sample(pu[:2048], np.random.default_rng(0)), device=DEV)
with torch.no_grad():
    L_o, bpr_o, lc_o = mat_mat_cakg(ck0, uu, ii, jj)
    L_ref = ck0.loss(uu, ii, jj); ck0.epoch_stats()
    lc_ref = CK.l_comp(ck0.hardware()[0], ck0.M, ck0.U, ck0.bl, ck0.ll, ck0.tau)
print(f"Lúc khởi tạo, chưa học, một lô 2.048 cặp: L_BPR = {float(bpr_o):.5f}, L_comp = {float(lc_o):.5f}, "
      f"L = {float(L_o):.5f}")
print("Hàm mất mát viết trong ô trùng CaKGRec.loss của repo:", torch.allclose(L_o, L_ref, atol=1e-6),
      "| L_comp trùng cakg_model.l_comp:", torch.allclose(lc_o, lc_ref, atol=1e-6))

# %%
def huan_luyen_vai_epoch(m, cfg, n_epoch, lich_su_dot_chinh):
    """Vòng huấn luyện như train_05.run (seed 1): mỗi epoch rút âm mẫu đều, xáo cặp, đi qua từng lô 2.048 cặp."""
    rng = np.random.default_rng(cfg["seed"])
    lay_am = T.NegSampler(pu, pi_, N_I)
    opt = torch.optim.Adam(m.parameters(), lr=cfg["lr"])
    pu_t, pi_t = torch.as_tensor(pu, device=DEV), torch.as_tensor(pi_, device=DEV)
    m.train(); bang = []
    for ep in range(1, n_epoch + 1):
        t = time.time()
        neg = torch.as_tensor(lay_am.sample(pu, rng), device=DEV)
        perm = torch.as_tensor(rng.permutation(len(pu)), device=DEV)
        tong_, nb = 0.0, 0
        for s0 in range(0, len(pu), cfg["batch"]):
            idx = perm[s0:s0 + cfg["batch"]]
            opt.zero_grad(set_to_none=True)
            loss = m.loss(pu_t[idx], pi_t[idx], neg[idx])
            loss.backward(); opt.step()
            tong_ += float(loss.detach()); nb += 1
        dong_ = {"epoch": ep, "loss (notebook)": tong_ / nb, "loss (huấn luyện chính)": lich_su_dot_chinh[ep - 1]["loss"]}
        if hasattr(m, "epoch_stats"):
            dong_ |= {f"{k} (notebook)": v for k, v in m.epoch_stats().items()}
            dong_ |= {f"{k} (huấn luyện chính)": lich_su_dot_chinh[ep - 1][k] for k in ("bpr", "l_comp")}
        bang.append(dong_ | {"giây": round(time.time() - t, 1)})
    m.eval()
    return pd.DataFrame(bang)

ls_lg = json.loads(tim("ckpt_lightgcn_s1_result.json").read_text())["history"]
ls_ck = json.loads(tim("ckpt_cakg_s1_result.json").read_text())["history"]
N_EPOCH = 5 if DEV.type == "cuda" else 2                # CPU: 2 epoch, đủ thấy loss giảm và so với lần chính
bang_lg = huan_luyen_vai_epoch(lg0, cfg_lg, N_EPOCH, ls_lg)
print(f"LightGCN đối chứng, seed 1, {N_EPOCH} epoch đầu:\n" + bang_lg.to_string(index=False, float_format="%.5f"))
bang_ck = huan_luyen_vai_epoch(ck0, cfg_ck, N_EPOCH, ls_ck)
print(f"\nCaKG-Rec, seed 1, {N_EPOCH} epoch đầu:\n" + bang_ck.to_string(index=False, float_format="%.5f"))
pd.concat([bang_lg.assign(mo_hinh="LightGCN"), bang_ck.assign(mo_hinh="CaKG-Rec")]).to_csv(OUT / f"M8_loss_{N_EPOCH}_epoch.csv", index=False)
LECH_LOSS = {}
for ten, b in (("LightGCN", bang_lg), ("CaKG-Rec", bang_ck)):
    assert b["loss (notebook)"].iloc[-1] < b["loss (notebook)"].iloc[0], "loss không giảm"
    LECH_LOSS[ten] = float((b["loss (notebook)"] - b["loss (huấn luyện chính)"]).abs().max())
    print(f"{ten}: lệch lớn nhất so với lần huấn luyện chính {LECH_LOSS[ten]:.2e}")
del lg0, ck0
gc.collect()

# %%
print("Checkpoint của lần huấn luyện chính (nạp ở M5):")
print(pd.DataFrame(CKPT_BANG).to_string(index=False))
for ten, f_ in (("LightGCN đối chứng", "ckpt_lightgcn_s1_result.json"), ("CaKG-Rec", "ckpt_cakg_s1_result.json")):
    r_ = json.loads(tim(f_).read_text())
    print(f"  {ten}: dừng sớm sau {r_['epochs_run']} epoch, chọn epoch {r_['best_epoch']} (NDCG@20 val "
          f"{r_['best_val_ndcg@20_during_training']:.6f})")
bu = comps["betaU"][U409]
print(f"\nNgười 409 sau khi nạp mô hình đã học: β_409 = (hành vi {float(bu[0]):.4f}; phần cứng {float(bu[1]):.4f})")
mon = {"D3100 (train)": D3100, "val": R_val[U409], "test": R_test[U409]}
for k_, i in mon.items():
    print(f"  {k_:<13} iid {i:>5}: ŷ_LightGCN = {float(eU_lg[U409] @ eI_lg[i]):+.4f} | "
          f"ŷ_CaKG = {float(ck.make_scorer(comps, ck.hidx)(torch.tensor([U409], device=DEV))[0, i]):+.4f}")
assert ck.has_hu[U409] and not lg.training and not ck.training
dau_ra("M8", *[f"{c['file']}: {c['byte']:,} B, epoch {c['epoch tốt nhất']}, NDCG@20 val {c['val NDCG@20']}, sha256 "
               f"{'trùng' if c['= sha ghi ở lần chấm test'] else 'KHÁC'} lần chấm test -> E1–E8" for c in CKPT_BANG],
       file=[luu_ban(tim(c["file"]), "M8_" + c["file"]) for c in CKPT_BANG] + [f"M8_loss_{N_EPOCH}_epoch.csv"])

# %% [markdown]
# ---
# # KHỐI THỰC NGHIỆM VÀ CHỌN MÔ HÌNH (cuối giai đoạn 1)
#
# "LightGCN" trong các bảng dưới là **LightGCN đối chứng** (trong các file kết quả gốc mang tên "LightGCN v3").
# Nhánh "mat_na_qd49" / "mặt nạ QĐ 4-9" là **có mặt nạ cứng** của M10 (2.12), (2.13); "truoc_mat_na" là trước mặt nạ;
# "mặt nạ ∃b" là biến thể mặt nạ chỉ cần một thân không lắp được (không dùng trong hệ thống).
#
# ## E1–E2. Độ chính xác và ràng buộc (chương 2, mục 2.6.2, 2.7.1)
#
# | | |
# |---|---|
# | Đầu vào | Hai mô hình đã học từ M8; R_test (M1, 67.661 cặp); **Ma trận tương thích** (M3) cho mặt nạ và CVR |
# | Xử lý | E1: Recall@K, NDCG@K (2.15) trên R_test, xếp hạng toàn bộ 27.940 sản phẩm cho 67.661 người, bỏ món đã có ở train và val, hòa điểm xếp theo hoán vị cố định π. E2: CVR@10 trước mặt nạ (2.16) trên 10.406 người có thân; Recall@10 khi xếp chỉ trong ống, kịch bản "lắp được" (762 người) và "không lắp được" (282 người). Chấm theo lô 1.024 người, không dựng ma trận điểm của cả tập, nên chạy được trên CPU |
# | Đầu ra | `out/E1_E2_so_chuong_2.csv`: 2 mô hình × 2 nhánh × 7 chỉ số = 28 số, so với `result.json` seed 1 của lần chấm test và Bảng 2.12, 2.13 chương 2 (trung bình 5 seed); hạng từng người lưu lại cho E7: `out/E1_hang_tung_nguoi.npz` (56 mảng: hạng món test, top-20, số ống chấm được và số vi phạm của từng người, theo mô hình và nhánh), `out/E1_hang_tung_nguoi.csv` (67.661 dòng: uid, món test, hạng món test ở 2 mô hình × 2 nhánh) |
# | Code | `ai/pipeline/eval_05.py`: `EvalContext`, `evaluate`, `full_rank`; `ai/pipeline/eval_cakg.py`: `masks_on_device`, `mask_scorer` |

# %%
ev = E.EvalContext("test", train)
sp, ctx, than_cua = ev.split, ev.ctx, ev.bodies          # than_cua = B_u: mọi thân trong train của u
masks = EC.masks_on_device(ev)
KQ = {}
DIR_E1 = TMP / "e1_tung_nguoi"; DIR_E1.mkdir(exist_ok=True)       # hạng từng người, dùng lại ở E7
t = time.time()
for ten, sf in (("LightGCN", lg.score_fn()), ("CaKG-Rec", ck.score_fn())):
    for nhanh, f in (("truoc_mat_na", sf), ("mat_na_qd49", EC.mask_scorer(sf, *masks["qd49"]))):
        KQ[(ten, nhanh)] = E.evaluate(f, ev, log=lambda *a: None, save_dir=DIR_E1, prefix=f"{ten}_{nhanh}_")
print(f"Chấm 2 mô hình × 2 nhánh trên tập kiểm tra: {time.time() - t:.0f}s")
REF_S1 = {"LightGCN": json.loads(tim("v3_b1_test_lightgcn_s1_result.json").read_text()),
          "CaKG-Rec": json.loads(tim("v3_b6_test_cakg_s1_result.json").read_text())}
CHI_SO = ["R@10", "N@10", "R@20", "N@20", "CVR@10", "R@10 chỉ ống, lắp được", "R@10 chỉ ống, không lắp được"]
CH2 = {  # Bảng 2.12, 2.13 chương 2 (trung bình 5 seed, làm tròn 4 chữ số)
    ("LightGCN", "truoc_mat_na"): [0.0449, 0.0249, 0.0656, 0.0301, 0.1314, 0.3144, 0.0454],
    ("LightGCN", "mat_na_qd49"): [0.0449, 0.0249, 0.0656, 0.0301, 0.0, 0.3312, 0.0],
    ("CaKG-Rec", "truoc_mat_na"): [0.0449, 0.0248, 0.0657, 0.0300, 0.1167, 0.3215, 0.0397],
    ("CaKG-Rec", "mat_na_qd49"): [0.0449, 0.0248, 0.0657, 0.0301, 0.0, 0.3360, 0.0]}

def lay(r_):
    f_, sc = r_["full"], r_["scenario"]
    return [f_["recall@10"], f_["ndcg@10"], f_["recall@20"], f_["ndcg@20"], r_["cvr"]["cvr@10"],
            sc["lap_duoc"]["lens_only"]["recall@10"], sc["khong_lap_duoc"]["lens_only"]["recall@10"]]

dong = []
for (ten, nhanh), r_ in KQ.items():
    for cs, nb, s1, c2 in zip(CHI_SO, lay(r_), lay(REF_S1[ten][nhanh]), CH2[(ten, nhanh)]):
        dong.append({"mô hình": ten, "nhánh": nhanh, "chỉ số": cs, "notebook": round(nb, 6), "v3 seed 1": round(s1, 6),
                     "so seed 1": "KHỚP" if abs(nb - s1) < 1e-6 else f"LỆCH {nb - s1:+.6f}", "chương 2 (TB 5 seed)": c2,
                     "so chương 2": "KHỚP (làm tròn 4 số)" if round(nb, 4) == c2 else f"lệch {nb - c2:+.4f}"})
E12 = pd.DataFrame(dong)
E12.to_csv(OUT / "E1_E2_so_chuong_2.csv", index=False)
print(E12.to_string(index=False))

# %%
print("Số người dùng chấm:", KQ[("LightGCN", "truoc_mat_na")]["n_users"],
      "| người có thân (mẫu số CVR):", KQ[("LightGCN", "truoc_mat_na")]["cvr"]["cvr_n_users_with_body"])
for ten in ("LightGCN", "CaKG-Rec"):
    c = KQ[(ten, "truoc_mat_na")]["cvr"]
    print(f"{ten}: trước mặt nạ, top-10 có {c['cvr_n_violations@10']:,} ống vi phạm / {c['cvr_n_lenses@10']:,} ống phán "
          f"được -> CVR@10 = {c['cvr@10']:.4f}; sau mặt nạ: {KQ[(ten, 'mat_na_qd49')]['cvr']['cvr_n_violations@10']} vi phạm")
n_khop = int((E12["so seed 1"] == "KHỚP").sum())
print(f"\nTóm tắt: {n_khop}/{len(E12)} số trùng result.json seed 1 của lần chấm test; "
      f"{(E12['so chương 2'].str.startswith('KHỚP')).sum()}/{len(E12)} số trùng chương 2 khi làm tròn 4 chữ số "
      "(chương 2 là trung bình 5 seed, notebook chỉ seed 1)")
dau_ra("E1–E2", f"out/E1_E2_so_chuong_2.csv: {len(E12)} số, {n_khop}/{len(E12)} trùng seed 1 lần chấm test",
       f"hạng từng người: {len(list(DIR_E1.glob('*.npy')))} file .npy ở {DIR_E1} -> E7",
       file=["E1_E2_so_chuong_2.csv",
             luu_mang("E1_hang_tung_nguoi.npz", nen=True, **{p.stem: np.load(p) for p in sorted(DIR_E1.glob("*.npy"))}),
             luu_bang("E1_hang_tung_nguoi.csv", pd.DataFrame({"uid": sp.users, "iid món test": sp.pos, **{
                 f"hạng {ten} {nhanh}": np.load(DIR_E1 / f"{ten}_{nhanh}_rank_full.npy") for ten, nhanh in KQ}}))])

# %% [markdown]
# ## E3. Mô hình đối chứng (chương 2, mục 2.6.3, 2.7.1) — đọc kết quả 5 seed đã chạy
#
# | | |
# |---|---|
# | Đầu vào | Kết quả 5 seed đã chạy của 9 mô hình đối chứng và CaKG-Rec, đọc từ hai file trong dataset (bảng nguồn ở ô dưới) |
# | Xử lý | Mỗi mô hình đối chứng huấn luyện độc lập trên cùng Tập tương tác, chọn cấu hình trên val, rồi chấm một lần trên tập kiểm tra, 5 seed. **Không chạy lại** trong notebook (mỗi mô hình vài giờ); notebook kiểm sha256 của file nguồn và lập bảng |
# | Đầu ra | `out/E3_bang_so_sanh.csv`: 19 dòng, trung bình ± độ lệch chuẩn qua 5 seed (Bảng 2.12 chương 2); `out/E3_E5_nguon.csv`: bảng nguồn (Bảng A.16 chương 2) |
# | Code | Huấn luyện: `ai/pipeline/05a`–`05e`, `07_kgat_train.py`, `ai/recbole/`; tổng hợp: `ai/survey/v3/bang_hinh_v3.py`, `ai/survey/v3/tong_hop_baseline_v3.py` |

# %%
NGUON_DS = json.loads(tim("NGUON.json").read_text(encoding="utf-8"))["files"]
NGUON_E35 = [  # file trong dataset, nội dung, script sinh, ngày, máy tổng hợp, máy huấn luyện
    ("v3_c_val_test_5seed.csv", "val + test 5 seed: LightGCN đối chứng, CaKG-Rec, KGAT, R-GCN, 2 ablation, ItemKNN, Popularity",
     "ai/survey/v3/bang_hinh_v3.py", "12/11/2026 03:55", "máy nhóm",
     "máy nhóm (GPU GTX 1660 Ti); ItemKNN, Popularity tất định, 1 lần"),
    ("v3_tb_tong_hop_baseline.json", "test 5 seed: BPR (RecBole), BPR-MF, UltraGCN, SimGCL, KGIN; val chấm lại từ checkpoint",
     "ai/survey/v3/tong_hop_baseline_v3.py", "12/11/2026 22:12", "máy nhóm (CPU)", "Kaggle (GPU)"),
    ("v3_tt_tong_hop_mohinh.json", "so sánh đăng ký trước C4, C5, C7, C8, S1, S2, S4, BK; bootstrap 2.000 lần",
     "ai/survey/v3/tong_hop_test_mohinh_v3.py", "12/11/2026 03:54", "máy nhóm (CPU)", "máy nhóm (GPU GTX 1660 Ti)"),
    ("v3_b6_test_cakg_summary.json", "chấm test 5 seed CaKG-Rec; so sánh đăng ký trước C1, C2, C3, C6",
     "ai/survey/v3/cham_test_cakg_v3.py", "08/11/2026 04:03", "máy nhóm (GPU GTX 1660 Ti)", "máy nhóm (GPU GTX 1660 Ti)")]
BANG_NGUON = pd.DataFrame([{"file trong dataset": f, "nội dung": nd, "file gốc": NGUON_DS[f]["from"].replace("\\", "/").split("/")[-1],
                            "sha256": sha_tep(tim(f))[:16] + "…", "sha256 = lúc đóng gói": sha_tep(tim(f)) == NGUON_DS[f]["sha256"],
                            "script": sc, "ngày": ng, "máy tổng hợp": mt, "máy huấn luyện": mh}
                           for f, nd, sc, ng, mt, mh in NGUON_E35])
BANG_NGUON.to_csv(OUT / "E3_E5_nguon.csv", index=False)
print("Nguồn của E3, E4, E5 (đọc kết quả 5 seed đã chạy):")
print(BANG_NGUON.drop(columns="nội dung").to_string(index=False))
for f, nd, *_ in NGUON_E35:
    print(f"  {f}: {nd}")
    KIEM[f"kết quả 5 seed {f}: sha256 = lúc đóng gói"] = sha_tep(tim(f)) == NGUON_DS[f]["sha256"]
assert BANG_NGUON["sha256 = lúc đóng gói"].all()

# %%
bang_c = pd.read_csv(tim("v3_c_val_test_5seed.csv"), encoding="utf-8-sig")
tb = json.loads(tim("v3_tb_tong_hop_baseline.json").read_text())
TEN_TB = {"recbole_bpr": "BPR (RecBole)", "bprmf": "BPR-MF", "ultragcn": "UltraGCN", "simgcl": "SimGCL", "kgin": "KGIN"}
dong = []
for _, r_ in bang_c.iterrows():
    dong.append({"mô hình": r_.mo_hinh, "seed": r_.so_seed_test, "nguồn": "v3_c_val_test_5seed.csv",
                 **{k: f"{r_[f'test_{m}_mean']:.4f} ± {r_[f'test_{m}_sd']:.4f}" if r_.so_seed_test > 1 else
                    f"{r_[f'test_{m}_mean']:.4f}" for k, m in (("R@10", "recall@10"), ("N@10", "ndcg@10"),
                                                              ("R@20", "recall@20"), ("N@20", "ndcg@20"), ("CVR@10", "cvr@10"))}})
for k, ten in TEN_TB.items():
    t_ = tb["tables"][f"{k}|truoc_mat_na"]
    g = lambda nhom, m: f"{t_[nhom][m]['mean']:.4f} ± {t_[nhom][m]['sd']:.4f}"
    dong.append({"mô hình": ten, "seed": t_["n_seeds"], "nguồn": "v3_tb_tong_hop_baseline.json",
                 "R@10": g("full", "recall@10"), "N@10": g("full", "ndcg@10"), "R@20": g("full", "recall@20"),
                 "N@20": g("full", "ndcg@20"), "CVR@10": g("cvr", "cvr@10")})
E3 = pd.DataFrame(dong)
E3.to_csv(OUT / "E3_bang_so_sanh.csv", index=False)
print("Tập kiểm tra, xếp hạng toàn bộ, 67.661 người dùng (Bảng 2.12 chương 2), đọc kết quả 5 seed đã chạy:")
print(E3.to_string(index=False))
dau_ra("E3", f"out/E3_bang_so_sanh.csv: {len(E3)} dòng; out/E3_E5_nguon.csv: {len(BANG_NGUON)} file nguồn",
       file=["E3_bang_so_sanh.csv", "E3_E5_nguon.csv"])

# %% [markdown]
# ## E4–E5. Ablation và kiểm định (chương 2, mục 2.7.2, 2.6.4) — đọc kết quả 5 seed đã chạy
#
# | | |
# |---|---|
# | Đầu vào | Kết quả 5 seed đã chạy: `v3_c_val_test_5seed.csv` (số chính của hai biến thể), `v3_tt_tong_hop_mohinh.json` và `v3_b6_test_cakg_summary.json` (so sánh đăng ký trước); nguồn ở bảng của E3 |
# | Xử lý | E4: hai biến thể bỏ thành phần của CaKG-Rec, huấn luyện 5 seed như mô hình chính: λ1 = 0 (bỏ L_comp) và bỏ cạnh `suitable_for` khỏi H. E5: bootstrap ghép cặp theo người dùng 2.000 lần (seed 20261009) trên hạng của 5 seed gộp, báo hiệu và khoảng tin cậy 95%. **Không chạy lại** trong notebook |
# | Đầu ra | `out/E4_E5_so_sanh_dang_ky.csv`: các so sánh đăng ký trước (Bảng 2.14, 2.15, A.3 chương 2) |
# | Code | Huấn luyện biến thể: `ai/pipeline/06_cakg_train.py` (qua `ai/survey/v3/v3_sweep.py`); kiểm định: `ai/survey/v3/cham_test_cakg_v3.py`, `ai/survey/v3/tong_hop_test_mohinh_v3.py` |

# %%
print("E4 — ablation (5 seed, trung bình ± độ lệch chuẩn), nguồn v3_c_val_test_5seed.csv:")
print(E3[E3["mô hình"].str.contains("CaKG|Ablation")].drop(columns="nguồn").to_string(index=False))
tt = json.loads(tim("v3_tt_tong_hop_mohinh.json").read_text())
b6 = json.loads(tim("v3_b6_test_cakg_summary.json").read_text())

def bang_ss(ds, nguon):
    return pd.DataFrame([{"mã": c["id"], "so sánh": c["name"], "chỉ số": c["metric"], "tập": c["set"],
                          "hiệu": f"{c['diff']:+.4f}", "KTC 95%": f"[{c['ci'][0]:+.4f}; {c['ci'][1]:+.4f}]",
                          "khác 0": "có" if c["khac_0"] else "không", "nguồn": nguon} for c in ds])
E5 = pd.concat([bang_ss(b6["comparisons"], "v3_b6_test_cakg_summary.json"),
                bang_ss(tt["comparisons"], "v3_tt_tong_hop_mohinh.json")], ignore_index=True)
E5.to_csv(OUT / "E4_E5_so_sanh_dang_ky.csv", index=False)
print("\nE4 — so sánh C4 (bỏ L_comp), C8 (bỏ suitable_for):")
print(E5[E5["mã"].isin(["C4", "C8"])].drop(columns="nguồn").to_string(index=False))
print("\nE5 — các so sánh đăng ký trước, bootstrap ghép cặp (seed 1–5 gộp):")
print(E5[~E5["mã"].isin(["C4", "C8"])].drop(columns="nguồn").to_string(index=False))
dau_ra("E4–E5", f"out/E4_E5_so_sanh_dang_ky.csv: {len(E5)} dòng so sánh", file=["E4_E5_so_sanh_dang_ky.csv"])

# %% [markdown]
# ## E6. Giải thích (chương 2, mục 2.7.4)
#
# | | |
# |---|---|
# | Đầu vào | Top-10 sau mặt nạ của 10.406 người có thân (hai mô hình đã học, mặt nạ từ **Ma trận tương thích**); **Đồ thị tri thức** (G, H); **Bảng thuộc tính** |
# | Xử lý | Dựng câu giải thích cho mọi ống trong top-10 như M11, kiểm mọi sự kiện trong câu có trong đồ thị (lỗi sự kiện). PC@10: tỉ lệ ống có đường đủ u → b → l → c. Độ trung thực: bỏ cạnh u–b* rồi lan truyền lại mô hình, xem ống có rơi khỏi top-10 không (FS_PN@10), so với bỏ một thân đối chứng (C9-LG, C9). Trên CPU phép đo độ trung thực chỉ chạy 300 cặp (2.000 cặp nếu có GPU), rút bằng cùng hàm, cùng seed 20261014: số trên tập con này chỉ minh họa cách đo, **không so** với số đầy đủ |
# | Đầu ra | `out/E6_giai_thich.csv`: số câu, lỗi sự kiện, PC@10 (chạy thật trên toàn tập), FS_PN@10, C9 (rút gọn), cạnh số seed 1 đầy đủ của lần chấm test và Bảng 2.17 chương 2 |
# | Code | `ai/pipeline/09_explain_lightgcn.py`: `LGExplainer`, `faithfulness_lg`; `ai/pipeline/08_explain.py`: `explain_all`; `ai/pipeline/eval_cakg.py`: `PathContext`, `sentence`, `verify_explanation`, `pc_from_top`, `sample_faith_pairs`, `faithfulness` |

# %%
cot_ong, MASK = E.certain_violation_mask(ev.bodies, ctx)             # ống bị chặn của mọi người (hàm của repo)
lens_t, cmask_t = (torch.as_tensor(x, device=DEV) for x in (cot_ong, MASK))
f_cuoi = EC.mask_scorer(lg.score_fn(), lens_t, cmask_t)              # LightGCN đối chứng + mặt nạ
pctx = EC.PathContext(train, ev.item_type)
co_canh = EC.h_edge_checker(H)
THU_TU_MD = list(H.node_names["usecase"])
X9 = importlib.import_module("09_explain_lightgcn")
eI_cpu = eI_lg.cpu()
xp_lg = X9.LGExplainer(eI_cpu, than_cua, pctx, THU_TU_MD)
t = time.time()
top_lg = E.full_rank(f_cuoi, sp, ev.pi)["top"]
pc_lg, _ = EC.pc_from_top(sp.users, top_lg, ev.bodies, ev.item_type, ctx, pctx)
cau_lg, n_loi, n_ong = [], 0, 0
for r_, u in enumerate(sp.users.tolist()):
    if u not in than_cua:
        continue
    for l in top_lg[r_, :10].tolist():
        if ev.item_type[l] != 1:
            continue
        n_ong += 1
        ex = xp_lg.explain(u, l)
        if ex is None:
            continue
        loi = EC.verify_explanation(ex, EC.sentence(ex, pctx), pctx, co_canh)
        n_loi += len(loi)
        cau_lg.append(ex)
print(f"LightGCN + mặt nạ: {n_ong:,} ống trong top-10 của người có thân; {len(cau_lg):,} câu; đủ 3 bước "
      f"{sum(e['c_star'] is not None for e in cau_lg):,}; lỗi sự kiện {n_loi}; PC@10 = {pc_lg['pc@10']:.5f}, "
      f"PC_ngắn@10 = {pc_lg['pc_ngan@10']:.5f} ({time.time() - t:.0f}s)")

# %%
t = time.time()
N_CAP = 2000 if DEV.type == "cuda" else 300                    # CPU: rút gọn (xem ô chữ)
print(f"Đo độ trung thực trên {N_CAP} cặp ({'đầy đủ' if N_CAP == 2000 else 'rút gọn trên CPU'})")
cap = EC.sample_faith_pairs(cau_lg, N_CAP)
fs_lg = X9.faithfulness_lg(lg, X9.AdjBuilder(train), ev, cap, lens_t, cmask_t, eU_lg, eI_lg,
                           np.random.default_rng(EC.FAITH_SEED))
sm_lg = X9.summarize(fs_lg)
print(f"C9-LG ({time.time() - t:.0f}s): {sm_lg['n_pairs']:,} cặp, FS_PN@10 = {sm_lg['fs_pn']:.4f}, "
      f"ΔS = {sm_lg['dS_mean']:.5f}; có thân đối chứng {sm_lg['n_pairs_with_ctrl_body']:,} cặp")
for k_, v in sm_lg.get("c9_lg", {}).items():
    print(f"  {k_}: {v[0]:+.4f} [{v[1]:+.4f}; {v[2]:+.4f}]")

# %%
t = time.time()
X08 = importlib.import_module("08_explain")
top_ck = E.full_rank(EC.mask_scorer(ck.score_fn(), *masks["qd49"]), sp, ev.pi)["top"]
cau_ck, n_loi_ck, _, H_, B_uH_, pctx_ = X08.explain_all(ck, cfg_ck, ev, train, top_ck, log=print)
pc_ck, _ = EC.pc_from_top(sp.users, top_ck, ev.bodies, ev.item_type, ctx, pctx_)
Hd = CK.HwGraph(H_.ei.to(DEV), H_.et.to(DEV), H_.rel_names, H_.item_loc, H_.n_nodes, H_.off, H_.node_names, H_.counts)
fs_ck = EC.faithfulness(ck, Hd, B_uH_, ev, sp, masks["qd49"], pctx_, EC.sample_faith_pairs(cau_ck, N_CAP), K=10)
sm_ck = EC.faithfulness_summary(fs_ck)
print(f"CaKG-Rec + mặt nạ ({time.time() - t:.0f}s): PC@10 = {pc_ck['pc@10']:.5f}; FS_PN@10 = {sm_ck['fs_pn']:.4f} trên "
      f"{sm_ck['n_pairs']:,} cặp; có thân đối chứng {sm_ck['n_pairs_with_ctrl_body']:,} cặp")
for k_, v in sm_ck.get("bootstrap_ctrl_body", {}).items():
    print(f"  {k_}: {v[0]:+.4f} [{v[1]:+.4f}; {v[2]:+.4f}]")

# %%
r_lg = json.loads(tim("v3_c9lg_s1_summary.json").read_text())
r_ck = json.loads(tim("v3_c9_cakg_s1_summary.json").read_text())
f_lg, f_ck = r_lg["faithfulness"], r_ck["faithfulness"]
DO_TRUNG_THUC = {"FS_PN@10", "cặp có thân đối chứng", "C9-LG (expl − ctrl)", "C9 (expl − ctrl)"}
dong = [("LightGCN", "số câu", len(cau_lg), r_lg["n_explanations"], "—"),
        ("LightGCN", "lỗi sự kiện", n_loi, r_lg["n_fact_errors"], "0 ở cả 5 seed"),
        ("LightGCN", "PC@10", pc_lg["pc@10"], r_lg["path_coverage_recomputed"]["pc@10"], "—"),
        ("LightGCN", "FS_PN@10", sm_lg["fs_pn"], f_lg["fs_pn"], "—"),
        ("LightGCN", "cặp có thân đối chứng", sm_lg["n_pairs_with_ctrl_body"], f_lg["n_pairs_with_ctrl_body"], "355–394 / seed"),
        ("LightGCN", "C9-LG (expl − ctrl)", sm_lg.get("c9_lg", {}).get("expl - ctrl", [np.nan])[0], f_lg["c9_lg"]["expl - ctrl"][0], "−0,0085…+0,0156, KTC chứa 0"),
        ("CaKG-Rec", "số câu", len(cau_ck), r_ck["n_explanations"], "20.710–24.116 / seed"),
        ("CaKG-Rec", "lỗi sự kiện", n_loi_ck, r_ck["n_fact_errors"], "0 ở cả 5 seed"),
        ("CaKG-Rec", "PC@10", pc_ck["pc@10"], r_ck["path_coverage_after_mask_qd49"]["pc@10"], "0,4062–0,4394"),
        ("CaKG-Rec", "FS_PN@10", sm_ck["fs_pn"], f_ck["fs_pn"], "—"),
        ("CaKG-Rec", "cặp có thân đối chứng", sm_ck["n_pairs_with_ctrl_body"], f_ck["n_pairs_with_ctrl_body"], "335 (Bảng A.3)"),
        ("CaKG-Rec", "C9 (expl − ctrl)", sm_ck.get("bootstrap_ctrl_body", {}).get("expl - ctrl", [np.nan])[0],
         f_ck["bootstrap_ctrl_body"]["expl - ctrl"][0], "+0,0030 [−0,0060; +0,0120] (Bảng A.3)")]
E6 = pd.DataFrame([{"mô hình": a, "chỉ số": b, "notebook": round(float(c), 6), "v3 seed 1": round(float(d), 6),
                    "so seed 1": (f"rút gọn {N_CAP} cặp, không so" if N_CAP < 2000 and b in DO_TRUNG_THUC else
                                  "KHỚP" if abs(float(c) - float(d)) < 1e-6 else f"LỆCH {float(c) - float(d):+.6f}"),
                    "chương 2": e} for a, b, c, d, e in dong])
E6.to_csv(OUT / "E6_giai_thich.csv", index=False)
print(E6.to_string(index=False))
dau_ra("E6", f"out/E6_giai_thich.csv: {len(E6)} dòng; số không rút gọn trùng seed 1: "
             f"{int((E6['so seed 1'] == 'KHỚP').sum())}/{int((~E6['chỉ số'].isin(DO_TRUNG_THUC)).sum())}",
       file=["E6_giai_thich.csv"])

# %% [markdown]
# ## E7. Nhóm người dùng thưa (chương 2, mục 2.7.3)
#
# | | |
# |---|---|
# | Đầu vào | Hạng sản phẩm test của 67.661 người × 2 mô hình × 2 nhánh, lưu ở E1 (`.npy`, bản nén `out/E1_hang_tung_nguoi.npz`); số sản phẩm của mỗi người trong R_train (M1) |
# | Xử lý | Chia người dùng theo \|R_train(u)\|: 3 (ít nhất có thể: 5-core giữ ≥ 5 tương tác, trừ 1 val, 1 test), 4–5, 6–10, ≥ 11; tính Recall@K, NDCG@K từng người rồi lấy trung bình trong nhóm; hàng "tất cả" phải trùng E1. Một seed, chưa có khoảng tin cậy, nên chỉ mô tả |
# | Đầu ra | `out/E7_nhom_nguoi_dung_thua.csv`: 2 mô hình × 2 nhánh × 5 nhóm × 4 chỉ số (Bảng 2.16 chương 2) |
# | Code | `ai/pipeline/eval_05.py`: `evaluate(…, save_dir)`, `per_user_metrics` |
#
# Ví dụ: một người có 3 sản phẩm trong R_train thuộc nhóm "3". Nếu sản phẩm test của người đó đứng hạng 7 thì
# Recall@10 = 1 và NDCG@10 = 1/log2(7 + 1) = 0,333; đứng hạng 15 thì cả hai bằng 0.

# %%
so_tt = np.array([len(R_train[u]) for u in sp.users.tolist()])
NHOM = [("3", 3, 3), ("4–5", 4, 5), ("6–10", 6, 10), ("≥ 11", 11, 10**9)]
nhom_u = np.full(len(so_tt), "", dtype=object)
for ten_n, a, b in NHOM:
    nhom_u[(so_tt >= a) & (so_tt <= b)] = ten_n
assert so_tt.min() == 3 and (nhom_u != "").all()
CS7 = [("R@10", "recall@10"), ("N@10", "ndcg@10"), ("R@20", "recall@20"), ("N@20", "ndcg@20")]
dong = []
for (ten, nhanh), r_ in KQ.items():
    doc = lambda x: np.load(DIR_E1 / f"{ten}_{nhanh}_{x}.npy")
    assert np.array_equal(doc("users"), sp.users)
    pu7 = E.per_user_metrics(doc("rank_full"), doc("top20_full"), sp.pos)
    assert all(abs(pu7[m].mean() - r_["full"][m]) < 1e-12 for _, m in CS7)        # hàng "tất cả" = E1
    for ten_n in [n[0] for n in NHOM] + ["tất cả"]:
        chon_ = np.ones(len(so_tt), bool) if ten_n == "tất cả" else nhom_u == ten_n
        dong.append({"mô hình": ten, "nhánh": nhanh, "nhóm |R_train(u)|": ten_n, "số người": int(chon_.sum()),
                     **{k: float(pu7[m][chon_].mean()) for k, m in CS7}})
E7 = pd.DataFrame(dong)
E7.to_csv(OUT / "E7_nhom_nguoi_dung_thua.csv", index=False)
print(f"Người 409: {len(R_train[U409])} sản phẩm trong R_train -> nhóm \"{nhom_u[sp.users.tolist().index(U409)]}\"")
print(E7.to_string(index=False, float_format="%.4f"))

# %%
for nhanh in ("truoc_mat_na", "mat_na_qd49"):
    a = E7[(E7["mô hình"] == "LightGCN") & (E7["nhánh"] == nhanh)].set_index("nhóm |R_train(u)|")
    b = E7[(E7["mô hình"] == "CaKG-Rec") & (E7["nhánh"] == nhanh)].set_index("nhóm |R_train(u)|")
    hieu = b[[k for k, _ in CS7]] - a[[k for k, _ in CS7]]
    print(f"\nCaKG-Rec − LightGCN đối chứng, {nhanh} (dương = CaKG-Rec cao hơn; seed 1, chưa kiểm định):")
    print(hieu.assign(**{"số người": a["số người"]}).to_string(float_format="%+.4f"))
lg7 = E7[(E7["mô hình"] == "LightGCN") & (E7["nhánh"] == "truoc_mat_na")].set_index("nhóm |R_train(u)|")
print(f"\nLightGCN đối chứng, trước mặt nạ: R@10 nhóm \"3\" = {lg7.loc['3', 'R@10']:.4f}, nhóm \"≥ 11\" = "
      f"{lg7.loc['≥ 11', 'R@10']:.4f}, tất cả = {lg7.loc['tất cả', 'R@10']:.4f}")
dau_ra("E7", f"out/E7_nhom_nguoi_dung_thua.csv: {len(E7)} dòng", file=["E7_nhom_nguoi_dung_thua.csv"])

# %% [markdown]
# ## Thí nghiệm phụ — CRC chọn ngưỡng chặn ống chưa rõ (chương 2, mục 2.7.5) — đọc kết quả đã chạy
#
# | | |
# |---|---|
# | Đầu vào | `v3_crc_summary_gop.json` (gốc `summary_gop_20261107_205310.json`, chạy trên Kaggle 07/11/2026, 5 mô hình LightGCN đối chứng) |
# | Xử lý | Giả lập che ngàm khoảng 15% ống của M, chọn ngưỡng θ̂ bằng CRC trên nửa val, đo rủi ro trên nửa đánh giá và tập kiểm tra. Chưa đưa vào hệ thống chạy |
# | Đầu ra | `out/TN_phu_crc.csv` (Bảng 2.18 chương 2) |
# | Code | `kaggle/crc_runner.py` |

# %%
crc = json.loads(tim("v3_crc_summary_gop.json").read_text())["aggregate"]
ms = lambda d_: f"{d_['mean']:.4f} ± {d_['sd']:.4f}"
CRC = pd.DataFrame([{"hàm mất mát | γ": k, "θ̂": ms(v["lamA"]), "ngưỡng cos": ms(v["cosA"]),
                    "rủi ro val": ms(v["riskA_eval"]), "rủi ro test": ms(crc["test_deploy"][k]["riskA"]),
                    "rủi ro test nếu θ = 0": ms(crc["test_deploy"][k]["riskA_lam0"])}
                   for k, v in crc["deploy"].items()])
CRC.to_csv(OUT / "TN_phu_crc.csv", index=False)
print(f"Số ống bị che mỗi seed: {ms(crc['H_size'])}")
print(CRC.to_string(index=False))

# %% [markdown]
# ## E8. So sánh và chọn mô hình, xuất Gói mô hình (chương 2, mục 2.7.6, 2.7.7)
#
# | | |
# |---|---|
# | Đầu vào | Bảng 5 seed (E3, nguồn như E3); chi phí seed 1 từ `ckpt_*_s1_result.json`; mô hình đã học (M8); **Ma trận tương thích** (M3), **Đồ thị tri thức** (M4), **Bảng thuộc tính** (M2), **Tập tương tác** (M1) |
# | Xử lý | Xếp mô hình theo NDCG@20 trên **val** (chọn trên val, không chọn trên test), xem thêm CVR@10 trước mặt nạ và chi phí (giây mỗi epoch, số tham số, số epoch). Đóng gói mô hình được chọn cùng mọi dữ liệu dịch vụ cần, ghi sha256 từng file. Gói hiện đóng **LightGCN đối chứng + mặt nạ cứng**: CaKG-Rec không chính xác hơn trên val và test, đắt hơn mỗi epoch; SimGCL có val cao nhất nhưng chưa có câu giải thích theo đường thân–ống. Đổi lựa chọn thì đổi biến `MO_HINH_CHON` và phần lưu mô hình |
# | Đầu ra | **Gói mô hình** `out/goi_mo_hinh/` (29 file, khoảng 105 MiB): mô hình (`model_state_dict.pt`, `embeddings.npz` chứa e_u, e_i đã lan truyền, `meta.json`), Ma trận tương thích (`M3_ma_tran_M.npz` và hai dạng suy ra, `compat_pairs.csv`, `body_index.json`, `lens_index.json`, `mount_rules.toml`), Đồ thị tri thức (`kg_hetero.pt`, `kg_edges_*.csv`, `kg_node_index.json`), Bảng thuộc tính (`item_attributes.csv`), bảng mã, lịch sử người dùng (`train.txt`, `val.txt`, `test.txt`), `manifest.json` (sha256 từng file). Đưa cho Recommendation Service (M9–M11) |
# | Code | Bảng và đóng gói viết trong ô; dịch vụ đọc cùng định dạng: `ai/service/core.py` |

# %%
dong = []
for _, r_ in bang_c[bang_c.khoa.str.endswith("truoc_mat_na")].iterrows():
    dong.append({"mô hình": r_.mo_hinh, "seed val": int(r_.so_seed_val),
                 "val N@20 (TB)": r_["val_ndcg@20_mean"] if r_.so_seed_val else np.nan, "seed test": int(r_.so_seed_test),
                 "test R@10 (TB)": r_["test_recall@10_mean"], "CVR@10 trước mặt nạ": r_["test_cvr@10_mean"],
                 "nguồn": "v3_c_val_test_5seed.csv"})
for k, ten in TEN_TB.items():
    v = [d_["ndcg20_old"] for d_ in tb["val_check"][k].values()]
    t_ = tb["tables"][f"{k}|truoc_mat_na"]
    dong.append({"mô hình": ten, "seed val": len(v), "val N@20 (TB)": float(np.mean(v)), "seed test": t_["n_seeds"],
                 "test R@10 (TB)": t_["full"]["recall@10"]["mean"], "CVR@10 trước mặt nạ": t_["cvr"]["cvr@10"]["mean"],
                 "nguồn": "v3_tb_tong_hop_baseline.json"})
E8 = pd.DataFrame(dong).sort_values("val N@20 (TB)", ascending=False, na_position="last")
E8.to_csv(OUT / "E8_bang_so_sanh.csv", index=False)
print("Xếp theo NDCG@20 trên val (trung bình các seed); test chỉ để báo cáo:")
print(E8.to_string(index=False, float_format="%.4f"))
chi_phi = []
for ten, m_, f_ in (("LightGCN đối chứng", lg, "ckpt_lightgcn_s1_result.json"), ("CaKG-Rec", ck, "ckpt_cakg_s1_result.json")):
    r_ = json.loads(tim(f_).read_text())
    chi_phi.append({"mô hình": ten, "số tham số": sum(p.numel() for p in m_.parameters()),
                    "giây / epoch (GPU, huấn luyện chính)": r_["median_sec_per_epoch"], "epoch tốt nhất": r_["best_epoch"],
                    "epoch đã chạy": r_["epochs_run"], "val N@20 seed 1": r_["best_val_ndcg@20_during_training"]})
CHI_PHI = pd.DataFrame(chi_phi)
CHI_PHI.to_csv(OUT / "E8_chi_phi.csv", index=False)
print("\nChi phí (seed 1):\n" + CHI_PHI.to_string(index=False, float_format="%.5f"))
MO_HINH_CHON = "LightGCN đối chứng + mặt nạ QĐ 4-9"
print(f"\nMô hình đóng vào Gói mô hình: LightGCN đối chứng + mặt nạ cứng (seed 1)")

# %%
GOI = OUT / "goi_mo_hinh"
GOI.mkdir(exist_ok=True)
torch.save({k: v.cpu() for k, v in lg.state_dict().items()}, GOI / "model_state_dict.pt")
np.savez(GOI / "embeddings.npz", eU=eU_lg.cpu().numpy(), eI=eI_lg.cpu().numpy())
for p in sorted((DATA / "kg").glob("*")):
    if p.suffix in (".csv", ".json", ".npz", ".pt"):                         # bỏ log của các lần chạy
        shutil.copyfile(p, GOI / p.name)
for ten in ("user_map.json", "item_map.json", "train.txt", "val.txt", "test.txt"):
    shutil.copyfile(DATA / "processed" / ten, GOI / ten)
shutil.copyfile(REPO / "ai/config/mount_rules.toml", GOI / "mount_rules.toml")
shutil.copyfile(OUT / "M3_ma_tran_M.npz", GOI / "M3_ma_tran_M.npz")
meta_goi = {"model": "LightGCN + mặt nạ QĐ 4-9", "seed": 1, "run_dir": "results/v3/s1_20261106/lightgcn_l2-1e-03_s1",
            "best_pt_sha256": sha_tep(tim("ckpt_lightgcn_s1_best.pt")), "cfg": cfg_lg, "device_propagate": DEV.type,
            "n_users": N_U, "n_items": N_I, "dim": cfg_lg["dim"], "git": {"commit": COMMIT, "dirty": False},
            "torch": torch.__version__, "created": time.strftime("%Y%m%d_%H%M%S"),
            "embeddings_sha256": sha_tep(GOI / "embeddings.npz")}
(GOI / "meta.json").write_text(json.dumps(meta_goi, indent=2, ensure_ascii=False), encoding="utf-8")

def thanh_phan(ten):
    if ten in ("model_state_dict.pt", "embeddings.npz", "meta.json"): return "mô hình đã chọn"
    if ten in ("M3_ma_tran_M.npz", "compatibility_matrix.npz", "unknown_mask.npz", "compat_pairs.csv", "body_index.json",
               "lens_index.json", "mount_rules.toml", "mount_compat_stats.json"): return "Ma trận tương thích"
    if ten.startswith("kg_"): return "Đồ thị tri thức"
    if ten == "item_attributes.csv": return "Bảng thuộc tính"
    if ten.endswith("_map.json"): return "bảng mã"
    return "lịch sử người dùng (Tập tương tác)"

MANIFEST = {p.name: {"thanh_phan": thanh_phan(p.name), "bytes": p.stat().st_size, "sha256": sha_tep(p)}
            for p in sorted(GOI.iterdir()) if p.name != "manifest.json"}
(GOI / "manifest.json").write_text(json.dumps({"mo_hinh_chon": MO_HINH_CHON, "commit": COMMIT, "files": MANIFEST},
                                              indent=1, ensure_ascii=False), encoding="utf-8")
bang_goi = pd.DataFrame([{"thành phần": v["thanh_phan"], "byte": v["bytes"]} for v in MANIFEST.values()])
bang_goi = bang_goi.groupby("thành phần").byte.agg(["size", "sum"]).rename(columns={"size": "số file", "sum": "MiB"})
print(bang_goi.assign(MiB=bang_goi.MiB / 2**20).to_string(float_format="%.2f"))
assert {"embeddings.npz", "M3_ma_tran_M.npz", "compatibility_matrix.npz", "kg_hetero.pt", "item_attributes.csv",
        "user_map.json"} <= set(MANIFEST)
dau_ra("E8", f"Gói mô hình: out/goi_mo_hinh/, {len(MANIFEST) + 1} file (kể cả manifest.json), "
             f"{(sum(v['bytes'] for v in MANIFEST.values()) + (GOI / 'manifest.json').stat().st_size) / 2**20:.1f} MiB "
             "-> M9, M10, M11", "out/E8_bang_so_sanh.csv, out/E8_chi_phi.csv",
       file=["E8_bang_so_sanh.csv", "E8_chi_phi.csv"])

# %% [markdown]
# ## Chuỗi kiểm của giai đoạn 1 (chương 2, mục 2.6.5, Bảng A.15)
#
# Tóm các phép kiểm đã chạy ở trên, để thấy số trong notebook nối được về dữ liệu thô và về mô hình đã báo cáo:
# dữ liệu thô → dữ liệu trung gian trùng bản dùng huấn luyện → checkpoint được huấn luyện trên đúng dữ liệu đó (sha256
# ghi trong `config.json` của checkpoint) → loss 2 epoch đầu trùng → checkpoint trùng bản đã chấm test → chấm lại test
# trùng. Bảng lưu ở `out/chuoi_kiem.csv`.

# %%
cfg_in = {ten: json.loads(tim(f"ckpt_{ten}_s1_config.json").read_text())["inputs_sha256"] for ten in ("lightgcn", "cakg")}
tep_du_lieu = sorted({k for v in cfg_in.values() for k in v if k.startswith("ai/data/")})
khop_cfg = sum(all(cfg_in[t_].get(k) == REF[k.removeprefix("ai/data/")]["sha256"] for t_ in cfg_in) for k in tep_du_lieu)
khop_nb = sum(KIEM.get(k.removeprefix("ai/data/"), KIEM.get(k.removeprefix("ai/data/") + " (so từng tensor)",
              KIEM.get(k.removeprefix("ai/data/") + " (so từng ô)"))) is True for k in tep_du_lieu)
n_tep = sum(1 for k in KIEM if k.startswith(("processed/", "interim/", "kg/")))
n_tep_ok = sum(v is True for k, v in KIEM.items() if k.startswith(("processed/", "interim/", "kg/")))
CHUOI = pd.DataFrame([
    ("D1, D2 thô tải về trùng bản nhóm tải 07/10/2026 (byte, sha256)", "Nạp D1, D2",
     f"{sum(v for k, v in KIEM.items() if k.startswith('D1, D2 thô'))}/2"),
    ("D1, D2 thuộc lĩnh vực trùng lần lọc trước (sha256)", "Nạp D1, D2",
     f"{sum(v for k, v in KIEM.items() if k.startswith('lọc lĩnh vực'))}/2"),
    ("File sinh ở M1–M4 trùng bản dùng huấn luyện (sha256; npz so từng ô; kg_hetero.pt so từng tensor)", "M1–M4",
     f"{n_tep_ok}/{n_tep}"),
    ("Dữ liệu ghi trong config.json của hai checkpoint (sha256) = bản dùng huấn luyện", "M8", f"{khop_cfg}/{len(tep_du_lieu)}"),
    ("… và = file notebook vừa sinh", "M1–M4, M8", f"{khop_nb}/{len(tep_du_lieu)}"),
    ("Loss 2 epoch đầu trùng lần huấn luyện chính (lệch lớn nhất)", "M8",
     " | ".join(f"{k} {v:.1e}" for k, v in LECH_LOSS.items())),
    ("sha256 checkpoint = sha ghi ở lần chấm test", "M5, M8",
     f"{sum(v for k, v in KIEM.items() if k.startswith('checkpoint'))}/2"),
    ("Chấm lại test seed 1 trùng result.json của lần chấm test", "E1–E2", f"{n_khop}/{len(E12)}"),
    ("Giải thích: số câu, lỗi sự kiện, PC@10 trùng seed 1", "E6",
     f"{int((E6['so seed 1'] == 'KHỚP').sum())}/{int((~E6['chỉ số'].isin(DO_TRUNG_THUC)).sum())}"),
    ("File kết quả 5 seed (E3–E5) trùng sha256 lúc đóng gói dataset", "E3–E5",
     f"{sum(v for k, v in KIEM.items() if k.startswith('kết quả 5 seed'))}/{len(NGUON_E35)}")],
    columns=["phép kiểm", "khối", "kết quả"])
CHUOI.to_csv(OUT / "chuoi_kiem.csv", index=False)
print(CHUOI.to_string(index=False))
print("File khác bản dùng huấn luyện:", [k for k, v in KIEM.items() if v is not True])

# %% [markdown]
# ---
# # GIAI ĐOẠN 2 — TƯ VẤN (online): Recommendation Service
#
# Trong hệ thống, M9–M11 là dịch vụ FastAPI (`ai/service/app.py`, `core.py`): nạp Gói mô hình một lần lúc khởi động;
# mỗi yêu cầu nhận mã người dùng u, tự tra lịch sử và tập thân B_u của u, trả về JSON gồm 10 gợi ý, câu giải thích cho
# các ống, số ống bị chặn. Ứng dụng web (React → Spring Boot, chương 3) gọi dịch vụ này.
#
# **Trong notebook**, ba khối dưới **chỉ đọc Gói mô hình do E8 xuất** (`out/goi_mo_hinh/`), chạy cho người 409 và ba
# người minh họa. Ô đầu kiểm sha256 từng file trong gói theo `manifest.json`, và kiểm các file đó trùng file mà các hàm
# dựng câu của repo đọc (`ai/data/…`). Cột CaKG-Rec ở M9, M10 là đối chiếu, tính từ mô hình của M8, không có trong gói.

# %%
MF = json.loads((GOI / "manifest.json").read_text(encoding="utf-8"))["files"]
ok_mf = all(sha_tep(GOI / f) == v["sha256"] for f, v in MF.items())
cung_tep = {f: (DATA / "kg" / f if (DATA / "kg" / f).exists() else DATA / "processed" / f) for f in MF
            if (DATA / "kg" / f).exists() or (DATA / "processed" / f).exists()}
ok_repo = all(sha_tep(p) == MF[f]["sha256"] for f, p in cung_tep.items())
print(f"Gói mô hình: {len(MF)} file + manifest.json; sha256 từng file đúng manifest: {ok_mf}; "
      f"{len(cung_tep)} file dữ liệu trùng file ở ai/data mà hàm của repo đọc: {ok_repo}")
assert ok_mf and ok_repo
g_attr = pd.read_csv(GOI / "item_attributes.csv", usecols=["iid", "item_type", "mount", "title"],
                     keep_default_na=False).set_index("iid")
g_loai = g_attr.item_type
g_bi, g_li, g_im = (json.loads((GOI / f).read_text(encoding="utf-8")) for f in ("body_index.json", "lens_index.json", "item_map.json"))
g_asin = {v: a for a, v in g_im.items()}
g_npz = np.load(GOI / "M3_ma_tran_M.npz")
g_M, g_muc = g_npz["M"], [str(x) for x in g_npz["muc"]]
g_z = np.load(GOI / "embeddings.npz")
eU_g, eI_g = torch.as_tensor(g_z["eU"]), torch.as_tensor(g_z["eI"])
g_tr = {int(l.split()[0]): [int(x) for x in l.split()[1:]] for l in open(GOI / "train.txt")}
g_va = {int(l.split()[0]): int(l.split()[1]) for l in open(GOI / "val.txt")}
g_te = {int(l.split()[0]): int(l.split()[1]) for l in open(GOI / "test.txt")}
than_cua_g = {u: {i for i in its if g_loai[i] == "than"} for u, its in g_tr.items()}
than_cua_g = {u: bs for u, bs in than_cua_g.items() if bs}
print(f"Từ gói: {len(g_tr):,} người, {eI_g.shape[0]:,} sản phẩm, M {g_M.shape} với mức {g_muc}; "
      f"{len(than_cua_g):,} người có thân trong lịch sử train")
assert than_cua_g == {u: set(v) for u, v in than_cua.items()} and np.array_equal(g_M, M)

# %% [markdown]
# ## M9. Chấm điểm và xếp hạng (chương 2, mục 2.5.1)
#
# | | |
# |---|---|
# | Đầu vào | Mã người dùng u; vector e_u, e_i trong **Gói mô hình** (`embeddings.npz`, 67.661 × 64 và 27.940 × 64); lịch sử của u trong gói (`train.txt`, `val.txt`) |
# | Xử lý | ŷ_ui = e_uᵀe_i cho cả 27.940 sản phẩm; bỏ sản phẩm u đã có (ở đây chấm như tập kiểm tra nên bỏ cả sản phẩm val); xếp điểm giảm dần, hai sản phẩm cùng điểm xếp theo hoán vị cố định π (seed 20261009) để kết quả lặp lại được |
# | Đầu ra | Danh sách ứng viên có điểm (điểm mọi ứng viên, thứ tự xếp hạng): `out/M9_ung_vien_4_nguoi.csv` (uid, mô hình, hạng, iid, điểm của mọi ứng viên của 4 người); `out/M9_top10_4_nguoi.csv` (top-10 trước mặt nạ của 4 người); đưa cho M10. Ô cuối ghi thêm `out/M7_diem_4_nguoi.csv` của M7 |
# | Code | `ai/pipeline/eval_05.py`: `tie_keys`, `full_rank`, `make_split`; dịch vụ: `ai/service/core.py`: `recommend`; xếp hạng viết lại trong ô để so |
#
# Bốn người chọn theo quy tắc cố định (uid nhỏ nhất thỏa điều kiện): người 409; một người có từ hai thân cùng ngàm trở
# lên (để thấy cách chọn b* ở M11); một người có thân nằm ngoài M (mặt nạ không chặn); một người không có thân.

# %%
ngam = lambda b: g_attr.mount[b]
trong_M = lambda b: g_asin[b] in g_bi
u_2than = next(u for u in sorted(than_cua_g) if len(than_cua_g[u]) >= 2 and all(trong_M(b) for b in than_cua_g[u])
               and len({ngam(b) for b in than_cua_g[u]}) < len(than_cua_g[u]))
u_ngoaiM = next(u for u in sorted(than_cua_g) if any(not trong_M(b) for b in than_cua_g[u]))
u_khong = next(u for u in sorted(g_te) if u not in than_cua_g)
NGUOI = {U409: "ví dụ xuyên suốt", u_2than: "≥ 2 thân cùng ngàm, đều trong M", u_ngoaiM: "có thân ngoài M",
         u_khong: "không có thân"}
for u, mo_ta in NGUOI.items():
    print(f"người {u:>5} ({mo_ta}): thân trong train = "
          f"{[(b, ngam(b), 'trong M' if trong_M(b) else 'ngoài M') for b in sorted(than_cua_g.get(u, []))]}")
PI = E.tie_keys(N_I)
assert np.array_equal(PI, ev.pi)

def xep_hang(diem_u, u, k=10):
    """Bỏ sản phẩm đã có (train + val, vì chấm như tập kiểm tra), xếp theo điểm giảm dần, hòa thì theo π tăng dần."""
    d_ = diem_u.detach().cpu().numpy().astype(np.float64)
    ung_vien = np.setdiff1d(np.arange(N_I), g_tr[u] + [g_va[u]])
    thu_tu = ung_vien[np.lexsort((PI[ung_vien], -d_[ung_vien]))]
    return thu_tu[:k], d_, int(np.flatnonzero(thu_tu == g_te[u])[0]) + 1

sf_ck = ck.make_scorer(comps, ck.hidx)
DIEM = {u: {"LightGCN": eU_g[u] @ eI_g.T, "CaKG-Rec": sf_ck(torch.tensor([u], device=DEV))[0]} for u in NGUOI}
TOP = {(u, m_): xep_hang(DIEM[u][m_], u) for u in NGUOI for m_ in ("LightGCN", "CaKG-Rec")}
sub = E.make_split("test", train, {u: R_test[u] for u in NGUOI}, val=R_val, users=sorted(NGUOI))
for m_, f in (("LightGCN", lg.score_fn()), ("CaKG-Rec", sf_ck)):
    fr_ = E.full_rank(f, sub, ev.pi, k_max=10, k_list=[10])
    assert all(np.array_equal(fr_["top"][r_], TOP[(u, m_)][0]) and fr_["rank"][r_] == TOP[(u, m_)][2]
               for r_, u in enumerate(sub.users.tolist()))
print("Xếp hạng từ gói (viết trong ô) trùng eval_05.full_rank trên mô hình của M8 (top-10 và hạng sản phẩm test), "
      "4 người, 2 mô hình")

# %%
def in_top(top, d_, nhan=lambda i: ""):
    for r_, i in enumerate(top, 1):
        a = g_attr.loc[int(i)]
        print(f"  {r_:>2}. iid {i:>5} {a.item_type:<8} {a.mount or '-':<9} ŷ = {d_[i]:+.4f} {nhan(int(i))}"
              f"| {a.title[:52]}")

for m_ in ("LightGCN", "CaKG-Rec"):
    top, d_, hang_test = TOP[(U409, m_)]
    print(f"\nNgười 409, {m_}{' (đối chiếu, không có trong gói)' if m_ == 'CaKG-Rec' else ' (từ Gói mô hình)'}: "
          f"{N_I - len(g_tr[U409]) - 1:,} ứng viên; sản phẩm test iid {g_te[U409]} đứng hạng {hang_test:,}. Top-10:")
    in_top(top, d_)
DS_DIEM = pd.concat([pd.DataFrame({"uid": u, "mo_hinh": m_, "hang": np.arange(1, 11), "iid": TOP[(u, m_)][0],
                                    "diem": TOP[(u, m_)][1][TOP[(u, m_)][0]]})
                     for u in NGUOI for m_ in ("LightGCN", "CaKG-Rec")])
DS_DIEM.to_csv(OUT / "M9_top10_4_nguoi.csv", index=False)
assert len(TOP[(U409, "LightGCN")][0]) == 10 and DIEM[U409]["LightGCN"].shape == (N_I,)
# Lưu: điểm M7 của 4 người với mọi sản phẩm; mọi ứng viên theo thứ tự xếp hạng (10 dòng đầu mỗi người = top-10 ở trên)
luu_bang("M7_diem_4_nguoi.csv", pd.DataFrame({"iid": np.arange(N_I), **{
    f"điểm người {u}": DIEM[u]["CaKG-Rec"].detach().cpu().double().numpy() for u in NGUOI}}))
UNG_VIEN = {(u, m_): xep_hang(DIEM[u][m_], u, k=N_I)[:2] for u in NGUOI for m_ in ("LightGCN", "CaKG-Rec")}
assert all(np.array_equal(UNG_VIEN[k_][0][:10], TOP[k_][0]) for k_ in TOP)
luu_bang("M9_ung_vien_4_nguoi.csv", pd.concat([pd.DataFrame({"uid": u, "mo_hinh": m_, "hang": np.arange(1, len(t_) + 1),
                                                            "iid": t_, "diem": d_[t_]}) for (u, m_), (t_, d_) in UNG_VIEN.items()]))
dau_ra("M9", f"Danh sách ứng viên có điểm: người 409 có {N_I - len(g_tr[U409]) - 1:,} ứng viên, mỗi ứng viên một điểm "
             f"ŷ và một hạng -> M10", f"out/M9_top10_4_nguoi.csv: {len(DS_DIEM)} dòng",
       file=["M9_ung_vien_4_nguoi.csv", "M9_top10_4_nguoi.csv", "M7_diem_4_nguoi.csv"])

# %% [markdown]
# ## M10. Lọc ràng buộc – mặt nạ cứng (chương 2, mục 2.5.2)
#
# | | |
# |---|---|
# | Đầu vào | Danh sách ứng viên có điểm (**M9**); B_u = các thân trong lịch sử train của u (gói: `train.txt`, `item_attributes.csv`); **Ma trận tương thích M** trong gói (`M3_ma_tran_M.npz`, 537 × 1.033) |
# | Xử lý | (2.12): ống l (trong M) bị chặn khi u có thân, **mọi** thân của u đều nằm trong M, và với mọi thân b của u, M_bl ∈ 𝒬⁻ (không thuộc 𝒬⁺, không là `unknown`: chắc chắn không lắp trực tiếp); tức Z_u = {l: M_bl ∈ 𝒬⁻ với mọi b ∈ B_u}. `requires_adapter` thuộc 𝒬⁻ nên bị chặn; `unknown` không bị chặn. (2.13): ŷ' = −∞ với ống bị chặn, sản phẩm khác giữ điểm; lấy lại top-K. Chỉ chặn khi chắc chắn, để không bỏ sót ống có thể lắp được |
# | Đầu ra | Top-K hợp lệ: `out/M10_top10_4_nguoi.csv` (top-10 sau mặt nạ của 4 người, cùng cột với `out/M9_top10_4_nguoi.csv`); tập ống bị chặn của u: `out/M10_ong_bi_chan_4_nguoi.csv` (mỗi dòng một ống bị chặn, kèm mức của ô M với từng thân; người không có ống nào bị chặn thì không có dòng); đưa cho M11 |
# | Code | `ai/pipeline/eval_05.py`: `certain_violation_mask`; `ai/pipeline/eval_cakg.py`: `mask_scorer`; mặt nạ đọc thẳng từ M viết trong ô để so |
#
# Ví dụ: người 409 chỉ có thân D3100 (Nikon F, APS-C). Ống Canon EF có ô M = `incompatible` với D3100 → bị chặn. Ống
# Nikon DX có ô `compatible_with` → giữ. Người có thêm một thân ngoài M thì không ống nào bị chặn, vì không chắc ống đó
# có lắp được lên thân kia hay không.

# %%
khong_chan = np.isin(g_M, [MA["compatible_with"], MA["crops_sensor"], MA["unknown"]])   # 𝒬⁺ hoặc unknown, tức không thuộc 𝒬⁻
g_cot = {g_im[a]: c for a, c in g_li.items()}                         # iid ống -> cột của M

def ong_bi_chan(u):
    """(2.12), đọc thẳng từ M."""
    bs = than_cua_g.get(u, set())
    if not bs or any(not trong_M(b) for b in bs):
        return set()
    duoc = khong_chan[[g_bi[g_asin[b]] for b in bs]].any(0)
    return {l for l, c in g_cot.items() if not duoc[c]}

col_mask = {int(l): j for j, l in enumerate(cot_ong)}
sai_khac = sum(ong_bi_chan(u) != {int(cot_ong[j]) for j in np.flatnonzero(MASK[u])} for u in range(N_U))
print(f"Mặt nạ đọc thẳng từ M trùng eval_05.certain_violation_mask (đọc hai dạng suy ra) cho cả {N_U:,} người: "
      f"{sai_khac == 0} | {int(MASK.any(1).sum()):,} người có ống bị chặn; trung bình "
      f"{MASK[MASK.any(1)].sum(1).mean():.0f} / {len(cot_ong):,} ống trong M bị chặn mỗi người đó")
assert sai_khac == 0
CHAN = {u: ong_bi_chan(u) for u in NGUOI}
TOP_MN = {}
for u, mo_ta in NGUOI.items():
    for m_ in ("LightGCN", "CaKG-Rec"):
        d2 = DIEM[u][m_].clone()
        if CHAN[u]:
            d2[torch.tensor(sorted(CHAN[u]), device=d2.device)] = -float("inf")   # (2.13)
        TOP_MN[(u, m_)] = xep_hang(d2, u)
        top0 = TOP[(u, m_)][0]
        vi_pham = [int(l) for l in top0 if C.judge_lens(int(l), than_cua_g.get(u, set()), ctx) is True]
        print(f"người {u:>5} ({mo_ta}), {m_:<8}: chặn {len(CHAN[u]):>5} ống | ống vi phạm trong top-10 trước mặt nạ "
              f"{vi_pham} | top-10 đổi: {sorted(int(x) for x in set(top0) - set(TOP_MN[(u, m_)][0]))} -> "
              f"{sorted(int(x) for x in set(TOP_MN[(u, m_)][0]) - set(top0))}")

# %%
top, d_, hang_test = TOP_MN[(U409, "LightGCN")]
print(f"Người 409, hệ thống cuối (LightGCN đối chứng + mặt nạ, từ Gói mô hình): chặn {len(CHAN[U409]):,} ống; "
      f"sản phẩm test hạng {hang_test:,}.")
print(f"  Ví dụ ống bị chặn: {[(l, ngam(l), g_muc[g_M[g_bi[g_asin[D3100]], g_cot[l]]]) for l in sorted(CHAN[U409])[:5]]}")
print("Top-10 sau mặt nạ (ống có ô lắp được với D3100 đánh dấu ✓):")
in_top(top, d_, lambda i: "✓ " if i in g_cot and g_M[g_bi[g_asin[D3100]], g_cot[i]] in (1, 2) else "")
assert np.array_equal(E.full_rank(f_cuoi, sub, ev.pi, k_max=10, k_list=[10])["top"][sorted(NGUOI).index(U409)], top)
assert not set(top.tolist()) & CHAN[U409]
# Lưu: top-10 sau mặt nạ của 4 người, hai mô hình; tập ống bị chặn, kèm mức của ô M với từng thân của người đó
luu_bang("M10_top10_4_nguoi.csv", pd.concat([pd.DataFrame({"uid": u, "mo_hinh": m_, "hang": np.arange(1, 11), "iid": t_,
                                                          "diem": d2[t_]}) for (u, m_), (t_, d2, _) in TOP_MN.items()]))
luu_bang("M10_ong_bi_chan_4_nguoi.csv", pd.DataFrame(
    [{"uid": u, "iid": l, "ngàm": ngam(l), "mức với từng thân của người này": "; ".join(
        f"{b}: {g_muc[g_M[g_bi[g_asin[b]], g_cot[l]]]}" for b in sorted(than_cua_g[u])), "tiêu đề": g_attr.title[l]}
     for u in NGUOI for l in sorted(CHAN[u])]))
dau_ra("M10", f"Top-10 hợp lệ của 409: {top.tolist()}; tập ống bị chặn: {len(CHAN[U409]):,} ống -> M11",
       file=["M10_top10_4_nguoi.csv", "M10_ong_bi_chan_4_nguoi.csv"])

# %% [markdown]
# ## M11. Giải thích (chương 2, mục 2.5.3)
#
# | | |
# |---|---|
# | Đầu vào | Top-K hợp lệ (**M10**); B_u; trong gói: **Đồ thị tri thức** (`kg_hetero.pt`, `kg_edges_*.csv`), **Bảng thuộc tính** (`item_attributes.csv`), **Ma trận tương thích**, vector e_i (`embeddings.npz`) |
# | Xử lý | Với mỗi ống l trong top-K: tập ứng viên = các thân b ∈ B_u có M_bl ∈ 𝒬⁺ (có đường u → b → l). Chọn b* = argmax e_bᵀe_l (2.14) trên vector hành vi của mô hình trong gói; hòa thì lấy iid nhỏ hơn. Nhãn mục đích c* = nhãn đầu của l theo thứ tự đỉnh mục đích. Điền mẫu câu, rồi kiểm mọi cạnh của đường u → b* → l → c* có trong đồ thị. Câu chỉ nói điều có trong đồ thị nên kiểm được |
# | Đầu ra | Top-K kèm câu giải thích; đầu ra dạng JSON như dịch vụ trả về: `out/M11_dau_ra_dich_vu_409.json`; `out/M11_cau_giai_thich_4_nguoi.csv` |
# | Code | `ai/pipeline/09_explain_lightgcn.py`: `pick_body`, `LGExplainer`; `ai/pipeline/eval_cakg.py`: `PathContext`, `sentence`, `verify_explanation`, `h_edge_checker`; dịch vụ: `ai/service/core.py` |

# %%
eI_g_cpu = eI_g.cpu()
c_cpu = {k: comps[k].cpu() for k in ("h", "betaU", "betaI")}

def chon_b_sao_lg(u, l):
    """(2.14): b* = argmax_{b ∈ B_u, ô (b, l) lắp được} e_bᵀe_l (vector hành vi trong gói); hòa: iid nhỏ hơn."""
    ung_vien = sorted(b for b in than_cua_g.get(u, ()) if (b, l) in pctx.rho)
    diem = {b: float(eI_g_cpu[b] @ eI_g_cpu[l]) for b in ung_vien}
    return (min(ung_vien, key=lambda b: (-diem[b], b)) if ung_vien else None), diem

def chon_b_sao_cakg(u, l, B_uH):
    """Cách chọn của CaKG-Rec (mục 2.5.3): c_u(b, l) = β_{u,h} β_{l,h} h_bᵀh_l / |B_u^H|; hòa: iid nhỏ hơn."""
    h, bU, bI = c_cpu["h"], c_cpu["betaU"], c_cpu["betaI"]
    ung_vien = [b for b in B_uH.get(u, []) if (b, l) in pctx.rho]
    c = {b: float(bU[u, 1]) * float(bI[l, 1]) * float(h[H.item_loc[b]] @ h[H.item_loc[l]]) / len(B_uH[u])
         for b in ung_vien}
    return (min(ung_vien, key=lambda b: (-c[b], b)) if ung_vien else None), c

xp_g = X9.LGExplainer(eI_g_cpu, than_cua_g, pctx, THU_TU_MD)
xp_ck = EC.Explainer(comps, H, B_uH, pctx)
CAU = []
for u in NGUOI:
    for l in TOP_MN[(u, "LightGCN")][0].tolist():
        b_sao, diem_b = chon_b_sao_lg(u, l)
        if b_sao is None:
            continue
        ex = xp_g.explain(u, l)
        c_sao = min(pctx.suit[l], key=THU_TU_MD.index) if pctx.suit.get(l) else None
        assert ex["b_star"] == b_sao and ex["c_star"] == c_sao             # trùng 09_explain_lightgcn.LGExplainer
        cau = EC.sentence(ex, pctx)
        loi = EC.verify_explanation(ex, cau, pctx, co_canh)
        CAU.append({"uid": u, "lens": l, "b_star": b_sao, "rho": ex["rho"], "c_star": c_sao, "diem_b": diem_b,
                    "loi": loi, "cau": cau})
print(f"Câu cho top-10 sau mặt nạ của 4 người (LightGCN đối chứng, từ gói): {len(CAU)} câu, "
      f"lỗi sự kiện {sum(len(c['loi']) for c in CAU)}")
print("Người 409 — top-10 của hệ thống cuối kèm câu giải thích:")
for c in [c for c in CAU if c["uid"] == U409]:
    print(f"  ống {c['lens']}: b* = {c['b_star']} ({c['rho']}), c* = {c['c_star']}, lỗi {c['loi']}\n    «{c['cau']}»")
khong_cau = [l for l in TOP_MN[(U409, 'LightGCN')][0].tolist() if l not in {c['lens'] for c in CAU if c['uid'] == U409}]
print(f"  Không có câu (không phải ống, hoặc không thân nào của 409 lắp được nó): {khong_cau}")

# %%
nhieu = sorted(u for u in than_cua_g if len(than_cua_g[u]) >= 2)        # tìm ví dụ có ≥ 2 thân ứng viên
top_nhieu = E.full_rank(f_cuoi, E.make_split("test", train, {u: R_test[u] for u in nhieu}, val=R_val, users=nhieu),
                        ev.pi, k_max=10, k_list=[10])["top"]
vd = [(u, l) for u, hang_ in zip(nhieu, top_nhieu.tolist()) for l in hang_ if len(chon_b_sao_lg(u, l)[1]) >= 2][:3]
print("Ví dụ ống có ≥ 2 thân ứng viên — b* theo (2.14) và theo cách chọn của CaKG-Rec (đối chiếu):")
for u, l in vd:
    b_lg, d_lg = chon_b_sao_lg(u, l)
    b_ck, c_ck = chon_b_sao_cakg(u, l, B_uH)
    ex_ck = xp_ck.explain(u, l)
    assert xp_g.explain(u, l)["b_star"] == b_lg and (ex_ck is None or ex_ck["b_star"] == b_ck)
    print(f"  người {u}, ống {l}: e_bᵀe_l = { {b: round(v, 4) for b, v in d_lg.items()} } -> b* = {b_lg} | "
          f"CaKG c_u(b,l) = { {b: round(v, 5) for b, v in c_ck.items()} } -> b* = {b_ck}")
    print(f"    «{EC.sentence(xp_g.explain(u, l), pctx)}»")
pd.DataFrame(CAU).drop(columns="diem_b").to_csv(OUT / "M11_cau_giai_thich_4_nguoi.csv", index=False)
assert sum(len(c["loi"]) for c in CAU) == 0 and any(c["uid"] == U409 for c in CAU)

# %%
# Đầu ra như Recommendation Service trả về cho người 409: M9 -> M10 -> M11, mọi số đọc từ Gói mô hình
cau_409 = {c["lens"]: c["cau"] for c in CAU if c["uid"] == U409}
top_g, diem_g, _ = TOP_MN[(U409, "LightGCN")]
DV_TRUNG = bool(np.array_equal(top_g, E.full_rank(f_cuoi, sub, ev.pi, k_max=10, k_list=[10])["top"][sorted(NGUOI).index(U409)])
                and CHAN[U409] == {int(cot_ong[j]) for j in np.flatnonzero(MASK[U409])})
dau_ra_dv = {"user_id": U409, "k": 10, "so_ong_bi_chan": len(CHAN[U409]),
             "goi_y": [{"hang": r_ + 1, "item_id": int(i), "loai": g_loai[int(i)], "diem": round(float(diem_g[i]), 4),
                        "giai_thich": cau_409.get(int(i))} for r_, i in enumerate(top_g)]}
print("Dịch vụ (chỉ đọc Gói mô hình) trùng mô hình của giai đoạn 1 (top-10 và tập ống bị chặn):", DV_TRUNG)
print("Đầu ra dạng JSON như dịch vụ trả về:")
print(json.dumps(dau_ra_dv, indent=1, ensure_ascii=False))
(OUT / "M11_dau_ra_dich_vu_409.json").write_text(json.dumps(dau_ra_dv, indent=1, ensure_ascii=False), encoding="utf-8")
dau_ra("M11", f"Top-10 kèm câu giải thích của 409: {len(cau_409)} câu, lỗi sự kiện 0; "
              f"out/M11_dau_ra_dich_vu_409.json ({kt(OUT / 'M11_dau_ra_dich_vu_409.json')})",
       f"out/M11_cau_giai_thich_4_nguoi.csv: {len(CAU)} câu",
       file=["M11_dau_ra_dich_vu_409.json", "M11_cau_giai_thich_4_nguoi.csv"])

# %% [markdown]
# ## Tổng kết lần chạy
#
# Ô cuối ghi môi trường, thời gian chạy, kết quả các phép kiểm (`out/tong_ket.json`) và danh sách đầu ra (thư mục `out/`
# của phần Output).

# %%
TONG = {"commit": COMMIT, "moi_truong": MOI_TRUONG, "phut": round((time.time() - T0) / 60, 1), "kiem_v3": KIEM,
        "nguoi_minh_hoa": {str(u): m for u, m in NGUOI.items()},
        "E1_E2_khop_seed1": n_khop, "E1_E2_tong": len(E12),
        "E6_khop_seed1": int((E6["so seed 1"] == "KHỚP").sum()), "E6_tong": len(E6),
        "E7_so_nguoi_theo_nhom": lg7["số người"].to_dict(),
        "E8_mo_hinh_chon": MO_HINH_CHON, "E8_dich_vu_trung_M10": DV_TRUNG,
        "chuoi_kiem": dict(zip(CHUOI["phép kiểm"], CHUOI["kết quả"])), "M8_lech_loss": LECH_LOSS}
(OUT / "tong_ket.json").write_text(json.dumps(TONG, indent=1, ensure_ascii=False, default=str), encoding="utf-8")
print(json.dumps({k: v for k, v in TONG.items() if k != "kiem_v3"}, indent=1, ensure_ascii=False, default=str))
print("Phép kiểm trùng:", sum(v is True for v in KIEM.values()), "/", len(KIEM),
      "| khác:", [k for k, v in KIEM.items() if v is not True])
print("Đầu ra:", sorted(p.name for p in OUT.iterdir()))
