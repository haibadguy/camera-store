"""Nguồn của notebook Kaggle 00_loc_linh_vuc (đổi sang .ipynb bằng py_sang_ipynb.py)."""
# %% [markdown]
# # 00 — Lọc lĩnh vực máy ảnh từ toàn bộ Electronics (chạy trước notebook `camera-store-pipeline`)
#
# **Vì sao tách riêng:** bước đầu của M1 phải đọc toàn bộ hai file gốc của Amazon Reviews 2023, nhóm Electronics
# (6,47 GB đánh giá + 1,31 GB thông tin sản phẩm, 43,9 triệu dòng). Đọc hết mất vài chục phút, nên nhóm tách phần này
# ra một notebook riêng. Notebook chính `camera-store-pipeline` lấy **đầu ra của notebook này** làm đầu vào.
#
# **Thứ tự chạy:** (1) notebook này → (2) `camera-store-pipeline` (thêm đầu ra của notebook này vào mục Input).
#
# | | |
# |---|---|
# | Đầu vào | D1 `Electronics.jsonl.gz`, D2 `meta_Electronics.jsonl.gz`, tải thẳng từ trang của bộ dữ liệu (cần bật Internet), kiểm sha256 với số nhóm đã ghi khi tải lần đầu (07/10/2026) |
# | Xử lý | Bước đầu của M1: giữ sản phẩm có danh mục / danh mục chính / tiêu đề chứa 1 trong 13 từ khóa máy ảnh và không chứa 1 trong 11 cụm loại trừ (hàm `is_camera_product` của `ai/pipeline/01_filter_camera_domain.py`); giữ đánh giá của các sản phẩm đó có đủ mã người dùng và thời điểm |
# | Đầu ra | `camera_reviews_domain.csv.gz` (mọi đánh giá thuộc lĩnh vực, đúng thứ tự file gốc, chưa gộp trùng), `camera_meta_domain.jsonl.gz` (thông tin sản phẩm thuộc lĩnh vực), `thong_ke_00.json` |
# | Đưa cho | M1 trong notebook `camera-store-pipeline` (gộp bản ghi trùng → 5-core → chia tập) |
# | Chương 2 | Mục 2.2.1, hai dòng đầu của Bảng 2.1 |

# %%
import gzip, hashlib, json, os, subprocess, sys, time, urllib.request
from pathlib import Path
import pandas as pd

T0 = time.time()
INP, TMP, OUT = Path("/kaggle/input"), Path("/tmp/cs"), Path("/kaggle/working")
TMP.mkdir(parents=True, exist_ok=True)
URL = "https://mcauleylab.ucsd.edu/public_datasets/data/amazon_2023/raw/"
GOC = {  # tên file -> (đường dẫn trên trang, số byte, sha256 nhóm ghi khi tải lần đầu, docs/CHANGELOG.md)
    "Electronics.jsonl.gz": ("review_categories/Electronics.jsonl.gz", 6_474_438_619,
                             "17b2c5f3736d4c0cb874859076436ebd4513f4c2396c528440a63204084e6a28"),
    "meta_Electronics.jsonl.gz": ("meta_categories/meta_Electronics.jsonl.gz", 1_312_900_427,
                                  "a4a196a1c8e443e0942d8a5c79b5a5d2d68e29d483f2badec1126690b4b2790d")}

# Mã nguồn của nhóm: git bundle trong dataset camera-store-pipeline-data
bundle = [p for p in INP.rglob("camera-store.bundle")]
assert len(bundle) == 1, bundle
REPO = TMP / "camera-store"
if not REPO.exists():
    subprocess.run(["git", "clone", "--quiet", str(bundle[0]), str(REPO)], check=True)
commit = subprocess.run(["git", "-C", str(REPO), "rev-parse", "HEAD"], capture_output=True, text=True).stdout.strip()
print("commit mã nguồn:", commit)

# %%
def tai(ten):
    duong, nbyte, sha_mong = GOC[ten]
    dich = TMP / ten
    h = hashlib.sha256()
    t = time.time()
    req = urllib.request.Request(URL + duong, headers={"User-Agent": "camera-store-thesis/0.1 (research script)"})
    with urllib.request.urlopen(req) as r, open(dich, "wb") as f:
        while True:
            b = r.read(1 << 22)
            if not b:
                break
            h.update(b)
            f.write(b)
    sha = h.hexdigest()
    print(f"{ten}: {dich.stat().st_size:,} byte, sha256 {sha[:16]}…, {time.time() - t:.0f}s")
    assert dich.stat().st_size == nbyte and sha == sha_mong, "file tải về khác bản nhóm đã dùng"
    return dich

RAW_META, RAW_REV = tai("meta_Electronics.jsonl.gz"), tai("Electronics.jsonl.gz")

# %% [markdown]
# ## Bước 1 — lọc sản phẩm thuộc lĩnh vực (D2)
#
# Ví dụ: sản phẩm "Nikon D3100 DSLR Camera …" có danh mục "Camera & Photo" nên được giữ; một camera hành trình có cụm
# "dash cam" thì bị loại dù tiêu đề có chữ camera. Quy tắc đọc từ chính hàm của nhóm (không chép lại tay).

# %%
sys.path.insert(0, str(REPO / "ai" / "pipeline"))
import importlib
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
            d = it.get("details") or {}
            cam_meta[asin] = {  # giữ như 01 (bản cuối cùng thắng) + trường store, Compatible Mountings cho M2
                "parent_asin": asin, "title": it.get("title", ""), "brand": it.get("store") or d.get("Brand", ""),
                "categories": it.get("categories", []), "average_rating": it.get("average_rating"),
                "rating_number": it.get("rating_number"), "price": it.get("price"),
                "store": it.get("store") or "", "cm_raw": d.get("Compatible Mountings") or ""}
print(f"Electronics: {n_meta:,} sản phẩm có thông tin; thuộc lĩnh vực máy ảnh: {len(cam_meta):,} ({time.time() - t:.0f}s)")

# %% [markdown]
# ## Bước 2 — giữ đánh giá của sản phẩm thuộc lĩnh vực (D1)
#
# Mỗi đánh giá có đủ mã người dùng và thời điểm là một tương tác (như `step_2_filter_interactions` của 01). Đồng thời
# đếm số mã người dùng khác nhau của toàn bộ Electronics (dòng đầu Bảng 2.1). Chương 2 đếm qua giá trị băm 8 byte;
# ở đây đếm đúng bằng tập chuỗi (máy Kaggle đủ RAM), nên có thể lệch nếu từng có hai mã trùng băm.

# %%
t = time.time()
n_rev, n_thieu, users_all, rows = 0, 0, set(), []
with gzip.open(RAW_REV, "rt", encoding="utf-8") as f:
    for line in f:
        n_rev += 1
        r = json.loads(line)
        uid = r.get("user_id")
        if uid:
            users_all.add(uid)
        asin = r.get("parent_asin") or r.get("asin")
        if asin in cam_meta:
            ts, rating = r.get("timestamp"), r.get("rating")
            if uid and ts:
                rows.append((uid, asin, r.get("asin"), float(rating) if rating is not None else 5.0, int(ts)))
            else:
                n_thieu += 1
print(f"Electronics: {n_rev:,} đánh giá, {len(users_all):,} mã người dùng khác nhau ({time.time() - t:.0f}s)")
print(f"Thuộc lĩnh vực: {len(rows):,} tương tác; bỏ {n_thieu:,} đánh giá thiếu mã người dùng hoặc thời điểm")
n_users_all = len(users_all)
del users_all

# %%
df = pd.DataFrame(rows, columns=["user_id", "parent_asin", "asin", "rating", "timestamp"])
del rows
stats = {"commit": commit, "raw_electronics_reviews": n_rev, "raw_electronics_metadata": n_meta,
         "raw_electronics_users_exact": n_users_all, "raw_camera_items": len(cam_meta),
         "raw_camera_interactions": len(df), "raw_camera_users": int(df.user_id.nunique()),
         "raw_camera_items_with_interaction": int(df.parent_asin.nunique()), "dropped_missing_user_or_ts": n_thieu}
BANG_2_1 = {"raw_electronics_reviews": 43_886_944, "raw_electronics_metadata": 1_610_012,
            "raw_electronics_users_exact": 18_286_191, "raw_camera_interactions": 4_042_112,
            "raw_camera_users": 2_502_236, "raw_camera_items_with_interaction": 253_208}
print("Đối chiếu Bảng 2.1 (chương 2):")
for k, v in BANG_2_1.items():
    print(f"  {k:<36} notebook {stats[k]:>12,} | chương 2 {v:>12,} | {'KHỚP' if stats[k] == v else f'LỆCH {stats[k] - v:+,}'}")
print(f"  raw_camera_items (sản phẩm thuộc lĩnh vực, có thông tin) = {stats['raw_camera_items']:,} "
      "(filtering_stats.json của 01 ghi 253.260)")

# %%
p_rev, p_meta = OUT / "camera_reviews_domain.csv.gz", OUT / "camera_meta_domain.jsonl.gz"
df.to_csv(p_rev, index=False, compression={"method": "gzip", "mtime": 0})
with gzip.GzipFile(p_meta, "wb", mtime=0) as g:
    for it in cam_meta.values():
        g.write((json.dumps(it, ensure_ascii=False) + "\n").encode("utf-8"))

def sha(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 22), b""):
            h.update(b)
    return h.hexdigest()

stats["files"] = {p.name: {"bytes": p.stat().st_size, "sha256": sha(p)} for p in (p_rev, p_meta)}
stats["seconds"] = round(time.time() - T0)
(OUT / "thong_ke_00.json").write_text(json.dumps(stats, indent=2, ensure_ascii=False), encoding="utf-8")
print(json.dumps(stats, indent=2, ensure_ascii=False))
print("Mẫu 3 dòng đầu (mã người dùng rút gọn):")
print(df.head(3).assign(user_id=lambda x: x.user_id.str[:6] + "…").to_string(index=False))
