# (13/12) Đếm sản phẩm trong đồ thị con phần cứng H: bao nhiêu thân, bao nhiêu ống, bao nhiêu ống có trong ma trận M.
# Chỉ đọc dữ liệu trong ai/data/kg. Tập sản phẩm của H dựng đúng như hàm build_h trong ai/pipeline/cakg_model.py:
#   - compatible_with, crops_sensor, requires_adapter: lấy cả hai đầu (thân, ống);
#   - has_spec_mount: bỏ cạnh có cờ ngam_khong_chac, bỏ cạnh của phụ kiện (src_phu_kien khác 0);
#   - has_spec_sensor_format, suitable_for: lấy sản phẩm ở đầu nguồn.
# Loại sản phẩm lấy ở cột item_type của item_attributes.csv; ống có trong M lấy ở lens_index.json, thân ở body_index.json.
# Số đếm từng quan hệ phải khớp H_LOI_EXPECTED của cakg_model.py; kết quả phải là 537 / 1.251 / 1.033 / 1.788, lệch thì báo lỗi.
# Chạy từ gốc repo: ai\.venv\Scripts\python.exe -B -I -X utf8 ai/survey/bao_cao/dem_san_pham_h.py
import collections
import csv
import datetime
import hashlib
import json
import pathlib
import sys

KG = pathlib.Path("ai/data/kg")   # tính từ gốc repo
MONG_DOI_CANH = {"compatible_with": 68_786, "compatible_with_crop_unknown": 1_686, "crops_sensor": 2_248,
                 "requires_adapter": 16_301, "has_spec_mount": 1_570, "has_spec_sensor_format": 1_498,
                 "suitable_for": 1_080}
MONG_DOI = {"thân trong H": 537, "ống trong H": 1_251, "ống trong H có trong M": 1_033, "sản phẩm trong H": 1_788}
da_doc = []


def doc(ten):
    da_doc.append(ten)
    with open(KG / ten, encoding="utf-8") as f:
        return list(csv.DictReader(f)) if ten.endswith(".csv") else json.load(f)


loai = {int(r["iid"]): r["item_type"] for r in doc("item_attributes.csv")}
sp = collections.defaultdict(set)   # quan hệ -> sản phẩm có mặt
canh = collections.Counter()        # quan hệ -> số cạnh xuôi
for ten in ("compatible_with", "crops_sensor", "requires_adapter"):
    for r in doc(f"kg_edges_{ten}.csv"):
        khoa = ten + ("_crop_unknown" if ten == "compatible_with" and r["crop_unknown"] == "1" else "")
        canh[khoa] += 1
        sp[khoa] |= {int(r["body_iid"]), int(r["lens_iid"])}
bo_khong_chac = 0
for r in doc("kg_edges_has_spec_mount.csv"):
    if r["ngam_khong_chac"] == "1":
        bo_khong_chac += 1
        continue
    if r["src_phu_kien"] != "0":
        continue
    canh["has_spec_mount"] += 1
    sp["has_spec_mount"].add(int(r["iid"]))
for ten in ("has_spec_sensor_format", "suitable_for"):
    for r in doc(f"kg_edges_{ten}.csv"):
        canh[ten] += 1
        sp[ten].add(int(r["iid"]))

H = set().union(*sp.values())
dem = collections.Counter(loai[i] for i in H)


def ma_iid(ten):
    """Tập iid của một file chỉ số hàng hoặc cột của M ({parent_asin: vị trí}), đổi mã gốc sang iid."""
    return {ma[a] for a in doc(ten)}


ma = {r["parent_asin"]: int(r["iid"]) for r in doc("item_attributes.csv")}
ong_M, than_M = ma_iid("lens_index.json"), ma_iid("body_index.json")
ong_H = {i for i in H if loai[i] == "ong"}
than_H = {i for i in H if loai[i] == "than"}

print("ngày giờ:", datetime.datetime.now().strftime("%d/%m/%Y %H:%M:%S"))
print("thư mục dữ liệu:", KG)
for ten in dict.fromkeys(da_doc):
    print(f"  sha256 {hashlib.sha256((KG / ten).read_bytes()).hexdigest()[:16]}  {ten}")
print("cạnh has_spec_mount bị bỏ vì ngàm không chắc:", bo_khong_chac)
print("\nquan hệ xuôi: số cạnh | thân | ống")
for k in MONG_DOI_CANH:
    c = collections.Counter(loai[i] for i in sp[k])
    print(f"  {k}: {canh[k]} | {c['than']} | {c['ong']}")
ket_qua = {"thân trong H": dem["than"], "ống trong H": dem["ong"], "ống trong H có trong M": len(ong_H & ong_M),
           "sản phẩm trong H": len(H)}
print("\nkết quả:")
for k, v in ket_qua.items():
    print(f"  {k}: {v}")
print(f"  M: {len(than_M)} thân × {len(ong_M)} ống; thân trong H có trong M: {len(than_H & than_M)}; "
      f"ống trong H không có trong M: {len(ong_H - ong_M)}")
khac = set(dem) - {"than", "ong"}
loi = [k for k in MONG_DOI if ket_qua[k] != MONG_DOI[k]] + [k for k in MONG_DOI_CANH if canh[k] != MONG_DOI_CANH[k]]
if khac or loi or bo_khong_chac != 134:
    print("LỆCH:", loi, khac, bo_khong_chac)
    sys.exit(1)
print("khớp mọi số mong đợi")
