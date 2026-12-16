# -*- coding: utf-8 -*-
"""B1 (16/12/2026): lấy số và tên cho chương 3 mục 3.1, 3.2. CHỈ ĐỌC, không ghi gì vào repo.

Nguồn (repo E:/DATN/camera-store-nop, nhánh nam/csdl-1512):
  - results/thiet_ke/vi_du_api_20261215_lan1/phan_hoi.json  (20 phản hồi thật của Spring Boot)
  - results/csdl/du_lieu_csdl_v1/*.csv + csdl_manifest.json   (dữ liệu nạp vào CSDL H2; kiểm sha256 trước khi đọc)
  - docs/kiem_thu/hop_den/HD*.md                              (kết quả hộp đen thật)

Tìm kiếm ở mục [5] mô phỏng đúng SanPhamDAO.timKiem: tách từ khóa theo khoảng trắng, chữ thường,
tên (chữ thường) phải chứa mọi từ, lọc theo loai, sắp theo id, tối đa 100. Kiểm lại bằng hai số
đã có trong hộp đen: "d3100"/than = 3 mục (HD5 bước 3), "nikon 35mm 1.8g"/ong = 6 mục (HD5 bước 5).

Chạy: E:/DATN/camera-store/ai/.venv/Scripts/python.exe -I b1_lay_so.py <đường dẫn log mới>
"""
import collections
import csv
import hashlib
import json
import pathlib
import re
import sys

REPO = pathlib.Path(__file__).resolve().parents[4]
VIDU = REPO / "results/thiet_ke/vi_du_api_20261215_lan1/phan_hoi.json"
CSDL = REPO / "results/csdl/du_lieu_csdl_v1"
HD = REPO / "docs/kiem_thu/hop_den"

log_path = pathlib.Path(sys.argv[1])
if log_path.exists():
    sys.exit(f"log {log_path} đã có, không ghi đè; đặt tên mới")
out = open(log_path, "w", encoding="utf-8")


def p(*a):
    s = " ".join(str(x) for x in a)
    print(s)
    out.write(s + "\n")


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


p("# b1_lay_so.py, chỉ đọc")
p("nguồn ví dụ API:", VIDU, "sha256", sha256(VIDU))

# ---------- [0] kiểm sha256 CSV với manifest ----------
man = json.load(open(CSDL / "csdl_manifest.json", encoding="utf-8"))
p("\n[0] CSV so manifest (commit tạo:", man.get("commit"), ")")
for bang, tt in man["bang"].items():
    ok = sha256(CSDL / tt["file"]) == tt["sha256"]
    p(f"  {bang}: so_dong manifest {tt['so_dong']}, sha256 khớp = {ok}")
    if not ok:
        sys.exit("sha256 lệch, dừng")

# ---------- [1] phản hồi API ----------
vd = json.load(open(VIDU, encoding="utf-8"))
p("\n[1] git của lần chạy vi_du_api:", vd["git"])
ph = {x["ten"]: x for x in vd["bat"]}
ph_tat = {x["ten"]: x for x in vd["tat"]}

x = ph["login_dung"]; p("login_dung:", x["phuong_thuc"], x["duong_dan"], "HTTP", x["http"], json.dumps(x["json"], ensure_ascii=False))
x = ph["login_sai"]; p("login_sai:", x["phuong_thuc"], x["duong_dan"], "HTTP", x["http"], json.dumps(x["json"], ensure_ascii=False))

x = ph["products_d3100_than"]
p("\nproducts_d3100_than:", x["duong_dan"], "HTTP", x["http"], "số mục", len(x["json"]))
for s in x["json"]:
    p(f"  id {s['id']} | {s['ten']} | loai {s['loai']} | ngam {s['ngam']} | kho {s.get('kho_cam_bien')} | trong_ma_tran {s.get('trong_ma_tran')} | so_ong_lap_duoc {s.get('so_ong_lap_duoc')}")

x = ph["items_13212"]
p("\nitems_13212:", x["duong_dan"], "HTTP", x["http"])
p("  ", json.dumps(x["json"], ensure_ascii=False))

x = ph["compatibility_9022_13212"]
j = x["json"]
p("\ncompatibility_9022_13212:", x["duong_dan"], "HTTP", x["http"])
p("  id dòng:", j.get("id"), "| muc:", j.get("muc"), "| ma_luat:", j.get("ma_luat"))
p("  thân:", j["than_may"]["id"], j["than_may"]["ten"])
p("  ống:", j["ong_kinh"]["id"], j["ong_kinh"]["ten"])

x = ph["recommend_409_k10"]
j = x["json"]
p("\nrecommend_409_k10:", x["duong_dan"], "HTTP", x["http"])
p("  k:", j["k"], "| exclude:", j["exclude"], "| n_bodies:", j["n_bodies"], "| số items:", len(j["items"]))
p("  mask:", json.dumps(j["mask"], ensure_ascii=False))
for b in j.get("bodies", []):
    p("  thân:", b["item_id"], b["title"], "| mount", b.get("mount"), "| in_matrix", b.get("in_matrix"))
for it in j["items"]:
    e = it.get("explanation")
    p(f"  hạng {it['rank']} | id {it['item_id']} | {it['type_label']} | {it['title']}")
    if e:
        p(f"     giải thích (verified={e.get('verified')}): {e.get('text')}")
n_cau = sum(1 for it in j["items"] if it.get("explanation"))
p("  số gợi ý có câu giải thích:", n_cau)

x = ph["recommend_1476_k10"]
j = x["json"]
p("\nrecommend_1476_k10:", x["duong_dan"], "HTTP", x["http"])
p("  n_bodies:", j["n_bodies"], "| mask:", json.dumps(j["mask"], ensure_ascii=False))
for b in j.get("bodies", []):
    p("  thân:", b["item_id"], b["title"], "| mount", b.get("mount"), "| in_matrix", b.get("in_matrix"))

x = ph["users_409_reviews"]
p("\nusers_409_reviews:", x["duong_dan"], "HTTP", x["http"], "số dòng", len(x["json"]))
for d in x["json"]:
    s = d["san_pham"]
    p(f"  id {d['id']} | sp {s['id']} | {s['ten']} | {s['loai']} | {d['so_sao']} sao | {d['thoi_diem']}")

x = ph_tat["tat_recommend_409"]
p("\ntat_recommend_409:", x["duong_dan"], "HTTP", x["http"], "| code:", x["json"]["error"]["code"])

# ---------- [2] chữ trên giao diện lấy từ hộp đen ----------
p("\n[2] chữ trên giao diện (hộp đen, docs/kiem_thu/hop_den)")
hd1 = (HD / "HD1.md").read_text(encoding="utf-8")
m = re.search(r"Dòng số ống kính bị ẩn: “([^”]+)”", hd1)
p("  HD1 bước 4 dòng ẩn:", m.group(1) if m else None)
hd2 = (HD / "HD2.md").read_text(encoding="utf-8")
m = re.search(r"Hộp báo lỗi: “([^”]+)”", hd2)
p("  HD2 bước 3 hộp báo lỗi:", m.group(1) if m else None)
hd3 = (HD / "HD3.md").read_text(encoding="utf-8")
m = re.search(r"Dòng số ống kính bị ẩn: “([^”]+)”", hd3)
p("  HD3 bước 4 dòng ẩn:", m.group(1) if m else None)
hd4 = (HD / "HD4.md").read_text(encoding="utf-8")
m = re.search(r"Hộp báo lỗi: “([^”]+)”", hd4)
p("  HD4 bước 4 hộp báo lỗi:", m.group(1) if m else None)
for f in ("HD5", "HD6", "HD7"):
    t = (HD / f"{f}.md").read_text(encoding="utf-8")
    for key in ("Kết luận", "Mã mức", "Nghĩa của mức", "Dòng luật", "Hộp báo lỗi"):
        m = re.search(key + r": “([^”]+)”", t)
        if m:
            p(f"  {f} {key}: {m.group(1)}")

# ---------- [3] sản phẩm theo loại, mục đích ----------
p("\n[3] tblSanPham theo loại; tblMucDichChup")
sp = []
with open(CSDL / "tblSanPham.csv", encoding="utf-8", newline="") as f:
    for r in csv.DictReader(f):
        sp.append((int(r["id"]), r["ten"], r["loai"], r["ngam"]))
p("  tổng:", len(sp), "| theo loai:", dict(collections.Counter(s[2] for s in sp)))
with open(CSDL / "tblMucDichChup.csv", encoding="utf-8", newline="") as f:
    p("  mục đích:", [(r["ma"], r["ten"]) for r in csv.DictReader(f)])

# ---------- [4] 5-core trên tblDanhGia ----------
p("\n[4] tblDanhGia: số đánh giá ít nhất của một thành viên, của một sản phẩm")
cu, ci = collections.Counter(), collections.Counter()
n = 0
with open(CSDL / "tblDanhGia.csv", encoding="utf-8", newline="") as f:
    for r in csv.DictReader(f):
        cu[r["idThanhVien"]] += 1
        ci[r["idSanPham"]] += 1
        n += 1
p("  số dòng:", n, "| số thành viên có đánh giá:", len(cu), "| min/thành viên:", min(cu.values()),
  "| số sản phẩm có đánh giá:", len(ci), "| min/sản phẩm:", min(ci.values()))
p("  tv409:", cu["409"], "đánh giá; tv1476:", cu["1476"], "; tv47:", cu["47"])

# ---------- [5] tìm kiếm mô phỏng SanPhamDAO.timKiem ----------
p("\n[5] tìm kiếm (mô phỏng SanPhamDAO.timKiem trên tblSanPham.csv)")


def tim(tu_khoa, loai):
    tu = [t for t in tu_khoa.strip().lower().split() if t]
    kq = [s for s in sp if all(t in s[1].lower() for t in tu) and (not loai or s[2] == loai)]
    kq.sort(key=lambda s: s[0])
    return kq[:100], len(kq)


for tk, lo in (("d3100", "than"), ("nikon 35mm 1.8g", "ong"), ("nikon 35mm", "ong"), ("d3100", "ong"),
               ("d3100", ""), ("eos 5d", "ong")):
    kq, tong = tim(tk, lo)
    p(f"  từ khóa '{tk}', loại '{lo or 'tất cả'}': {tong} sản phẩm (hiện {len(kq)})")
    for s in kq[:8]:
        p(f"     id {s[0]} | {s[2]} | {s[3]} | {s[1]}")

out.close()
