"""Nguồn của notebook Kaggle camera-store-pipeline (đổi sang .ipynb bằng py_sang_ipynb.py)."""
# %% [markdown]
# # camera-store-pipeline — Pipeline giải pháp (bản 4.1), chạy tuần tự từng module
#
# Đề tài: *Xây dựng hệ thống tư vấn cá nhân hóa lựa chọn thiết bị nhiếp ảnh trong thương mại điện tử bằng mô hình gợi ý
# lai có ràng buộc và giải thích được.* Notebook đi đúng khung `pipeline_v4.md` bản 4.1 (07/12/2026) và dùng đúng tên
# module, tên dữ liệu trung gian trong bảng tên chốt (mục 1 của file đó). Mỗi module là một khối ô, đầu ra module trước
# là đầu vào module sau, cuối mỗi module in trạng thái của **người dùng 409** (ví dụ xuyên suốt).
#
# **Thứ tự chạy:** notebook `camera-store-00-loc-linh-vuc` (lọc lĩnh vực từ toàn bộ Electronics) → notebook này.
#
# **Đầu vào của hệ thống:** chỉ hai nguồn dữ liệu thô D1 (đánh giá Amazon Electronics) và D2 (thông tin sản phẩm), cùng
# đi vào M1. Từ M2 trở đi, mọi module chỉ nhận đầu ra của các module trước. Bộ 22 luật ngàm viết từ tài liệu của hãng
# không phải dữ liệu đầu vào mà nằm trong phần xử lý của M3.
#
# **Dữ liệu trung gian:** **Tập tương tác** (M1) · **Danh mục sản phẩm** (M1) · **Bảng thuộc tính** (M2) · **Ma trận tương thích** (M3) ·
# **Đồ thị tri thức** (M4) · **Vector hành vi** (M5) · **Vector phần cứng** (M6) · **Điểm dự đoán** (M7) ·
# **Gói mô hình** (E8).
#
# | Giai đoạn | Module | Đầu vào → đầu ra | Chương 2 |
# |---|---|---|---|
# | 1. Huấn luyện (offline) | **M1. Tiền xử lý dữ liệu hành vi** | D1, D2 (bước lọc lĩnh vực chạy ở notebook 00) → Tập tương tác; Danh mục sản phẩm | 2.2.1, (2.1), (2.2), Bảng 2.1 |
# | | **M2. Trích xuất thuộc tính kỹ thuật** | Danh mục sản phẩm → Bảng thuộc tính | 2.3.1, 2.3.2, (2.6), Bảng 2.2 |
# | | **M3. Dựng ma trận tương thích** | Bảng thuộc tính (thân, ống) → Ma trận tương thích (xử lý: áp bộ 22 luật ngàm) | 2.3.1, Bảng 2.3, Phụ lục B |
# | | **M4. Dựng đồ thị tri thức** | R_train, Bảng thuộc tính, Ma trận tương thích → Đồ thị tri thức (G, H) | 2.3.2, 2.3.3 |
# | | **M5. Kênh hành vi – LightGCN** | R_train → Vector hành vi | 2.2.2, (2.3), (2.4) |
# | | **M6. Kênh phần cứng – RGAT** | H, B_u → Vector phần cứng | 2.3.3, (2.7)–(2.9) |
# | | **M7. Hợp nhất hai kênh** | Vector hành vi, Vector phần cứng → Điểm dự đoán | 2.4.1, (2.10), (2.11) |
# | | **M8. Huấn luyện có ràng buộc** | Điểm dự đoán, R_train, Ma trận tương thích, R_val → CaKG-Rec đã học | 2.4.2, (2.5), (2.12)–(2.14) |
# | Khối thực nghiệm và chọn mô hình (cuối giai đoạn 1) | **E1** Độ chính xác · **E2** Ràng buộc · **E3** Mô hình đối chứng · **E4** Ablation · **E5** Kiểm định · **E6** Giải thích · **E7** Nhóm người dùng thưa · **E8** So sánh và chọn mô hình triển khai → **Gói mô hình** · **Thí nghiệm phụ** CRC | R_test | 2.5, 2.6 (E7, E8 chưa có trong chương 2) |
# | 2. Tư vấn (online): Recommendation Service (API) | **M9. Chấm điểm và xếp hạng** | u, mô hình trong Gói mô hình, lịch sử của u → danh sách ứng viên có điểm | 2.4.3, (2.4), (2.11) |
# | | **M10. Lọc ràng buộc – mặt nạ cứng** | ứng viên, B_u, Ma trận tương thích → top-K hợp lệ, ống bị chặn | 2.4.3, (2.15), (2.16) |
# | | **M11. Giải thích** | top-K, B_u, Đồ thị tri thức, Bảng thuộc tính → top-K kèm câu giải thích | 2.4.4, (2.18), (2.19) |
#
# **Thứ tự ô khác thứ tự trong pipeline.** Pipeline đặt khối thực nghiệm ở cuối giai đoạn 1, trước giai đoạn 2. Notebook
# chạy M9–M11 **trước** khối thực nghiệm, vì E1, E2, E6 chấm toàn tập kiểm tra bằng đúng các bước của M9–M11 (xếp hạng,
# mặt nạ, dựng câu) đã viết lại và kiểm ở các ô đó. Cuối E8, notebook nạp lại Gói mô hình vừa xuất và chạy lại M9–M10
# cho người 409 chỉ từ các file trong gói (như dịch vụ API làm), để thấy kết quả trùng ô M10.
#
# **Chạy thật hay nạp kết quả cũ:** M1–M4, M9–M11 chạy thật từ dữ liệu. M5–M8 chạy huấn luyện thật vài epoch để thấy
# hàm mất mát giảm, rồi **nạp mô hình đã huấn luyện ở đợt chính** (seed 1, chọn trên val). E1, E2, E6, E7 chấm thật
# seed 1 trên tập test; E8 xuất Gói mô hình thật. E3, E4, E5, các cột 5 seed của E8 và thí nghiệm phụ CRC đọc bảng kết
# quả có sẵn (ghi nguồn từng bảng).

# %% [markdown]
# ## Cài đặt và nạp dữ liệu
#
# Mã nguồn của nhóm lấy từ git bundle trong dataset `camera-store-pipeline-data` (đúng commit, cây sạch). Chỉ cài
# torch, torch-geometric đúng phiên bản của `kaggle/requirements-kaggle.txt` (torch 2.14.1+cu126, PyG 2.8.0.post1, lấy
# từ file lock của nhóm); numpy, scipy, pandas dùng bản có sẵn của Kaggle (cài đè trong phiên đang chạy làm lỗi import),
# phiên bản thật in ở ô dưới (`MOI_TRUONG`) và ghi vào `tong_ket.json`. Dữ liệu sinh ra trong notebook nằm ở `/tmp/cs` (không lưu vào Output); chỉ bảng kết
# quả nhỏ được lưu vào `/kaggle/working/out`.

# %%
import hashlib, json, os, subprocess, sys, time, shutil, gzip, csv, random, importlib
from pathlib import Path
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
# Chỉ cài torch, torch-geometric theo bản khóa; numpy, scipy giữ bản có sẵn của Kaggle (cài đè trong phiên đang chạy
# làm lẫn file numpy cũ / mới, lần chạy 2 lỗi ImportError ở scipy). Phiên bản thật in ở MOI_TRUONG.
goi = [l.strip() for l in open(REPO / "kaggle/requirements-kaggle.txt") if l.startswith(("torch", "--extra"))]
r = subprocess.run([sys.executable, "-m", "pip", "install", "-q", *sum([g.split() for g in goi], [])],
                   capture_output=True, text=True)
print("pip:", "xong" if r.returncode == 0 else r.stderr[-2000:])

# %%
import numpy as np, pandas as pd, scipy, torch, torch.nn.functional as F
import torch_geometric
os.chdir(REPO)                                   # các script của nhóm dùng đường dẫn tương đối từ gốc repo
sys.path.insert(0, str(REPO / "ai" / "pipeline"))
DATA = REPO / "ai" / "data"
for d in ("processed", "interim", "kg"):
    (DATA / d).mkdir(parents=True, exist_ok=True)
DEV = torch.device("cuda" if torch.cuda.is_available() else "cpu")
MOI_TRUONG = {"python": sys.version.split()[0], "torch": torch.__version__, "pyg": torch_geometric.__version__,
              "numpy": np.__version__, "scipy": scipy.__version__, "pandas": pd.__version__,
              "gpu": torch.cuda.get_device_name(0) if torch.cuda.is_available() else "không có"}
print(MOI_TRUONG)
REF = json.loads(tim("ref_sha256_v3.json").read_text())

def sha_lf(p):
    """sha256 sau khi đổi CRLF -> LF (file v3 ghi trên Windows, ở đây ghi trên Linux)."""
    return hashlib.sha256(Path(p).read_bytes().replace(b"\r\n", b"\n")).hexdigest()

def kiem_v3(*rel):
    """So file vừa sinh (ai/data/<rel>) với bản v3 mà các mô hình đợt chính đã dùng."""
    for r_ in rel:
        ok = sha_lf(DATA / r_) == REF[r_]["sha256_lf"]
        print(f"  {r_:<40} {'TRÙNG bản v3' if ok else 'KHÁC bản v3'}")
        KIEM[r_] = ok
KIEM = {}
U409 = 409                                        # ví dụ xuyên suốt (pipeline_v4.md mục 6)

# %% [markdown]
# ---
# # GIAI ĐOẠN 1 — HUẤN LUYỆN (offline)
# ## M1. Tiền xử lý dữ liệu hành vi
#
# | | |
# |---|---|
# | Mục tiêu | Từ đánh giá Amazon, có tập tương tác sạch, đủ dày, chia theo thời gian không rò rỉ |
# | Đầu vào | D1 (đánh giá), D2 (thông tin sản phẩm); bước lọc lĩnh vực chạy ở notebook 00 (`camera_reviews_domain.csv.gz`: 4.042.112 đánh giá; `camera_meta_domain.jsonl.gz`: 253.260 sản phẩm) |
# | Xử lý | (đã làm ở 00: lọc lĩnh vực) → gộp bản ghi trùng (mỗi cặp người–sản phẩm giữ bản sớm nhất) → lọc 5-core lặp tới khi ổn định (2.1) → chia theo thời gian: món cuối = test, kế cuối = val, còn lại = train (2.2) → lấy tiêu đề, danh mục, nơi bán (D2) và số mã con (D1) của các sản phẩm còn lại |
# | Đầu ra | **Tập tương tác**: R_train (`train.txt`), R_val (`val.txt`), R_test (`test.txt`), bảng mã người dùng `user_map.json`, bảng mã sản phẩm `item_map.json`; **Danh mục sản phẩm**: 27.940 sản phẩm còn lại kèm tiêu đề, danh mục, nơi bán, số mã con (`M1_danh_muc_san_pham.csv`) |
# | Đưa cho | M2 (Danh mục sản phẩm), M4, M5, M6, M8 (R_train; M8 dùng thêm R_val để dừng sớm), M9 (lịch sử của u), khối thực nghiệm (R_test) |
# | Chương 2 | Mục 2.2.1, công thức (2.1), (2.2), Bảng 2.1 |
#
# Người 409 được truy từ dữ liệu thô: một ô của M1 in mã người dùng gốc trên Amazon ↔ mã 409, mọi dòng đánh giá thô
# của người đó trong lĩnh vực máy ảnh, và số phận từng dòng qua gộp trùng → 5-core → chia tập.

# %%
t = time.time()
df = pd.read_csv(tim("camera_reviews_domain.csv.gz"), dtype={"user_id": str, "parent_asin": str, "asin": str,
                                                              "rating": float, "timestamp": "int64"})
TK00 = json.loads(tim("thong_ke_00.json").read_text())
print(f"Đọc {len(df):,} đánh giá thuộc lĩnh vực ({time.time() - t:.0f}s); người dùng {df.user_id.nunique():,}, "
      f"sản phẩm có đánh giá {df.parent_asin.nunique():,}")
print("Notebook 00:", {k: TK00[k] for k in ("raw_electronics_reviews", "raw_electronics_users_exact",
                                            "raw_electronics_metadata", "raw_camera_interactions")})

# Gộp bản ghi trùng: sắp theo (người, sản phẩm, thời điểm, số sao), dòng đầu của mỗi cặp là bản sớm nhất
d = df.sort_values(["user_id", "parent_asin", "timestamp", "rating"], kind="mergesort").reset_index(drop=True)
cung_cap = d.user_id.eq(d.user_id.shift()) & d.parent_asin.eq(d.parent_asin.shift())
ban_sao = cung_cap & d.timestamp.eq(d.timestamp.shift()) & d.rating.eq(d.rating.shift())
Y0 = d.loc[~cung_cap, ["user_id", "parent_asin", "rating", "timestamp"]]
print(f"Gộp trùng: bỏ {int(cung_cap.sum()):,} dòng = {int(ban_sao.sum()):,} bản sao y hệt + "
      f"{int((cung_cap & ~ban_sao).sum()):,} đánh giá lại -> còn {len(Y0):,} tương tác")

# %%
# Lọc 5-core lặp (2.1): giữ (u, i) khi u và i đều còn >= 5 tương tác trong tập của vòng trước; dừng khi tập không đổi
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
BANG_2_1 = [  # (bước, số notebook, số chương 2 Bảng 2.1)
    ("Electronics: tương tác", TK00["raw_electronics_reviews"], 43_886_944),
    ("Electronics: người dùng", TK00["raw_electronics_users_exact"], 18_286_191),
    ("Electronics: sản phẩm có thông tin", TK00["raw_electronics_metadata"], 1_610_012),
    ("Lĩnh vực: tương tác", len(df), 4_042_112), ("Lĩnh vực: người dùng", df.user_id.nunique(), 2_502_236),
    ("Lĩnh vực: sản phẩm có đánh giá", df.parent_asin.nunique(), 253_208),
    ("Sau gộp trùng: tương tác", len(Y0), 3_990_913), ("5-core: người dùng", n_u, 67_661),
    ("5-core: sản phẩm", n_i, 27_940), ("5-core: tương tác", n_r, 595_515), ("5-core: số vòng", vong, 14)]
bang21 = pd.DataFrame(BANG_2_1, columns=["Bước", "Notebook", "Chương 2"])
bang21["Lệch"] = bang21.Notebook - bang21["Chương 2"]
print(bang21.to_string(index=False))
bang21.to_csv(OUT / "M1_bang_2_1.csv", index=False)

# %%
# Chia tập theo thời gian (2.2) — đúng logic của ai/pipeline/02_split_time_aware.py (đọc lại file 5-core như script)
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
print(f"Đầu ra M1: {len(user_to_id):,} người, {len(item_to_id):,} sản phẩm | R_train {n_train:,} tương tác "
      f"(= 595.515 − 2 × 67.661 = {595_515 - 2 * 67_661:,}) | R_val {len(R_val):,} | R_test {len(R_test):,}")
print("Kiểm rò rỉ: val trùng test", sum(R_val[u] == R_test[u] for u in R_val), "| test trong train",
      sum(R_test[u] in set(R_train[u]) for u in R_test), "| val trong train", sum(R_val[u] in set(R_train[u]) for u in R_val))
id_to_asin = {v: k for k, v in item_to_id.items()}
print("Mẫu 3 dòng train.txt:", [l.strip()[:60] for l in tr_l[:3]])
g409 = k5[k5.uid == U409].sort_values("timestamp")
tap = {i: "train" for i in R_train[U409]} | {R_val[U409]: "val", R_test[U409]: "test"}
print(f"\nNgười 409 — lịch sử {len(g409)} tương tác theo thời gian:")
for _, r_ in g409.iterrows():
    print(f"  {pd.to_datetime(r_.timestamp, unit='ms').date()}  iid {r_.iid:>5} ({r_.parent_asin})  "
          f"{r_.rating:.0f} sao  -> {tap[r_.iid]}")
assert len(R_train) == len(R_val) == len(R_test) == len(user_to_id) and n_train == 460_193
assert set(item_to_id) == set(k5.parent_asin)   # đầu vào của M2: đúng 27.940 sản phẩm này

# %%
# Người 409 truy từ dữ liệu thô: mã gốc trên Amazon <-> mã 409; số phận từng dòng đánh giá thô qua các bước của M1
ma_goc = next(u for u, k in user_to_id.items() if k == U409)
print(f"Mã người dùng gốc trên Amazon: {ma_goc}  <->  mã trong Tập tương tác (user_map.json): {user_to_id[ma_goc]}")
tho = df[df.user_id == ma_goc].sort_values(["parent_asin", "timestamp", "rating"], kind="mergesort").copy()
tho["gộp trùng"] = np.where(tho.parent_asin.duplicated(), "bỏ (trùng cặp)", "giữ")    # cùng quy tắc ô gộp trùng
con_k5 = set(k5.loc[k5.user_id == ma_goc, "parent_asin"])
tho["5-core"] = [("giữ" if a in con_k5 else "bỏ") if g == "giữ" else "—" for a, g in zip(tho.parent_asin, tho["gộp trùng"])]
tho["tập"] = [tap[item_to_id[a]] if k == "giữ" else "—" for a, k in zip(tho.parent_asin, tho["5-core"])]
tho["thời điểm"] = pd.to_datetime(tho.timestamp, unit="ms").dt.strftime("%Y-%m-%d %H:%M")
tho = tho.sort_values("timestamp", kind="mergesort")
print(f"Dòng thô của người này trong lĩnh vực máy ảnh (D1 sau bước lọc lĩnh vực của notebook 00): {len(tho)} dòng")
print(tho[["thời điểm", "parent_asin", "asin", "rating", "gộp trùng", "5-core", "tập"]].to_string(index=False))
n_gop = int((tho["gộp trùng"] == "giữ").sum()); n_k5 = int((tho["5-core"] == "giữ").sum())
print(f"Thô {len(tho)} dòng -> sau gộp trùng {n_gop} -> sau 5-core {n_k5} -> train {sum(t == 'train' for t in tho['tập'])}, "
      f"val {sum(t == 'val' for t in tho['tập'])}, test {sum(t == 'test' for t in tho['tập'])}")
print("Đánh giá của người này cho sản phẩm Electronics ngoài lĩnh vực máy ảnh đã bị bỏ ở notebook 00 (không có ở đây).")
assert n_gop == int((Y0.user_id == ma_goc).sum()) and n_k5 == len(g409)
assert set(tho.loc[tho["tập"] != "—", "parent_asin"]) == set(g409.parent_asin)

# %%
# Đầu ra thứ hai của M1 — Danh mục sản phẩm: sản phẩm còn lại sau 5-core, kèm tiêu đề, danh mục, nơi bán (D2)
# và số mã con (biến thể, đếm trong D1). Đây là toàn bộ đầu vào của M2.
items, users = set(item_to_id), set(user_to_id)
meta = {}
with gzip.open(tim("camera_meta_domain.jsonl.gz"), "rt", encoding="utf-8") as f:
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
print(f"Số mã con: {len(child):,} sản phẩm; trùng bản v3: {child == ref_child}")
with open(DATA / "interim/meta_k5_min.jsonl", "w", encoding="utf-8") as f:     # cache như 03_mount_compat
    for r_ in meta.values():
        f.write(json.dumps(r_, ensure_ascii=False) + "\n")
json.dump(child, open(DATA / "interim/child_asins_k5.json", "w", encoding="utf-8"))
DANH_MUC = pd.DataFrame([{"iid": item_to_id[a], "parent_asin": a, "title": meta[a]["title"],
                          "categories": " > ".join(meta[a]["categories"]), "store": meta[a]["store"],
                          "n_child_asin": len(child.get(a, []))} for a in sorted(items, key=item_to_id.get)])
DANH_MUC.to_csv(OUT / "M1_danh_muc_san_pham.csv", index=False)
print(f"Danh mục sản phẩm: {len(DANH_MUC):,} dòng × {DANH_MUC.shape[1]} cột -> out/M1_danh_muc_san_pham.csv")
rut = lambda x: x.assign(title=x.title.str[:48], categories=x.categories.str[:40])
print(rut(DANH_MUC.head(3)).to_string(index=False))
print("Người 409 — các sản phẩm trong lịch sử, theo Danh mục sản phẩm:")
print(rut(DANH_MUC[DANH_MUC.iid.isin(g409.iid)]).to_string(index=False))
assert len(DANH_MUC) == len(item_to_id) == 27_940                       # Danh mục sản phẩm -> M2
del df, d, Y0, Y, Y_moi

# %% [markdown]
# ## M2. Trích xuất thuộc tính kỹ thuật
#
# | | |
# |---|---|
# | Mục tiêu | Biết mỗi sản phẩm là gì (thân / ống / phụ kiện / máy khác) và thông số kỹ thuật của nó |
# | Đầu vào | **Danh mục sản phẩm** (M1): 27.940 sản phẩm kèm tiêu đề, danh mục, nơi bán, số mã con (biến thể) |
# | Xử lý | Luật đọc tiêu đề và danh mục (`mount_detect.classify_item`): loại sản phẩm, ngàm, khổ cảm biến, ống hãng thứ ba nhiều biến thể ngàm ("không chắc"); với ống: khoảng tiêu cự (2.6), khoảng khẩu độ (`lens_specs`), nhãn mục đích chụp (`usecase_labels`) |
# | Đầu ra | **Bảng thuộc tính** A (`item_attributes.csv`, 27.940 dòng) |
# | Đưa cho | M3 (ngàm, khổ của thân và ống), M4 (nút thuộc tính, cạnh `has_spec`, `suitable_for`), M11 (ngàm, tiêu cự, khẩu độ trong câu) |
# | Chương 2 | Mục 2.3.1 (bước một, hai), 2.3.2 (tiêu cự, khẩu độ, mục đích), Bảng 2.2, công thức (2.6) |
#
# Ví dụ: "Nikon D3100 DSLR Camera with 18-55mm…" → khớp luật dòng máy "D3100" → **thân**, ngàm `nikon_f`, khổ `apsc`.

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
print("Loại sản phẩm (Bảng 2.2: phụ kiện 24.301 / máy khác 1.757 / ống 1.339 / thân 543):")
print("  " + " | ".join(f"{k} {v:,} ({v / len(A) * 100:.2f}%)" for k, v in loai.items()))

# %%
import lens_specs as LS
from usecase_labels import UsecaseRules
UC = UsecaseRules()
ong = [a for a in A if a["item_type"] == "ong"]
doc_duoc = {a["iid"]: LS.read_title(a["title"]) for a in ong}
print(f"Ống đọc được tiêu cự + khẩu độ: {sum(v is not None for v in doc_duoc.values()):,} / {len(ong):,}")
print("Ví dụ (2.6): ống 18-55mm chạm các khoảng", LS.focal_nodes(18, 55), "| khẩu độ f/3.5 ->", LS.aperture_node(3.5))
mau = [a for a in ong if doc_duoc[a["iid"]] and a["mount"] == "nikon_f"][:3]
for a in mau:
    f1, f2, ap1, ap2 = doc_duoc[a["iid"]]
    print(f"  iid {a['iid']}: {a['title'][:60]}… | ngàm {a['mount']}, khổ {a['khung']} | tiêu cự {f1}-{f2} mm "
          f"-> {LS.focal_nodes(f1, f2)} | f/{ap1} -> {LS.aperture_node(ap1)} | mục đích "
          f"{sorted(UC.label_lens(a['title'], a['mount'], a['khung']))}")
A_by_iid = {a["iid"]: a for a in A}
print("\nNgười 409 — thuộc tính các sản phẩm trong lịch sử:")
for i in g409.iid:
    a = A_by_iid[i]
    print(f"  iid {i:>5}: {a['item_type']:<8} ngàm {a['mount'] or '-':<9} khổ {a['khung'] or '-':<5} "
          f"nguồn ngàm: {a['mount_source'] or '-':<12} | {a['title'][:55]}")
D3100 = next(i for i in g409.iid if A_by_iid[i]["item_type"] == "than")
assert len(A) == len(item_to_id) and A_by_iid[D3100]["mount"] == "nikon_f"   # A -> M3: có đủ 27.940 sản phẩm

# %% [markdown]
# ## M3. Dựng ma trận tương thích
#
# | | |
# |---|---|
# | Mục tiêu | Trả lời "ống l có lắp trực tiếp được lên thân b không" cho mọi cặp |
# | Đầu vào | Ngàm, khổ của thân và ống trong **Bảng thuộc tính** (M2) |
# | Xử lý | Áp bộ 22 luật ngàm viết từ tài liệu của hãng (`ai/config/mount_rules.toml`, thuộc phần xử lý của M3, không phải dữ liệu đầu vào) cho mọi cặp thân–ống, xếp 5 mức. Chỉ thân / ống đọc ra đúng một ngàm vào M; ống "không chắc" ra khỏi M. Với mỗi cặp (thân, ống): duyệt 22 luật từ trên xuống, luật đầu tiên khớp quyết định một trong 5 mức; không luật nào khớp → "không lắp được" |
# | Đầu ra | **Ma trận tương thích**: M (1 = `compatible_with` hoặc `crops_sensor`), X (1 = `unknown`), mức của từng cặp `compat_pairs.csv` |
# | Đưa cho | M4 (cạnh lắp được), M8 (L_comp), M10 (mặt nạ), E2 (CVR) |
# | Chương 2 | Mục 2.3.1, Bảng 2.3, Phụ lục B |

# %%
m03 = importlib.import_module("03_mount_compat")
luat = m03.Rules("ai/config/mount_rules.toml")
print(f"Bộ luật ngàm của M3: {len(luat.rules)} luật, mức mặc định '{luat.default}'. Ba luật đầu:")
for r_ in luat.rules[:3]:
    print("  ", {k: r_[k] for k in ("id", "body_mount", "lens_mount", "lens_khung", "level") if k in r_})
mot_ngam = lambda m: m not in ("khong_co", "khong_ro", "nhieu", "") and ">" not in m
than = [a for a in A if a["item_type"] == "than" and mot_ngam(a["mount"])]
ong_all = [a for a in A if a["item_type"] == "ong" and mot_ngam(a["mount"])]
ong_M = [a for a in ong_all if not a["uncertain"]]
print(f"Thân vào M {len(than):,} | ống 1 ngàm {len(ong_all):,}, trong đó 'không chắc' {len(ong_all) - len(ong_M)} "
      f"-> ống vào M {len(ong_M):,}")
b_idx = {a["parent_asin"]: k for k, a in enumerate(than)}
l_idx = {a["parent_asin"]: k for k, a in enumerate(ong_M)}

# %%
from collections import Counter
from scipy.sparse import csr_matrix, save_npz
Mr, Mc, Xr, Xc, dem_muc, dem_luat, n_cu, muc_d3100 = [], [], [], [], Counter(), Counter(), 0, Counter()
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
                dem_muc[muc] += 1; dem_luat[rid or "(mặc định)"] += 1; n_cu += cu
                if b["iid"] == D3100:
                    muc_d3100[muc] += 1
                if muc in ("compatible_with", "crops_sensor"):        # M = 1: lắp trực tiếp
                    Mr.append(b_idx[b["parent_asin"]]); Mc.append(l_idx[l["parent_asin"]])
                elif muc == "unknown":                                 # X = 1: chưa đủ căn cứ
                    Xr.append(b_idx[b["parent_asin"]]); Xc.append(l_idx[l["parent_asin"]])
            if muc != "incompatible":
                w.writerow([b["parent_asin"], b["iid"], l["parent_asin"], l["iid"], muc, rid, int(l["uncertain"]), int(cu)])
shape = (len(than), len(ong_M))
M_sp = csr_matrix((np.ones(len(Mr), np.int8), (Mr, Mc)), shape=shape, dtype=np.int8)
X_sp = csr_matrix((np.ones(len(Xr), np.int8), (Xr, Xc)), shape=shape, dtype=np.int8)
assert M_sp.multiply(X_sp).nnz == 0
save_npz(DATA / "kg/compatibility_matrix.npz", M_sp); save_npz(DATA / "kg/unknown_mask.npz", X_sp)
json.dump(b_idx, open(DATA / "kg/body_index.json", "w", encoding="utf-8"), indent=1)
json.dump(l_idx, open(DATA / "kg/lens_index.json", "w", encoding="utf-8"), indent=1)

# %%
tong = shape[0] * shape[1]
stats3 = {"n_items": len(A), "item_type": dict(Counter(a["item_type"] for a in A)), "n_bodies_in_M": shape[0],
          "n_lenses_in_M": shape[1], "n_lenses_uncertain": len(ong_all) - len(ong_M), "M_nnz": int(M_sp.nnz),
          "unknown_nnz": int(X_sp.nnz), "pairs_total": tong, "M_crop_unknown": n_cu, "pairs_by_level": dict(dem_muc),
          "pairs_by_rule": dict(dem_luat), "rules_file": "ai/config/mount_rules.toml"}
json.dump(stats3, open(DATA / "kg/mount_compat_stats.json", "w", encoding="utf-8"), indent=2, ensure_ascii=False)
kiem_v3("kg/compat_pairs.csv", "kg/body_index.json", "kg/lens_index.json", "kg/mount_compat_stats.json")
from scipy.sparse import load_npz
for ten, Z in (("compatibility_matrix.npz", M_sp), ("unknown_mask.npz", X_sp)):
    print(f"  kg/{ten:<38} {'TRÙNG' if (load_npz(tim('ref_' + ten)) != Z).nnz == 0 else 'KHÁC'} bản v3 (so từng ô)")
BANG_2_3 = {"compatible_with": 70_472, "crops_sensor": 2_248, "requires_adapter": 16_301, "incompatible": 459_854,
            "unknown": 5_846}
print(f"M: {shape[0]} thân × {shape[1]:,} ống = {tong:,} cặp | M = 1: {M_sp.nnz:,} ({M_sp.nnz / tong * 100:.2f}%) | "
      f"X = 1: {X_sp.nnz:,} ({X_sp.nnz / tong * 100:.2f}%)")
for k, v in BANG_2_3.items():
    print(f"  {k:<17} notebook {dem_muc[k]:>8,} | Bảng 2.3 {v:>8,} | {'KHỚP' if dem_muc[k] == v else 'LỆCH'}")
r409 = b_idx[id_to_asin[D3100]]
print(f"\nNgười 409 — hàng của D3100 (iid {D3100}, hàng {r409}) trong M: M = 1 với {M_sp[r409].nnz} ống, "
      f"X = 1 với {X_sp[r409].nnz} ống; số ống theo mức: {dict(muc_d3100)}")
assert M_sp.shape == (len(b_idx), len(l_idx)) == (537, 1033)           # M, X -> M4, M8, M10

# %% [markdown]
# ## M4. Dựng đồ thị tri thức
#
# | | |
# |---|---|
# | Mục tiêu | Gom hành vi và tri thức kỹ thuật vào một đồ thị để kênh phần cứng học và để dựng câu giải thích |
# | Đầu vào | R_train trong **Tập tương tác** (M1), **Bảng thuộc tính** (M2), **Ma trận tương thích** kèm mức của từng cặp (M3) |
# | Xử lý | Tạo 7 loại nút (người, sản phẩm, ngàm, khổ, khoảng tiêu cự, khoảng khẩu độ, mục đích) và 9 loại cạnh xuôi (`interacted_with` chỉ từ R_train; `compatible_with`, `crops_sensor` đúng các ô M = 1; `requires_adapter`; `has_spec` tới 4 loại thuộc tính; `suitable_for`), thêm chiều ngược; tự kiểm 8 điều kiện (mục 6A). Phần dài này gọi script `ai/pipeline/04_build_knowledge_graph.py`; ô sau dựng lại tay hai loại cạnh chính để đối chiếu |
# | Đầu ra | **Đồ thị tri thức**: G đầy đủ (`kg_hetero.pt`, `kg_edges_*.csv`) và đồ thị con phần cứng H (thân, ống, ngàm, khổ, mục đích) |
# | Đưa cho | M6 (H), M11 (G, để dựng và kiểm câu giải thích) |
# | Chương 2 | Mục 2.3.2, 2.3.3, Hình 2.2 |

# %%
r = subprocess.run([sys.executable, "ai/pipeline/04_build_knowledge_graph.py", "--run-label", "kaggle_pipeline",
                    "--overwrite"],  # bản clone có sẵn file kg của v3 (git): ghi đè bằng bản vừa dựng
                   capture_output=True, text=True)
print("04_build_knowledge_graph.py: mã thoát", r.returncode)
dong = r.stdout.splitlines()
print("\n".join(dong[next((k for k, l in enumerate(dong) if l.startswith("HeteroData")), 0):])[-3500:])
sai = [l.strip() for l in dong if "] SAI:" in l]
# Kiểm tra 7 của script 04 đòi chạy thử RGCNConv trên GPU; máy CPU chỉ trượt đúng điều kiện "thiết bị = cuda" (đầu ra đã
# ghi đủ, đọc lại khớp từng tensor). Chấp nhận trường hợp này, các file vẫn được so với bản v3 ở dưới.
chi_vi_cpu = (len(sai) == 1 and sai[0].startswith("[7] SAI") and "khớp từng tensor: True" in sai[0]
              and "trên cpu" in sai[0])
if r.returncode != 0:
    print("Kiểm tra trượt:", sai, "| chỉ vì máy không có GPU:", chi_vi_cpu)
assert r.returncode == 0 or chi_vi_cpu, r.stderr[-3000:]
kiem_v3("kg/kg_node_index.json", "kg/kg_stats.json", *[f"kg/kg_edges_{x}.csv" for x in (
    "interacted_with", "compatible_with", "crops_sensor", "requires_adapter", "has_spec_mount",
    "has_spec_sensor_format", "has_spec_focal_range", "has_spec_aperture_class", "suitable_for")])

# %%
G = torch.load(DATA / "kg/kg_hetero.pt", weights_only=False)
G_ref = torch.load(tim("ref_kg_hetero.pt"), weights_only=False)
print("kg_hetero.pt trùng bản v3 (mọi loại cạnh, mọi tensor nút):",
      all(torch.equal(G[et].edge_index, G_ref[et].edge_index) for et in G_ref.edge_types)
      and all(torch.equal(G[nt].x, G_ref[nt].x) for nt in G_ref.node_types if "x" in G_ref[nt]))
print(f"G: {sum(G[nt].num_nodes for nt in G.node_types):,} nút, {sum(G[et].num_edges for et in G.edge_types):,} cạnh "
      f"(cả chiều ngược), {len(G.edge_types)} loại cạnh")
print("  nút:", {nt: G[nt].num_nodes for nt in G.node_types})
print("  cạnh xuôi:", {f"{et[1]}→{et[2]}": G[et].num_edges for et in G.edge_types if not et[1].startswith("rev_")})
# Dựng lại tay: cạnh interacted_with = đúng các cặp của R_train; compatible_with ∪ crops_sensor = đúng các ô M = 1
ei = G["user", "interacted_with", "item"].edge_index
assert set(zip(ei[0].tolist(), ei[1].tolist())) == {(u, i) for u, its in R_train.items() for i in its}
m1 = set()
for rel in ("compatible_with", "crops_sensor"):
    e_ = G["item", rel, "item"].edge_index
    m1 |= set(zip(e_[0].tolist(), e_[1].tolist()))
thanM = {k: item_to_id[a] for a, k in b_idx.items()}; ongM = {k: item_to_id[a] for a, k in l_idx.items()}
assert m1 == {(thanM[r_], ongM[c_]) for r_, c_ in zip(*M_sp.nonzero())}
print("Kiểm tay: interacted_with = R_train (460.193 cặp) ĐÚNG; compatible_with ∪ crops_sensor = ô M = 1 ĐÚNG")

# %%
import cakg_model as CK
H = CK.build_h()
print(f"H: {H.n_nodes:,} nút ({len(H.item_loc):,} sản phẩm, {len(H.node_names['mount'])} ngàm, "
      f"{len(H.node_names['sensor_format'])} khổ, {len(H.node_names['usecase'])} mục đích), {H.ei.size(1):,} cạnh, "
      f"{len(H.rel_names)} quan hệ (chương 2: 1.822 nút, 1.788 sản phẩm, 186.338 cạnh, 14 quan hệ)")
print("  cạnh xuôi của H:", H.counts)
ke = {x: pd.read_csv(DATA / f"kg/kg_edges_{x}.csv") for x in ("interacted_with", "has_spec_mount",
      "has_spec_sensor_format", "compatible_with", "crops_sensor", "requires_adapter")}
print("\nNgười 409 trong G:")
print("  409 —interacted_with→", ke["interacted_with"].query("uid == @U409").iid.tolist(), "(chỉ các món train)")
for x, cot in (("has_spec_mount", "mount"), ("has_spec_sensor_format", "sensor_format")):
    print(f"  D3100 —{x}→", ke[x].query("iid == @D3100")[cot].tolist())
for x in ("compatible_with", "crops_sensor", "requires_adapter"):
    print(f"  D3100 —{x}→ {len(ke[x].query('body_iid == @D3100')):,} ống")
print("  D3100 trong H: nút cục bộ", H.item_loc[D3100])
assert H.n_nodes == 1822 and H.ei.size(1) == 186_338 and D3100 in H.item_loc   # H -> M6

# %% [markdown]
# ## M5. Kênh hành vi – LightGCN
#
# | | |
# |---|---|
# | Mục tiêu | Học vector hành vi cho mọi người dùng và sản phẩm từ ai đánh giá cái gì |
# | Đầu vào | R_train trong **Tập tương tác** (M1), dựng thành đồ thị hai phía người–sản phẩm |
# | Xử lý | Ma trận kề chuẩn hóa Â (mỗi cạnh u–i có trọng số 1/√(|N_u||N_i|)); lan truyền 3 lớp (2.3); lấy trung bình 4 lớp (2.4); điểm hành vi ŷ^e = e_uᵀe_i |
# | Đầu ra | **Vector hành vi** e_u (67.661 × 64), e_i (27.940 × 64) |
# | Đưa cho | M7 (hợp nhất), M8 (huấn luyện), M11 (chọn b* theo (2.19) cho hệ thống cuối) |
# | Chương 2 | Mục 2.2.2, công thức (2.3), (2.4) |
#
# Ví dụ tay (chương 2): u1–A, u1–B, u2–B, u2–C; một lớp: tin tới u1 = 0,5/√(2·1) − 0,5/√(2·2) = 0,10355; vector cuối
# của u1 = (1 + 0,10355)/2 = 0,55178. Ô dưới chạy đúng công thức đó trên đồ thị thật. Ở M5–M7, tham số là **giá trị
# khởi tạo** (seed 1); tham số đã học nạp ở M8.

# %%
import common_05 as C, eval_05 as E, train_05 as T, eval_cakg as EC
L05B = importlib.import_module("05b_lightgcn_train")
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
print(f"Â: {N_U + N_I:,} nút, {A_hat._nnz():,} phần tử khác 0 (= 2 × 460.193). Ví dụ cạnh 409–D3100: "
      f"1/√({int(bac[U409])}·{int(bac[N_U + D3100])}) = {dis[U409] * dis[N_U + D3100]:.5f}")

def lan_truyen_lightgcn(A_hat, E0, n_lop=3):
    """(2.3): e^(l+1) = Â e^(l)  (tổng tin từ hàng xóm, chia √(|N_u||N_i|));  (2.4): e = trung bình các lớp 0..n_lop."""
    tong, Ek = E0, E0
    for _ in range(n_lop):
        Ek = torch.sparse.mm(A_hat, Ek)
        tong = tong + Ek
    return tong / (n_lop + 1)

# %%
torch.manual_seed(1)
lg0 = L05B.LightGCN(N_U, N_I, 64, 3, A_hat, 1e-3).to(DEV)          # e^(0): Xavier, seed 1
with torch.no_grad():
    E_cuoi = lan_truyen_lightgcn(A_hat, torch.cat([lg0.user_emb.weight, lg0.item_emb.weight]))
    eU0, eI0 = E_cuoi[:N_U], E_cuoi[N_U:]
    eU_ref, eI_ref = lg0.propagate()
print("Lan truyền viết trong ô trùng lớp LightGCN của repo:",
      torch.allclose(eU0, eU_ref, atol=1e-6) and torch.allclose(eI0, eI_ref, atol=1e-6))
print(f"Đầu ra M5: e_u {tuple(eU0.shape)}, e_i {tuple(eI0.shape)}")
mon = {"D3100 (train)": D3100, "val": R_val[U409], "test": R_test[U409]}
print("Người 409 (khởi tạo): e_409[:5] =", np.round(eU0[U409, :5].cpu().numpy(), 5))
for k, i in mon.items():
    print(f"  ŷ^e(409, {k:<13} iid {i:>5}) = e_409ᵀe_i = {float(eU0[U409] @ eI0[i]):+.6f}")
assert eU0.shape == (N_U, 64) and eI0.shape == (N_I, 64)            # e -> M7

# %% [markdown]
# ## M6. Kênh phần cứng – RGAT
#
# | | |
# |---|---|
# | Mục tiêu | Học vector "phần cứng" cho thân, ống từ quan hệ kỹ thuật, và cho người dùng từ các thân họ có |
# | Đầu vào | H trong **Đồ thị tri thức** (M4): 1.822 nút, 186.338 cạnh, 14 quan hệ; tập thân B_u của mỗi người lấy từ R_train (M1) |
# | Xử lý | 2 lớp RGAT: với mỗi quan hệ r, g = W^(r)h; hệ số chú ý thô = LeakyReLU(w1ᵀg_v + w2ᵀg_w) (2.7); softmax **trong từng quan hệ**, cộng tin mọi quan hệ + phần tự giữ W0 h (2.8); ReLU sau lớp 1. Vector người dùng h_u = trung bình h_b của các thân người đó có trong train và có nút trong H (2.9) |
# | Đầu ra | **Vector phần cứng** h_b, h_l (vector của 1.822 nút H, mỗi vector 64 chiều), h_u (10.359 người có thân trong H) |
# | Đưa cho | M7 (hợp nhất), M8 (L_comp dùng h_b, h_l), M11 (phân rã đóng góp từng thân (2.18)) |
# | Chương 2 | Mục 2.3.3, công thức (2.7), (2.8), (2.9) |

# %%
CKT = importlib.import_module("06_cakg_train")
cfg_ck = json.loads(tim("ckpt_cakg_s1_config.json").read_text())["cfg"]
print("Cấu hình CaKG-Rec đợt chính:", {k: cfg_ck[k] for k in ("variant", "lam1", "l2", "tau", "rgat_layers", "dim")})
torch.manual_seed(1)
ck0 = CKT.build_cakg(cfg_ck, train)                                 # khởi tạo seed 1 (chưa học)
R = len(H.rel_names)

def rgat_lop(h, ei, et, W, w1, w2, o):
    src, dst = ei[0], ei[1]
    G_ = torch.einsum("nf,rfo->rno", h, W)                           # (2.7) g_v^(r) = W^(r) h_v, mọi nút, mọi quan hệ
    a_tho = F.leaky_relu((G_ * w1[:, None]).sum(-1)[et, dst] + (G_ * w2[:, None]).sum(-1)[et, src], 0.2)   # (2.7)
    nhom = dst * R + et                                              # softmax trong từng (nút nhận, quan hệ) (2.8)
    a_max = torch.full((h.size(0) * R,), -1e30, device=h.device).scatter_reduce(0, nhom, a_tho, "amax")
    ex = torch.exp(a_tho - a_max[nhom])
    alpha = ex / torch.zeros_like(a_max).index_add(0, nhom, ex)[nhom]
    out = torch.zeros(h.size(0), G_.size(-1), device=h.device).index_add(0, dst, alpha[:, None] * G_[et, src])
    return out + o, alpha                                            # Σ_r Σ_w α g_w + o

def rgat(enc, ei, et):
    h = enc.x
    for k, (conv, W0) in enumerate(zip(enc.convs, enc.roots)):
        out, alpha = rgat_lop(h, ei, et, conv.weight, conv.q, conv.k, conv.bias)
        h = out + W0(h)                                              # + phần tự giữ W0 h_v (2.8)
        if k == 0:
            h = F.relu(h)                                            # act_1 = ReLU, act_2 = đồng nhất
    return h, alpha

# %%
with torch.no_grad():
    h0, alpha0 = rgat(ck0.enc, ck0.ei, ck0.et)
    h_ref, _ = ck0.enc(ck0.ei, ck0.et)
print("RGAT viết trong ô trùng HwEncoder của repo:", torch.allclose(h0, h_ref, atol=1e-5),
      f"(lệch lớn nhất {float((h0 - h_ref).abs().max()):.2e})")
# (2.9) h_u = trung bình h_b trên B_u^H (thân trong train có nút trong H)
item_type = C.load_item_type()
B_uH = {u: sorted(i for i in its if item_type[i] == 0 and i in H.item_loc) for u, its in train.items()}
B_uH = {u: bs for u, bs in B_uH.items() if bs}
with torch.no_grad():
    hU0 = torch.stack([h0[[H.item_loc[b] for b in B_uH[u]]].mean(0) for u in sorted(B_uH)])
    _, hU_ref, _ = ck0.hardware()
print(f"Người có h_u: {len(B_uH):,} (chương 2: 10.359) | h_u viết trong ô trùng repo:",
      torch.allclose(hU0, hU_ref[sorted(B_uH)], atol=1e-5))
print(f"Đầu ra M6: h {tuple(h0.shape)} (thân, ống, ngàm, khổ, mục đích), h_u {tuple(hU0.shape)}")
print(f"Người 409: B_u^H = {B_uH[U409]} (D3100) -> h_409 = h_D3100, h_409[:5] =",
      np.round(h0[H.item_loc[D3100], :5].cpu().numpy(), 5))
assert len(B_uH) == int(ck0.has_hu.sum()) and B_uH[U409] == [D3100]            # h -> M7

# %% [markdown]
# ## M7. Hợp nhất hai kênh
#
# | | |
# |---|---|
# | Mục tiêu | Cho mỗi người, mỗi sản phẩm tự quyết dựa bao nhiêu vào hành vi, bao nhiêu vào phần cứng |
# | Đầu vào | **Vector hành vi** (M5), **Vector phần cứng** (M6) |
# | Xử lý | Cổng chú ý: ω = w_aᵀ tanh(W_a x + o_a) cho mỗi kênh, β = softmax(ω_e, ω_h) (2.10), tham số riêng phía người / phía sản phẩm. Điểm (2.11) biến thể A: nếu u có h_u **và** i là ống có nút trong H thì ŷ = β_{u,e}β_{i,e}e_uᵀe_i + β_{u,h}β_{i,h}h_uᵀh_i; còn lại ŷ = e_uᵀe_i |
# | Đầu ra | **Điểm dự đoán** ŷ_ui |
# | Đưa cho | M8 (hàm mất mát), M9 (xếp hạng) |
# | Chương 2 | Mục 2.4.1, công thức (2.10), (2.11) |

# %%
def trong_so_kenh(gop, e, h, co_h):
    """(2.10): β_e, β_h; phía thiếu h thì β = (1; 0)."""
    w_e = gop.q(torch.tanh(gop.W(e)))
    w_h = torch.where(co_h[:, None], gop.q(torch.tanh(gop.W(h))), torch.tensor(-float("inf"), device=e.device))
    return torch.softmax(torch.cat([w_e, w_h], 1), 1)

def diem_cakg(m, u, its, eU, eI, h, hU_all):
    """(2.11) biến thể A cho người u và danh sách sản phẩm its."""
    its = torch.as_tensor(its, device=eU.device)
    bu = trong_so_kenh(m.fu, eU[[u]], hU_all[[u]], m.has_hu[[u]])[0]
    loc = m.item_loc[its].clamp(min=0)
    bi = trong_so_kenh(m.fi, eI[its], h[loc], m.has_hi[its])
    hanh_vi, phan_cung = eI[its] @ eU[u], h[loc] @ hU_all[u]
    cong_mo = m.has_hu[u] & m.gate_i[its]                       # cổng: u có h_u và i là ống có nút trong H
    gop = bu[0] * bi[:, 0] * hanh_vi + bu[1] * bi[:, 1] * phan_cung
    return torch.where(cong_mo, gop, hanh_vi), bu, bi, cong_mo

with torch.no_grad():
    eUc, eIc = ck0.behaviour(); h_, hU_, _ = ck0.hardware()
    ong_lap = sorted(ke["compatible_with"].query("body_iid == @D3100").lens_iid)[:2]
    its = [D3100, R_val[U409], R_test[U409]] + ong_lap
    s, bu, bi, cong = diem_cakg(ck0, U409, its, eUc, eIc, h_, hU_)
    s_ref = ck0.make_scorer(ck0.components(), ck0.hidx)(torch.tensor([U409], device=DEV))[0, its]
print("Điểm (2.11) viết trong ô trùng bộ chấm của repo:", torch.allclose(s, s_ref, atol=1e-6))
print(f"Người 409 (khởi tạo): β_409 = (hành vi {float(bu[0]):.4f}; phần cứng {float(bu[1]):.4f})")
for k, i in enumerate(its):
    print(f"  iid {i:>5} {A_by_iid[i]['item_type']:<8} cổng {'mở ' if bool(cong[k]) else 'đóng'} | "
          f"β_i = ({float(bi[k, 0]):.3f}; {float(bi[k, 1]):.3f}) | ŷ = {float(s[k]):+.6f}")
assert s.shape == (len(its),)                                         # ŷ -> M8, M9

# %% [markdown]
# ## M8. Huấn luyện có ràng buộc
#
# | | |
# |---|---|
# | Mục tiêu | Học tham số của M5–M7 sao cho sản phẩm người dùng đã đánh giá được chấm cao hơn sản phẩm ngẫu nhiên, đồng thời vector thân nằm gần vector ống lắp được |
# | Đầu vào | **Điểm dự đoán** (M7); bộ ba (u, món đã tương tác, món chưa) lấy từ R_train (M1); **Ma trận tương thích** (M3, cho L_comp); R_val (M1, cho dừng sớm) |
# | Xử lý | L = L_BPR + λ1·L_comp + λ2·(chuẩn hóa) (2.5, 2.12–2.14). L_BPR: với mỗi cặp (u, i) trong train lấy một sản phẩm âm j, phạt −ln σ(ŷ_ui − ŷ_uj). L_comp (InfoNCE): với mỗi ô M = 1 (72.720 cặp), kéo h_b gần h_l, đẩy xa mọi ống l⁻ có M = 0 và X = 0 của cùng thân; ô X = 1 không bị đẩy. λ1 = 0,1, λ2 = 10⁻³, τ = 0,2, Adam lr 10⁻³, lô 2.048 (nhóm chốt ở đợt chính). Dừng sớm theo NDCG@20 trên R_val, chấm mỗi 10 epoch, dừng sau 5 lần không tăng |
# | Đầu ra | Mô hình CaKG-Rec đã học. Notebook nạp thêm **LightGCN đối chứng** (huấn luyện độc lập, xem E3), vì hệ thống web hiện dùng mô hình này |
# | Đưa cho | Khối thực nghiệm E1–E8; mô hình được chọn ở E8 vào **Gói mô hình** cho Recommendation Service (M9–M11) |
# | Chương 2 | Mục 2.4.2, công thức (2.5), (2.12)–(2.14) |
#
# **Vòng lặp huấn luyện:** tính L → lan truyền ngược (gradient) → Adam cập nhật tham số của M5, M6, M7 → epoch tiếp theo;
# mỗi 10 epoch chấm NDCG@20 trên R_val, 5 lần liền không tăng thì dừng và giữ checkpoint tốt nhất. Hàm
# `huan_luyen_vai_epoch` bên dưới là đúng vòng này (như `train_05.run`), chỉ chạy vài epoch đầu, chưa chấm val.
#
# **Trong notebook này:** chạy huấn luyện thật **2 epoch** (máy CPU của Kaggle; 5 epoch nếu có GPU) từ đúng khởi tạo
# seed 1 (cùng thứ tự âm mẫu với đợt chính) để thấy loss giảm, so với loss các epoch đầu ghi trong `result.json` của đợt
# chính (đợt chính chạy trên GPU nên loss lệch nhau ở chữ số thập phân cuối là bình thường). Sau đó **nạp mô hình đã huấn luyện
# ở đợt chính, file `ckpt_cakg_s1_best.pt`** (gốc `results/v3/s1_20261106/cakg_v2A_lam1-1e-01_s1/best.pt`) **và
# `ckpt_lightgcn_s1_best.pt`** (gốc `results/v3/s1_20261106/lightgcn_l2-1e-03_s1/best.pt`), là checkpoint seed 1 có
# NDCG@20 val tốt nhất. Không chạy lại đủ 5 seed ở đây (mỗi lần chạy đủ mất vài giờ).
#
# Ví dụ L_comp: thân D3100 (Nikon F, APS-C), một ống Nikon DX lắp được (M = 1) và một ống Canon EF không lắp được
# (M = 0, X = 0). Nếu cos(h_D3100, h_DX) = 0,5 và cos(h_D3100, h_EF) = 0,1 thì s = 2,5 và 0,5, phần phạt của cặp này
# = −ln(e^2,5 / (e^2,5 + e^0,5)) = 0,127; nếu ống EF lại gần hơn (cos 0,6, s = 3) thì phạt tăng lên 0,974.

# %%
def l_comp_o(h, M, X, bl, ll, tau):
    """(2.12)–(2.13): s(b, l) = cos(h_b, h_l)/τ; mỗi cặp dương (b, l⁺): −ln e^{s(b,l⁺)} / (e^{s(b,l⁺)} + Σ_{l⁻} e^{s(b,l⁻)}),
    l⁻ = ống có M = 0 và X = 0 của cùng thân b; lấy trung bình trên mọi cặp dương."""
    s = F.normalize(h[bl], dim=1) @ F.normalize(h[ll], dim=1).T / tau      # 537 × 1033
    am = ~M & ~X
    log_tong_am = torch.logsumexp(s.masked_fill(~am, -float("inf")), dim=1)   # log Σ_{l⁻} e^{s(b,l⁻)}, theo thân
    hang, cot = M.nonzero(as_tuple=True)
    s_duong = s[hang, cot]
    return (torch.logaddexp(s_duong, log_tong_am[hang]) - s_duong).mean()

def mat_mat_cakg(m, u, i, j):
    """(2.14): L = L_BPR (2.5) + λ1 L_comp + λ2 · ½(‖e_u⁰‖² + ‖e_i⁰‖² + ‖e_j⁰‖²)/|lô|."""
    eU, eI = m.behaviour(); h, hU, _ = m.hardware()
    def diem(uu, ii):                                                       # (2.11) theo cặp
        zu, _ = m.fu(eU[uu], hU[uu], m.has_hu[uu]); zi, _ = m.fi(eI[ii], h[m.item_loc[ii].clamp(min=0)], m.has_hi[ii])
        return torch.where(m.has_hu[uu] & m.gate_i[ii], (zu * zi).sum(-1), (eU[uu] * eI[ii]).sum(-1))
    bpr = F.softplus(-(diem(u, i) - diem(u, j))).mean()                     # −ln σ(ŷ_ui − ŷ_uj)
    lc = l_comp_o(h, m.M, m.U, m.bl, m.ll, m.tau)
    reg = 0.5 * (m.user_emb(u).pow(2).sum() + m.item_emb(i).pow(2).sum() + m.item_emb(j).pow(2).sum()) / len(u)
    return bpr + m.lam1 * lc + m.l2 * reg, bpr, lc

M_t = torch.as_tensor(M_sp.toarray().astype(bool)); X_t = torch.as_tensor(X_sp.toarray().astype(bool))
assert torch.equal(ck0.M.cpu(), M_t) and torch.equal(ck0.U.cpu(), X_t)       # M, X của M3 = đúng M, X mô hình dùng
uu = torch.as_tensor(pu[:2048], device=DEV); ii = torch.as_tensor(pi_[:2048], device=DEV)
jj = torch.as_tensor(T.NegSampler(pu, pi_, N_I).sample(pu[:2048], np.random.default_rng(0)), device=DEV)
with torch.no_grad():
    L_o, bpr_o, lc_o = mat_mat_cakg(ck0, uu, ii, jj)
    L_ref = ck0.loss(uu, ii, jj); ck0.epoch_stats()
    lc_ref = CK.l_comp(ck0.hardware()[0], ck0.M, ck0.U, ck0.bl, ck0.ll, ck0.tau)
print(f"Khởi tạo, một lô 2.048 cặp: L_BPR = {float(bpr_o):.5f}, L_comp = {float(lc_o):.5f}, L = {float(L_o):.5f}")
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
        tong, nb = 0.0, 0
        for s in range(0, len(pu), cfg["batch"]):
            idx = perm[s:s + cfg["batch"]]
            opt.zero_grad(set_to_none=True)
            loss = m.loss(pu_t[idx], pi_t[idx], neg[idx])
            loss.backward(); opt.step()
            tong += float(loss); nb += 1
        dong = {"epoch": ep, "loss (notebook)": tong / nb, "loss (đợt chính)": lich_su_dot_chinh[ep - 1]["loss"]}
        if hasattr(m, "epoch_stats"):
            dong |= {f"{k} (notebook)": v for k, v in m.epoch_stats().items()}
            dong |= {f"{k} (đợt chính)": lich_su_dot_chinh[ep - 1][k] for k in ("bpr", "l_comp")}
        bang.append(dong | {"giây": round(time.time() - t, 1)})
    m.eval()
    return pd.DataFrame(bang)

cfg_lg = json.loads(tim("ckpt_lightgcn_s1_config.json").read_text())["cfg"]
ls_lg = json.loads(tim("ckpt_lightgcn_s1_result.json").read_text())["history"]
ls_ck = json.loads(tim("ckpt_cakg_s1_result.json").read_text())["history"]
N_EPOCH = 5 if DEV.type == "cuda" else 2                # CPU: 2 epoch, đủ thấy loss giảm
bang_lg = huan_luyen_vai_epoch(lg0, cfg_lg, N_EPOCH, ls_lg)
print(f"LightGCN, seed 1, {N_EPOCH} epoch đầu:\n" + bang_lg.to_string(index=False, float_format="%.5f"))
bang_ck = huan_luyen_vai_epoch(ck0, cfg_ck, N_EPOCH, ls_ck)
print(f"\nCaKG-Rec, seed 1, {N_EPOCH} epoch đầu:\n" + bang_ck.to_string(index=False, float_format="%.5f"))
pd.concat([bang_lg.assign(mo_hinh="LightGCN"), bang_ck.assign(mo_hinh="CaKG-Rec")]).to_csv(OUT / f"M8_loss_{N_EPOCH}_epoch.csv", index=False)
for b in (bang_lg, bang_ck):
    assert b["loss (notebook)"].iloc[-1] < b["loss (notebook)"].iloc[0], "loss không giảm"
    print("Lệch lớn nhất so với đợt chính:", f"{(b['loss (notebook)'] - b['loss (đợt chính)']).abs().max():.2e}")

# %%
CKPT = {}
for ten, sha_ghi in (("lightgcn", json.loads(tim("v3_c9lg_s1_summary.json").read_text())["best_pt_sha256"]),
                     ("cakg", json.loads(tim("v3_c9_cakg_s1_summary.json").read_text())["best_pt_sha256"])):
    p = tim(f"ckpt_{ten}_s1_best.pt")
    sha = hashlib.sha256(p.read_bytes()).hexdigest()
    d_ = torch.load(p, map_location=DEV, weights_only=False)
    CKPT[ten] = d_
    print(f"{p.name}: sha256 {sha[:16]}… {'= ' if sha == sha_ghi else '≠ '}sha256 ghi ở lần chấm test v3 | "
          + ", ".join(f"{k} {v}" for k, v in d_.items() if k != "model"))
    assert sha == sha_ghi
lg = L05B.LightGCN(N_U, N_I, cfg_lg["dim"], cfg_lg["n_layers"], A_hat, cfg_lg["l2"]).to(DEV)
lg.load_state_dict(CKPT["lightgcn"]["model"]); lg.eval()
ck = CKT.build_cakg(cfg_ck, train, log=lambda *a: None)
ck.load_state_dict(CKPT["cakg"]["model"]); ck.eval()
with torch.no_grad():
    comps = ck.components()
    eU_lg, eI_lg = lg.propagate()
bu = comps["betaU"][U409]
print(f"\nNgười 409 sau khi nạp mô hình đã học: β_409 = (hành vi {float(bu[0]):.4f}; phần cứng {float(bu[1]):.4f})")
for k, i in mon.items():
    print(f"  {k:<13} iid {i:>5}: ŷ_LightGCN = {float(eU_lg[U409] @ eI_lg[i]):+.4f} | "
          f"ŷ_CaKG = {float(ck.make_scorer(comps, ck.hidx)(torch.tensor([U409], device=DEV))[0, i]):+.4f}")
assert ck.has_hu[U409] and not lg.training and not ck.training                  # mô hình đã học -> M9

# %% [markdown]
# ---
# # GIAI ĐOẠN 2 — TƯ VẤN (online): Recommendation Service (API)
#
# Trong hệ thống, M9–M11 là một dịch vụ FastAPI (`ai/service/app.py`, `core.py`): nạp **Gói mô hình** một lần lúc khởi
# động; mỗi yêu cầu nhận mã người dùng u, tự tra lịch sử và tập thân B_u của u, trả về JSON gồm 10 gợi ý, câu giải
# thích cho các ống, ghi chú ống bị chặn. Ứng dụng chương 3 (React → Spring Boot) gọi dịch vụ này.
#
# **Trong notebook:** ba module dưới chạy dạng hàm, trên mô hình vừa nạp ở M8 (chính là mô hình đóng vào Gói mô hình
# ở E8), cho người 409 và ba người minh họa. Thứ tự ô đặt trước khối thực nghiệm (lý do ở mục lục); ô cuối E8 nạp lại
# Gói mô hình và chạy lại M9–M10 cho người 409 chỉ từ file trong gói. Người dùng mới (cold-start): chưa triển khai.
#
# ## M9. Chấm điểm và xếp hạng
#
# | | |
# |---|---|
# | Mục tiêu | Với một người dùng u, xếp mọi sản phẩm u chưa có theo điểm |
# | Đầu vào | u; mô hình trong **Gói mô hình** (trong notebook: mô hình đã nạp ở M8); lịch sử của u trong **Tập tương tác** (để loại món đã có) |
# | Xử lý | Tính ŷ_ui cho cả 27.940 sản phẩm; bỏ sản phẩm u đã có (khi chấm test bỏ cả sản phẩm val); xếp theo điểm giảm dần, hai sản phẩm cùng điểm thì xếp theo hoán vị cố định π (mục 2.5) |
# | Đầu ra | Danh sách ứng viên có điểm (điểm mọi ứng viên, thứ tự xếp hạng) |
# | Đưa cho | M10 |
# | Chương 2 | Mục 2.4.3, 2.5 (quy tắc hòa π) |
#
# Chạy thật cho người 409 và ba người khác chọn theo quy tắc cố định (uid nhỏ nhất thỏa điều kiện): một người có từ hai
# thân cùng ngàm trở lên (để thấy cách chọn b* ở M11), một người có thân nằm ngoài M (mặt nạ không chặn), một người
# không có thân. Hệ thống cuối là **LightGCN + mặt nạ** (pipeline_v4.md mục 5); CaKG-Rec chạy song song để so.

# %%
ev = E.EvalContext("test", train)
sp, ctx, than_cua = ev.split, ev.ctx, ev.bodies          # than_cua = B_u: mọi thân trong train của u
ngam = lambda b: A_by_iid[b]["mount"]
u_2than = next(u for u in sorted(than_cua) if len(than_cua[u]) >= 2 and all(b in ctx.bodies_in_m for b in than_cua[u])
               and len({ngam(b) for b in than_cua[u]}) < len(than_cua[u]))
u_ngoaiM = next(u for u in sorted(than_cua) if any(b not in ctx.bodies_in_m for b in than_cua[u]))
u_khong = next(u for u in sorted(R_test) if u not in than_cua)
NGUOI = {U409: "ví dụ xuyên suốt", u_2than: "≥ 2 thân cùng ngàm, đều trong M", u_ngoaiM: "có thân ngoài M",
         u_khong: "không có thân"}
for u, mo_ta in NGUOI.items():
    print(f"người {u:>5} ({mo_ta}): thân trong train = "
          f"{[(b, ngam(b), 'trong M' if b in ctx.bodies_in_m else 'ngoài M') for b in sorted(than_cua.get(u, []))]}")

def xep_hang(diem_u, u, k=10):
    """Bỏ sản phẩm đã có (train + val, vì chấm test), xếp theo điểm giảm dần, hòa thì theo π tăng dần."""
    d = diem_u.detach().cpu().numpy().astype(np.float64)
    ung_vien = np.setdiff1d(np.arange(N_I), list(train[u]) + [R_val[u]])
    thu_tu = ung_vien[np.lexsort((ev.pi[ung_vien], -d[ung_vien]))]
    return thu_tu[:k], d, int(np.flatnonzero(thu_tu == R_test[u])[0]) + 1

sf_ck = ck.make_scorer(comps, ck.hidx)
DIEM = {u: {"LightGCN": eU_lg[u] @ eI_lg.T, "CaKG-Rec": sf_ck(torch.tensor([u], device=DEV))[0]} for u in NGUOI}
TOP = {(u, m_): xep_hang(DIEM[u][m_], u) for u in NGUOI for m_ in ("LightGCN", "CaKG-Rec")}
sub = E.make_split("test", train, {u: R_test[u] for u in NGUOI}, val=R_val, users=sorted(NGUOI))
for m_, f in (("LightGCN", lg.score_fn()), ("CaKG-Rec", sf_ck)):
    fr_ = E.full_rank(f, sub, ev.pi, k_max=10, k_list=[10])
    assert all(np.array_equal(fr_["top"][r], TOP[(u, m_)][0]) and fr_["rank"][r] == TOP[(u, m_)][2]
               for r, u in enumerate(sub.users.tolist()))
print("Xếp hạng viết trong ô trùng eval_05.full_rank (top-10 và hạng sản phẩm test) cho cả 4 người, 2 mô hình")

# %%
def in_top(u, top, d, nhan=lambda i: ""):
    for r_, i in enumerate(top, 1):
        a = A_by_iid[int(i)]
        print(f"  {r_:>2}. iid {i:>5} {a['item_type']:<8} {a['mount'] or '-':<9} ŷ = {d[i]:+.4f} {nhan(int(i))}"
              f"| {a['title'][:52]}")

for m_ in ("LightGCN", "CaKG-Rec"):
    top, d, hang_test = TOP[(U409, m_)]
    print(f"\nNgười 409, {m_}: {N_I - len(train[U409]) - 1:,} ứng viên; sản phẩm test iid {R_test[U409]} "
          f"đứng hạng {hang_test:,}. Top-10:")
    in_top(U409, top, d)
DS_DIEM = pd.concat([pd.DataFrame({"uid": u, "mo_hinh": m_, "hang": np.arange(1, 11), "iid": TOP[(u, m_)][0],
                                    "diem": TOP[(u, m_)][1][TOP[(u, m_)][0]]})
                     for u in NGUOI for m_ in ("LightGCN", "CaKG-Rec")])
assert len(TOP[(U409, "LightGCN")][0]) == 10 and DIEM[U409]["LightGCN"].shape == (N_I,)   # điểm, thứ tự -> M10

# %% [markdown]
# ## M10. Lọc ràng buộc – mặt nạ cứng
#
# | | |
# |---|---|
# | Mục tiêu | Không bao giờ gợi ý một ống mà chắc chắn không lắp được lên bất kỳ thân nào người dùng đang có |
# | Đầu vào | Danh sách ứng viên có điểm (**M9**), B_u (thân trong train của u), **Ma trận tương thích** (M3) |
# | Xử lý | (2.15): ống l (trong M) bị chặn khi u có thân, **mọi** thân của u đều nằm trong M, và không thân nào có M_bl = 1 hoặc X_bl = 1. (2.16): ŷ'_ul = −∞ với ống bị chặn, các sản phẩm khác giữ nguyên điểm; lấy lại top-K |
# | Đầu ra | Top-K hợp lệ; danh sách ống bị chặn |
# | Đưa cho | M11 |
# | Chương 2 | Mục 2.4.3, công thức (2.15), (2.16) |
#
# Ví dụ: người 409 chỉ có thân D3100 (Nikon F). Ống Canon EF có M = 0 và X = 0 với D3100 → bị chặn. Ống Nikon DX có
# M = 1 → giữ. Một người có thêm một thân ngoài M (không đọc được ngàm) thì không ống nào bị chặn, vì không chắc ống đó
# có lắp được lên thân kia hay không.

# %%
def ong_bi_chan(u):
    """(2.15)."""
    bs = than_cua.get(u, set())
    if not bs or any(b not in ctx.bodies_in_m for b in bs):
        return set()
    lap_duoc_hoac_chua_ro = {l for (b, l) in ctx.m1 | ctx.unknown if b in bs}
    return ctx.lenses_in_m - lap_duoc_hoac_chua_ro

cot_ong, MASK = E.certain_violation_mask(ev.bodies, ctx)              # bản của repo, mọi người dùng
CHAN = {u: ong_bi_chan(u) for u in NGUOI}
assert all(CHAN[u] == set(cot_ong[MASK[u]].tolist()) for u in NGUOI)
print(f"Mặt nạ viết trong ô trùng eval_05.certain_violation_mask. Toàn tập: {int(MASK.any(1).sum()):,} người có ống bị "
      f"chặn; trung bình {MASK[MASK.any(1)].sum(1).mean():.0f} / {len(cot_ong):,} ống trong M bị chặn mỗi người đó")
TOP_MN = {}
for u, mo_ta in NGUOI.items():
    for m_ in ("LightGCN", "CaKG-Rec"):
        d2 = DIEM[u][m_].clone()
        if CHAN[u]:
            d2[torch.tensor(sorted(CHAN[u]), device=d2.device)] = -float("inf")   # (2.16) ŷ' = ŷ + 𝓜
        TOP_MN[(u, m_)] = xep_hang(d2, u)
        top0 = TOP[(u, m_)][0]
        vi_pham = [int(l) for l in top0 if C.judge_lens(int(l), than_cua.get(u, set()), ctx) is True]
        print(f"người {u:>5} ({mo_ta}), {m_:<8}: chặn {len(CHAN[u]):>5} ống | ống vi phạm trong top-10 trước mặt nạ "
              f"{vi_pham} | top-10 đổi: {sorted(set(top0) - set(TOP_MN[(u, m_)][0]))} -> "
              f"{sorted(set(TOP_MN[(u, m_)][0]) - set(top0))}")

# %%
top, d, hang_test = TOP_MN[(U409, "LightGCN")]
print(f"Người 409, hệ thống cuối (LightGCN + mặt nạ): chặn {len(CHAN[U409]):,} ống; sản phẩm test hạng {hang_test:,}.")
print(f"  Ví dụ ống bị chặn: {[(l, ngam(l)) for l in sorted(CHAN[U409])[:5]]}")
print("Top-10 sau mặt nạ (M = 1 với D3100 đánh dấu ✓):")
in_top(U409, top, d, lambda i: "✓ " if (D3100, i) in ctx.m1 else "")
lens_t, cmask_t = (torch.as_tensor(x, device=DEV) for x in (cot_ong, MASK))
f_cuoi = EC.mask_scorer(lg.score_fn(), lens_t, cmask_t)
assert np.array_equal(E.full_rank(f_cuoi, sub, ev.pi, k_max=10, k_list=[10])["top"][sorted(NGUOI).index(U409)], top)
assert not set(top.tolist()) & CHAN[U409]                               # top-10 hợp lệ -> M11

# %% [markdown]
# ## M11. Giải thích
#
# | | |
# |---|---|
# | Mục tiêu | Mỗi ống trong top-K kèm một câu nói vì sao, mọi sự kiện trong câu đều có trong đồ thị |
# | Đầu vào | Top-K hợp lệ (**M10**), B_u, **Đồ thị tri thức** (M4), **Bảng thuộc tính** (M2: ngàm, tiêu cự, khẩu độ trong câu) |
# | Xử lý | Với mỗi ống l: tập ứng viên = các thân b của u có M_bl = 1 (có đường u → b → l). Chọn b*: hệ thống cuối (LightGCN) theo (2.19) b* = argmax e_bᵀe_l; CaKG-Rec theo (2.18) b* = argmax β_{u,h}β_{l,h}h_bᵀh_l / |B_u^H|; hòa thì lấy iid nhỏ hơn. Nhãn mục đích c*: LightGCN lấy nhãn đầu của l theo thứ tự nút mục đích; CaKG-Rec lấy nhãn có hệ số chú ý lớn nhất ở lớp RGAT 2. Điền mẫu câu, rồi kiểm mọi cạnh của đường u → b* → l → c* có trong G |
# | Đầu ra | Top-K kèm câu giải thích |
# | Đưa cho | Đầu ra của dịch vụ (JSON, in ở ô cuối E8); trong notebook còn dùng ở E6 (độ phủ đường, kiểm C9) |
# | Chương 2 | Mục 2.4.4, công thức (2.17)–(2.19) |

# %%
pctx = EC.PathContext(train, ev.item_type)
co_canh = EC.h_edge_checker(H)
THU_TU_MD = list(H.node_names["usecase"])
X9 = importlib.import_module("09_explain_lightgcn")
eI_cpu, c_cpu = eI_lg.cpu(), {k: comps[k].cpu() for k in ("h", "betaU", "betaI")}

def chon_b_sao_lg(u, l):
    """(2.19): b* = argmax_{b ∈ B_u, M_bl = 1} e_bᵀe_l (vector hành vi của LightGCN); hòa: iid nhỏ hơn."""
    ung_vien = sorted(b for b in than_cua.get(u, ()) if (b, l) in pctx.rho)
    diem = {b: float(eI_cpu[b] @ eI_cpu[l]) for b in ung_vien}
    return (min(ung_vien, key=lambda b: (-diem[b], b)) if ung_vien else None), diem

def chon_b_sao_cakg(u, l, B_uH):
    """(2.18): c_u(b, l) = β_{u,h} β_{l,h} h_bᵀh_l / |B_u^H|, b ∈ B_u^H có M_bl = 1; hòa: iid nhỏ hơn."""
    h, bU, bI = c_cpu["h"], c_cpu["betaU"], c_cpu["betaI"]
    ung_vien = [b for b in B_uH.get(u, []) if (b, l) in pctx.rho]
    c = {b: float(bU[u, 1]) * float(bI[l, 1]) * float(h[H.item_loc[b]] @ h[H.item_loc[l]]) / len(B_uH[u])
         for b in ung_vien}
    return (min(ung_vien, key=lambda b: (-c[b], b)) if ung_vien else None), c

xp_lg = X9.LGExplainer(eI_cpu, than_cua, pctx, THU_TU_MD)
xp_ck = EC.Explainer(comps, H, B_uH, pctx)
CAU = []
for u in NGUOI:
    for l in TOP_MN[(u, "LightGCN")][0].tolist():
        b_sao, diem_b = chon_b_sao_lg(u, l)
        if b_sao is None:
            continue
        ex = xp_lg.explain(u, l)
        c_sao = min(pctx.suit[l], key=THU_TU_MD.index) if pctx.suit.get(l) else None
        assert ex["b_star"] == b_sao and ex["c_star"] == c_sao             # trùng 09_explain_lightgcn.LGExplainer
        cau = EC.sentence(ex, pctx)
        loi = EC.verify_explanation(ex, cau, pctx, co_canh)
        CAU.append({"uid": u, "lens": l, "b_star": b_sao, "rho": ex["rho"], "c_star": c_sao, "diem_b": diem_b,
                    "loi": loi, "cau": cau})
print(f"Câu cho top-10 sau mặt nạ của 4 người (LightGCN): {len(CAU)} câu, lỗi sự kiện {sum(len(c['loi']) for c in CAU)}")

# %%
print("Người 409 — top-10 của hệ thống cuối kèm câu giải thích:")
for c in [c for c in CAU if c["uid"] == U409]:
    print(f"  ống {c['lens']}: b* = {c['b_star']} ({c['rho']}), c* = {c['c_star']}, lỗi {c['loi']}\n    «{c['cau']}»")
khong_cau = [l for l in TOP_MN[(U409, 'LightGCN')][0].tolist() if l not in {c['lens'] for c in CAU if c['uid'] == U409}]
print(f"  Không có câu (không phải ống, hoặc không thân nào của 409 có M = 1 với nó): {khong_cau}")
nhieu = sorted(u for u in than_cua if len(than_cua[u]) >= 2)        # tìm ví dụ có ≥ 2 thân ứng viên
top_nhieu = E.full_rank(f_cuoi, E.make_split("test", train, {u: R_test[u] for u in nhieu}, val=R_val, users=nhieu),
                        ev.pi, k_max=10, k_list=[10])["top"]
vd = [(u, l) for u, hang in zip(nhieu, top_nhieu.tolist()) for l in hang if len(chon_b_sao_lg(u, l)[1]) >= 2][:3]
print("\nVí dụ ống có ≥ 2 thân ứng viên (người có ≥ 2 thân, top-10 sau mặt nạ) — b* theo (2.19) và theo (2.18):")
for u, l in vd:
    b_lg, d_lg = chon_b_sao_lg(u, l)
    b_ck, c_ck = chon_b_sao_cakg(u, l, B_uH)
    ex_ck = xp_ck.explain(u, l)
    assert xp_lg.explain(u, l)["b_star"] == b_lg and (ex_ck is None or ex_ck["b_star"] == b_ck)
    print(f"  người {u}, ống {l}: e_bᵀe_l = { {b: round(v, 4) for b, v in d_lg.items()} } -> b* = {b_lg} | "
          f"CaKG c_u(b,l) = { {b: round(v, 5) for b, v in c_ck.items()} } -> b* = {b_ck}")
    print(f"    «{EC.sentence(xp_lg.explain(u, l), pctx)}»")
pd.DataFrame(CAU).drop(columns="diem_b").to_csv(OUT / "M11_cau_giai_thich_4_nguoi.csv", index=False)
DS_DIEM.to_csv(OUT / "M9_top10_4_nguoi.csv", index=False)
assert sum(len(c["loi"]) for c in CAU) == 0 and any(c["uid"] == U409 for c in CAU)   # top-K kèm câu -> E6

# %% [markdown]
# ---
# # KHỐI THỰC NGHIỆM VÀ CHỌN MÔ HÌNH (cuối giai đoạn 1, offline)
#
# Trong pipeline, khối này đứng cuối giai đoạn 1 và xuất **Gói mô hình** (E8) cho giai đoạn 2. Trong notebook khối
# chạy sau M11 (lý do ở mục lục). "LightGCN" trong các bảng dưới là **LightGCN đối chứng** của E3.
#
# ## E1–E2. Độ chính xác và ràng buộc (chạy thật, seed 1, tập kiểm tra)
#
# | | |
# |---|---|
# | E1 | Recall@K, NDCG@K trên R_test, xếp hạng toàn bộ 27.940 sản phẩm, 67.661 người dùng (mục 2.5) |
# | E2 | CVR_strict@10 trước mặt nạ (tỉ lệ ống phán được trong top-10 của người có thân mà không lắp được trên thân nào); Recall@10 khi xếp hạng chỉ trong ống, nhóm "lắp được" (762 người) và "không lắp được" (282 người) |
# | Đầu vào | Mô hình đã nạp ở **M8**, quy trình M9–M10 cho mọi người dùng (hàm `eval_05.evaluate`) |
# | Cách chấm | `eval_05.evaluate` chấm theo lô 1.024 người một lần (ma trận điểm mỗi lô 1.024 × 27.940), không dựng ma trận điểm của cả 67.661 người, nên chạy được trên CPU mà không tràn RAM |
# | So với | (a) `result.json` seed 1 của lần chấm test v3 (`v3_b1_test_lightgcn_s1_result.json`, `v3_b6_test_cakg_s1_result.json`): phải trùng; (b) Bảng 2.7, 2.8 chương 2: là **trung bình 5 seed**, nên seed 1 lệch một chút là bình thường |

# %%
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
CH2 = {  # Bảng 2.7, 2.8 chương 2 (trung bình 5 seed, làm tròn 4 chữ số)
    ("LightGCN", "truoc_mat_na"): [0.0449, 0.0249, 0.0656, 0.0301, 0.1314, 0.3144, 0.0454],
    ("LightGCN", "mat_na_qd49"): [0.0449, 0.0249, 0.0656, 0.0301, 0.0, 0.3312, 0.0],
    ("CaKG-Rec", "truoc_mat_na"): [0.0449, 0.0248, 0.0657, 0.0300, 0.1167, 0.3215, 0.0397],
    ("CaKG-Rec", "mat_na_qd49"): [0.0449, 0.0248, 0.0657, 0.0301, 0.0, 0.3360, 0.0]}

def lay(r):
    f_, sc = r["full"], r["scenario"]
    return [f_["recall@10"], f_["ndcg@10"], f_["recall@20"], f_["ndcg@20"], r["cvr"]["cvr@10"],
            sc["lap_duoc"]["lens_only"]["recall@10"], sc["khong_lap_duoc"]["lens_only"]["recall@10"]]

dong = []
for (ten, nhanh), r in KQ.items():
    for cs, nb, s1, c2 in zip(CHI_SO, lay(r), lay(REF_S1[ten][nhanh]), CH2[(ten, nhanh)]):
        dong.append({"mô hình": ten, "nhánh": nhanh, "chỉ số": cs, "notebook": round(nb, 6), "v3 seed 1": round(s1, 6),
                     "so seed 1": "KHỚP" if abs(nb - s1) < 1e-6 else f"LỆCH {nb - s1:+.6f}", "chương 2 (TB 5 seed)": c2,
                     "so chương 2": "KHỚP (làm tròn 4 số)" if round(nb, 4) == c2 else f"lệch {nb - c2:+.4f}"})
E12 = pd.DataFrame(dong)
E12.to_csv(OUT / "E1_E2_so_chuong_2.csv", index=False)
pd.set_option("display.width", 250)
print(E12.to_string(index=False))

# %%
print("Số người dùng chấm:", KQ[("LightGCN", "truoc_mat_na")]["n_users"],
      "| người có thân (mẫu số CVR):", KQ[("LightGCN", "truoc_mat_na")]["cvr"]["cvr_n_users_with_body"])
for ten in ("LightGCN", "CaKG-Rec"):
    c = KQ[(ten, "truoc_mat_na")]["cvr"]
    print(f"{ten}: trước mặt nạ, top-10 có {c['cvr_n_violations@10']:,} ống vi phạm / {c['cvr_n_lenses@10']:,} ống phán "
          f"được -> CVR@10 = {c['cvr@10']:.4f}; sau mặt nạ: {KQ[(ten, 'mat_na_qd49')]['cvr']['cvr_n_violations@10']} vi phạm")
n_khop = (E12["so seed 1"] == "KHỚP").sum()
print(f"\nTóm tắt: {n_khop}/{len(E12)} số trùng result.json seed 1 v3; "
      f"{(E12['so chương 2'].str.startswith('KHỚP')).sum()}/{len(E12)} số trùng chương 2 khi làm tròn 4 chữ số")

# %% [markdown]
# ## E3. Mô hình đối chứng (đọc bảng kết quả có sẵn)
#
# Mỗi mô hình đối chứng huấn luyện **độc lập** trên cùng Tập tương tác. **LightGCN đối chứng** là một mô hình riêng
# (`05b_lightgcn_train.py`), không phải kênh M5 bên trong CaKG-Rec; hệ thống web hiện dùng mô hình này.
#
# Không chạy lại 9 mô hình × 5 seed ở đây (mỗi mô hình vài giờ). Bảng dưới đọc từ:
# - `v3_c_val_test_5seed.csv` (gốc `phan_tich/v3_bang_hinh/c_val_test_5seed_20261112_035507.csv`): LightGCN, CaKG-Rec,
#   KGAT, R-GCN, hai ablation, ItemKNN, Popularity, Popularity-MountAware;
# - `v3_tb_tong_hop_baseline.json` (gốc `results/v3/tong_hop_baseline_20261112/summary_test_20261112_221233.json`,
#   nhánh `nam/v3-test-crc`): BPR (RecBole), BPR-MF, UltraGCN, SimGCL, KGIN.

# %%
bang_c = pd.read_csv(tim("v3_c_val_test_5seed.csv"), encoding="utf-8-sig")
tb = json.loads(tim("v3_tb_tong_hop_baseline.json").read_text())
TEN_TB = {"recbole_bpr": "BPR (RecBole)", "bprmf": "BPR-MF", "ultragcn": "UltraGCN", "simgcl": "SimGCL", "kgin": "KGIN"}
dong = []
for _, r in bang_c.iterrows():
    dong.append({"mô hình": r.mo_hinh, "seed": r.so_seed_test, "nguồn": "v3_c_val_test_5seed.csv",
                 **{k: f"{r[f'test_{m}_mean']:.4f} ± {r[f'test_{m}_sd']:.4f}" if r.so_seed_test > 1 else
                    f"{r[f'test_{m}_mean']:.4f}" for k, m in (("R@10", "recall@10"), ("N@10", "ndcg@10"),
                                                             ("R@20", "recall@20"), ("N@20", "ndcg@20"), ("CVR@10", "cvr@10"))}})
for k, ten in TEN_TB.items():
    t_ = tb["tables"][f"{k}|truoc_mat_na"]
    g = lambda nhom, m: f"{t_[nhom][m]['mean']:.4f} ± {t_[nhom][m]['sd']:.4f}"
    dong.append({"mô hình": ten, "seed": t_["n_seeds"], "nguồn": "v3_tb_tong_hop_baseline.json",
                 "R@10": g("full", "recall@10"), "N@10": g("full", "ndcg@10"), "R@20": g("full", "recall@20"),
                 "N@20": g("full", "ndcg@20"), "CVR@10": g("cvr", "cvr@10")})
E3 = pd.DataFrame(dong)
E3.to_csv(OUT / "E3_bang_so_sanh.csv", index=False)
print("Tập kiểm tra, xếp hạng toàn bộ, 67.661 người dùng (Bảng 2.7, 2.8 chương 2):")
print(E3.to_string(index=False))

# %% [markdown]
# ## E4–E5. Ablation và kiểm định (đọc bảng kết quả có sẵn)
#
# - E4: hai biến thể bỏ thành phần của CaKG-Rec (λ1 = 0: bỏ L_comp; bỏ `suitable_for` khỏi H), 5 seed. Nguồn:
#   `v3_c_val_test_5seed.csv` (số chính) và `v3_tt_tong_hop_mohinh.json` (gốc `results/v3/tong_hop_mohinh_20261111/
#   summary_test_20261112_035434.json`, so sánh C4, C8).
# - E5: 5 seed, bootstrap ghép cặp 2.000 lần theo người dùng (seed bootstrap 20261009). Nguồn: `v3_b6_test_cakg_summary.json`
#   (gốc `results/v3/test_cakg_20261108/summary_test_20261108_040322.json`) và `v3_tt_tong_hop_mohinh.json` (Bảng 2.9).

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
print("\nE5 — các so sánh đăng ký trước của CaKG-Rec, bootstrap ghép cặp (seed 1–5 gộp):")
print(E5[~E5["mã"].isin(["C4", "C8"])].drop(columns="nguồn").to_string(index=False))

# %% [markdown]
# ## E6. Giải thích (chạy thật, seed 1, tập kiểm tra)
#
# | | |
# |---|---|
# | PC@10 | Trong top-10 sau mặt nạ của người có thân, tỉ lệ ống có đường đủ u → b → l → c (b là thân của u có M_bl = 1, c là nhãn mục đích của l); PC_ngắn@10 chỉ cần u → b → l (mục 2.4.4) |
# | Lỗi sự kiện | Số câu nhắc một cạnh không có trong đồ thị (`verify_explanation`) |
# | C9-LG (hệ thống cuối) | Lấy 2.000 cặp (u, l) có đường đủ (seed 20261014). Bỏ cạnh u–b* khỏi đồ thị tương tác, lan truyền lại LightGCN, chấm lại riêng u: FS_PN@10 = tỉ lệ cặp mà l rơi khỏi top-10. So với bỏ một thân đối chứng b' (thân khác của u cũng có M = 1 với l), bootstrap ghép cặp |
# | C9 (CaKG-Rec) | Như trên nhưng bỏ b* khỏi B_u^H và bỏ cạnh (b*, l), (l, c*) trong H, tính lại kênh phần cứng |
# | So với | `v3_c9lg_s1_summary.json`, `v3_c9_cakg_s1_summary.json` (lần chấm test v3, seed 1); mục 2.6.9 và Bảng 2.9 chương 2 |
#
# **Chạy rút gọn trên CPU.** Số câu, lỗi sự kiện, PC@10 tính trên toàn bộ tập kiểm tra như đợt chính. Riêng phép đo độ
# trung thực (FS_PN@10, C9-LG, C9) phải lan truyền lại mô hình cho từng cặp, nên trên CPU notebook chỉ lấy **300 cặp**
# (2.000 cặp nếu có GPU), rút bằng cùng hàm `sample_faith_pairs`, cùng seed 20261014. Số trên tập con này chỉ để minh
# họa cách đo, **không so trùng** với đợt chính. Số đầy đủ (2.000 cặp) lấy từ kết quả có sẵn, in ở cột "v3 seed 1":
# `v3_c9lg_s1_summary.json` (gốc `results/v3/explain_lg_test_20261112/lightgcn_s1/summary.json`) và
# `v3_c9_cakg_s1_summary.json` (gốc `results/v3/explain_test_20261112/cakg_s1/summary.json`), nhánh `nam/v3-test-crc`.

# %%
t = time.time()
top_lg = E.full_rank(f_cuoi, sp, ev.pi)["top"]
pc_lg, _ = EC.pc_from_top(sp.users, top_lg, ev.bodies, ev.item_type, ctx, pctx)
cau_lg, n_loi, n_ong = [], 0, 0
for r, u in enumerate(sp.users.tolist()):
    if u not in than_cua:
        continue
    for l in top_lg[r, :10].tolist():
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
N_CAP = 2000 if DEV.type == "cuda" else 300                    # CPU: rút gọn (xem ô markdown)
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
        ("CaKG-Rec", "cặp có thân đối chứng", sm_ck["n_pairs_with_ctrl_body"], f_ck["n_pairs_with_ctrl_body"], "335 (Bảng 2.9)"),
        ("CaKG-Rec", "C9 (expl − ctrl)", sm_ck.get("bootstrap_ctrl_body", {}).get("expl - ctrl", [np.nan])[0],
         f_ck["bootstrap_ctrl_body"]["expl - ctrl"][0], "+0,0030 [−0,0060; +0,0120] (Bảng 2.9)")]
E6 = pd.DataFrame([{"mô hình": a, "chỉ số": b, "notebook": round(float(c), 6), "v3 seed 1": round(float(d), 6),
                    "so seed 1": (f"rút gọn {N_CAP} cặp, không so" if N_CAP < 2000 and b in DO_TRUNG_THUC else
                                  "KHỚP" if abs(float(c) - float(d)) < 1e-6 else f"LỆCH {float(c) - float(d):+.6f}"),
                    "chương 2": e} for a, b, c, d, e in dong])
E6.to_csv(OUT / "E6_giai_thich.csv", index=False)
print(E6.to_string(index=False))

# %% [markdown]
# ## E7. Nhóm người dùng thưa (chạy thật, seed 1, tập kiểm tra) — mới, chưa có trong chương 2
#
# | | |
# |---|---|
# | Câu hỏi | Người ít tương tác được gợi ý kém hơn bao nhiêu, và CaKG-Rec (có thêm tri thức phần cứng) có đỡ hơn LightGCN đối chứng ở nhóm này không |
# | Chia nhóm | Theo số sản phẩm của người đó trong R_train: 3 (ít nhất có thể: 5-core giữ ≥ 5 tương tác, trừ 1 val, 1 test), 4–5, 6–10, ≥ 11 |
# | Chỉ số | Recall@10, NDCG@10, Recall@20, NDCG@20 từng người, tính từ hạng sản phẩm test khi xếp hạng toàn bộ (lấy lại từ lần chấm E1, `evaluate(..., save_dir)`), trung bình trong từng nhóm; hàng "tất cả" phải trùng E1 |
# | Mô hình | LightGCN đối chứng và CaKG-Rec, seed 1, trước mặt nạ và với mặt nạ QĐ 4-9 |
# | Lưu ý | **Chương 2 chưa có phần này.** Mới có một seed, chưa có khoảng tin cậy, nên bảng dưới chỉ mô tả, chưa đủ để kết luận; kết quả thế nào ghi thế ấy |
#
# Ví dụ: một người có 3 sản phẩm trong R_train thuộc nhóm "3". Nếu sản phẩm test của người đó đứng hạng 7 thì
# Recall@10 = 1 và NDCG@10 = 1/log2(7 + 1) = 0,333; đứng hạng 15 thì Recall@10 = NDCG@10 = 0. Recall@10 của nhóm là
# trung bình các số 0/1 đó trên mọi người trong nhóm.

# %%
so_tt = np.array([len(R_train[u]) for u in sp.users.tolist()])
NHOM = [("3", 3, 3), ("4–5", 4, 5), ("6–10", 6, 10), ("≥ 11", 11, 10**9)]
nhom_u = np.full(len(so_tt), "", dtype=object)
for ten_n, a, b in NHOM:
    nhom_u[(so_tt >= a) & (so_tt <= b)] = ten_n
assert so_tt.min() == 3 and (nhom_u != "").all()
CS7 = [("R@10", "recall@10"), ("N@10", "ndcg@10"), ("R@20", "recall@20"), ("N@20", "ndcg@20")]
dong = []
for (ten, nhanh), r in KQ.items():
    doc = lambda x: np.load(DIR_E1 / f"{ten}_{nhanh}_{x}.npy")
    assert np.array_equal(doc("users"), sp.users)
    pu7 = E.per_user_metrics(doc("rank_full"), doc("top20_full"), sp.pos)
    assert all(abs(pu7[m].mean() - r["full"][m]) < 1e-12 for _, m in CS7)        # hàng "tất cả" = E1
    for ten_n in [n[0] for n in NHOM] + ["tất cả"]:
        chon = np.ones(len(so_tt), bool) if ten_n == "tất cả" else nhom_u == ten_n
        dong.append({"mô hình": ten, "nhánh": nhanh, "nhóm |R_train(u)|": ten_n, "số người": int(chon.sum()),
                     **{k: float(pu7[m][chon].mean()) for k, m in CS7}})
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

# %% [markdown]
# ## E8. So sánh và chọn mô hình triển khai, xuất Gói mô hình
#
# | | |
# |---|---|
# | Tiêu chí | Độ chính xác trên **val** (NDCG@20 trung bình 5 seed: chọn trên val, không chọn trên test), CVR@10 trước mặt nạ, chi phí (giây mỗi epoch trên GPU ở đợt chính, số tham số, số epoch tới checkpoint tốt nhất). Số test chỉ để báo cáo |
# | Nguồn | val NDCG@20: `v3_c_val_test_5seed.csv` và mục `val_check` của `v3_tb_tong_hop_baseline.json` (NDCG@20 val của checkpoint tốt nhất mỗi seed, ghi trong result.json); chi phí seed 1: `ckpt_*_s1_result.json` (`median_sec_per_epoch`, `best_epoch`, `epochs_run`); số tham số đếm trên mô hình đã nạp ở M8 |
# | Chọn | **Câu hỏi mở cho cô** (pipeline_v4.md mục 6): LightGCN đối chứng (như kết quả thực nghiệm: CaKG-Rec không chính xác hơn, H1 không được ủng hộ), CaKG-Rec, hay SimGCL. Notebook xuất Gói mô hình cho **LightGCN đối chứng + mặt nạ QĐ 4-9**, là mô hình hệ thống web đang dùng; đổi lựa chọn thì đổi biến `MO_HINH_CHON` và phần lưu mô hình |
# | Đầu ra | **Gói mô hình** (`out/goi_mo_hinh/`): mô hình đã chọn (`model_state_dict.pt`; vector đã lan truyền `embeddings.npz` + `meta.json` đúng định dạng `ai/service/core.py` đọc), Ma trận tương thích (`compatibility_matrix.npz`, `unknown_mask.npz`, `compat_pairs.csv`, `body_index.json`, `lens_index.json`, `mount_rules.toml`), Đồ thị tri thức (`kg_hetero.pt`, `kg_node_index.json`, `kg_edges_*.csv`), Bảng thuộc tính (`item_attributes.csv`), bảng mã (`user_map.json`, `item_map.json`), lịch sử người dùng (`train.txt`, `val.txt`, `test.txt`), `manifest.json` (sha256 từng file) |
# | Đưa cho | Recommendation Service (M9–M11). Ô cuối nạp lại gói, chạy M9–M10 cho người 409 chỉ từ file trong gói, so với ô M10, rồi in đầu ra dạng JSON như dịch vụ trả về |

# %%
dong = []
for _, r in bang_c[bang_c.khoa.str.endswith("truoc_mat_na")].iterrows():
    dong.append({"mô hình": r.mo_hinh, "seed val": int(r.so_seed_val),
                 "val N@20 (TB)": r["val_ndcg@20_mean"] if r.so_seed_val else np.nan, "seed test": int(r.so_seed_test),
                 "test R@10 (TB)": r["test_recall@10_mean"], "CVR@10 trước mặt nạ": r["test_cvr@10_mean"],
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
    r = json.loads(tim(f_).read_text())
    chi_phi.append({"mô hình": ten, "số tham số": sum(p.numel() for p in m_.parameters()),
                    "giây / epoch (GPU đợt chính)": r["median_sec_per_epoch"], "epoch tốt nhất": r["best_epoch"],
                    "epoch đã chạy": r["epochs_run"], "val N@20 seed 1": r["best_val_ndcg@20_during_training"]})
CHI_PHI = pd.DataFrame(chi_phi)
CHI_PHI.to_csv(OUT / "E8_chi_phi.csv", index=False)
print("\nChi phí (seed 1):\n" + CHI_PHI.to_string(index=False, float_format="%.5f"))
MO_HINH_CHON = "LightGCN đối chứng + mặt nạ QĐ 4-9"     # câu hỏi mở cho cô (pipeline_v4.md mục 6)
print(f"\nMô hình đóng vào Gói mô hình: {MO_HINH_CHON} (hệ thống web đang dùng; lựa chọn cuối chờ cô góp ý)")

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
sha_tep = lambda p: hashlib.sha256(Path(p).read_bytes()).hexdigest()
meta_goi = {"model": "LightGCN + mặt nạ QĐ 4-9", "seed": 1, "run_dir": "results/v3/s1_20261106/lightgcn_l2-1e-03_s1",
            "best_pt_sha256": sha_tep(tim("ckpt_lightgcn_s1_best.pt")), "cfg": cfg_lg, "device_propagate": DEV.type,
            "n_users": N_U, "n_items": N_I, "dim": cfg_lg["dim"], "git": {"commit": COMMIT, "dirty": False},
            "torch": torch.__version__, "created": time.strftime("%Y%m%d_%H%M%S"),
            "embeddings_sha256": sha_tep(GOI / "embeddings.npz")}
(GOI / "meta.json").write_text(json.dumps(meta_goi, indent=2, ensure_ascii=False), encoding="utf-8")
def thanh_phan(ten):
    if ten in ("model_state_dict.pt", "embeddings.npz", "meta.json"): return "mô hình đã chọn"
    if ten in ("compatibility_matrix.npz", "unknown_mask.npz", "compat_pairs.csv", "body_index.json", "lens_index.json",
               "mount_rules.toml", "mount_compat_stats.json"): return "Ma trận tương thích"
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
print(f"Gói mô hình: {len(MANIFEST)} file, {sum(v['bytes'] for v in MANIFEST.values()) / 2**20:.1f} MiB")
assert {"embeddings.npz", "compatibility_matrix.npz", "kg_hetero.pt", "item_attributes.csv", "user_map.json"} <= set(MANIFEST)

# %%
# Recommendation Service: chỉ đọc file trong Gói mô hình, chạy M9 -> M10 cho người 409, so với ô M10
from scipy.sparse import load_npz
g_loai = pd.read_csv(GOI / "item_attributes.csv", usecols=["iid", "item_type"]).set_index("iid").item_type
g_bi, g_li, g_im = (json.loads((GOI / f).read_text(encoding="utf-8")) for f in ("body_index.json", "lens_index.json", "item_map.json"))
g_asin = {v: a for a, v in g_im.items()}
g_M, g_X = load_npz(GOI / "compatibility_matrix.npz").tocsr(), load_npz(GOI / "unknown_mask.npz").tocsr()
g_z = np.load(GOI / "embeddings.npz")
g_tr = {int(l.split()[0]): [int(x) for x in l.split()[1:]] for l in open(GOI / "train.txt")}
g_va = {int(l.split()[0]): int(l.split()[1]) for l in open(GOI / "val.txt")}

def dich_vu(u, k=10):
    diem = (torch.as_tensor(g_z["eU"][u]) @ torch.as_tensor(g_z["eI"]).T).numpy().astype(np.float64)   # M9
    than_u = [i for i in g_tr[u] if g_loai[i] == "than"]
    chan = set()
    if than_u and all(g_asin[b] in g_bi for b in than_u):                    # M10 (2.15)
        hang = [g_bi[g_asin[b]] for b in than_u]
        duoc = np.asarray(g_M[hang].sum(0) + g_X[hang].sum(0)).ravel() > 0
        chan = {g_im[a] for a, c in g_li.items() if not duoc[c]}
    diem[sorted(chan)] = -np.inf                                             # (2.16)
    ung_vien = np.setdiff1d(np.arange(len(diem)), g_tr[u] + [g_va[u]])       # như lúc chấm test: bỏ train + val
    pi = E.tie_keys(len(diem))
    return ung_vien[np.lexsort((pi[ung_vien], -diem[ung_vien]))][:k], diem, chan

top_g, diem_g, chan_g = dich_vu(U409)
DV_TRUNG = bool(np.array_equal(top_g, TOP_MN[(U409, "LightGCN")][0]) and chan_g == CHAN[U409])
print(f"Dịch vụ (chỉ đọc Gói mô hình), người 409: chặn {len(chan_g):,} ống; top-10 {top_g.tolist()}")
print("Trùng ô M10 (top-10 và tập ống bị chặn):", DV_TRUNG)
cau_409 = {c["lens"]: c["cau"] for c in CAU if c["uid"] == U409}
dau_ra = {"user_id": U409, "k": 10, "so_ong_bi_chan": len(chan_g),
          "goi_y": [{"hang": r_ + 1, "item_id": int(i), "loai": g_loai[int(i)], "diem": round(float(diem_g[i]), 4),
                     "giai_thich": cau_409.get(int(i))} for r_, i in enumerate(top_g)]}
print("Đầu ra dạng JSON như dịch vụ trả về (câu giải thích lấy từ M11):")
print(json.dumps(dau_ra, indent=1, ensure_ascii=False))
(OUT / "E8_dau_ra_dich_vu_409.json").write_text(json.dumps(dau_ra, indent=1, ensure_ascii=False), encoding="utf-8")

# %% [markdown]
# ## Thí nghiệm phụ — CRC chọn ngưỡng chặn ống chưa rõ (CH3b, đọc kết quả có sẵn)
#
# Chưa đưa vào hệ thống chạy. Nguồn: `v3_crc_summary_gop.json` (gốc `phan_tich/crc/v3_kaggle/kernel_v2/out/.../
# run_crc_v3_final_kaggle2/summary_gop_20261107_205310.json`, chạy trên Kaggle 07/11/2026, 5 mô hình LightGCN của đợt
# chính). θ̂: ngưỡng CRC trên thế giới giả lập; rủi ro đo trên nửa đánh giá (val) và trên tập kiểm tra (Bảng 2.12).

# %%
crc = json.loads(tim("v3_crc_summary_gop.json").read_text())["aggregate"]
ms = lambda d: f"{d['mean']:.4f} ± {d['sd']:.4f}"
CRC = pd.DataFrame([{"hàm mất mát | γ": k, "θ̂": ms(v["lamA"]), "ngưỡng cos": ms(v["cosA"]),
                    "rủi ro val": ms(v["riskA_eval"]), "rủi ro test": ms(crc["test_deploy"][k]["riskA"]),
                    "rủi ro test nếu θ = 0": ms(crc["test_deploy"][k]["riskA_lam0"])}
                   for k, v in crc["deploy"].items()])
CRC.to_csv(OUT / "TN_phu_crc.csv", index=False)
print(f"Số ống bị che mỗi seed: {ms(crc['H_size'])}")
print(CRC.to_string(index=False))

# %% [markdown]
# ## Tổng kết lần chạy
#
# Ô cuối ghi lại môi trường, thời gian chạy, kết quả kiểm "trùng bản v3" của các file sinh ra ở M1–M4 và các bảng so
# sánh (thư mục `out/` của phần Output).

# %%
TONG = {"commit": COMMIT, "moi_truong": MOI_TRUONG, "phut": round((time.time() - T0) / 60, 1), "kiem_v3": KIEM,
        "nguoi_minh_hoa": {str(u): m for u, m in NGUOI.items()},
        "E1_E2_khop_seed1": int((E12["so seed 1"] == "KHỚP").sum()), "E1_E2_tong": len(E12),
        "E6_khop_seed1": int((E6["so seed 1"] == "KHỚP").sum()), "E6_tong": len(E6),
        "E7_so_nguoi_theo_nhom": lg7["số người"].to_dict(),
        "E8_mo_hinh_chon": MO_HINH_CHON, "E8_dich_vu_trung_M10": DV_TRUNG}
(OUT / "tong_ket.json").write_text(json.dumps(TONG, indent=1, ensure_ascii=False, default=str), encoding="utf-8")
print(json.dumps({k: v for k, v in TONG.items() if k != "kiem_v3"}, indent=1, ensure_ascii=False, default=str))
print("File trùng bản v3:", sum(v is True for v in KIEM.values()), "/", len(KIEM),
      "| khác:", [k for k, v in KIEM.items() if v is not True])
print("Đầu ra:", sorted(p.name for p in OUT.iterdir()))
