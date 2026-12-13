"""So output Version 11 với Version 10 của notebook camera-store-pipeline.

Version 11 chỉ thêm việc lưu đầu ra, nên mọi file và mọi dòng log của Version 10 phải giữ nguyên. Script so:
  1. danh sách file: file của V10 phải còn đủ; file mới của V11 liệt kê riêng, phải đúng danh sách FILE_MOI;
  2. từng byte của mọi file chung. Được phép khác (nhóm ghi trước khi chạy):
       goi_mo_hinh/meta.json       chỉ trường "created";
       goi_mo_hinh/manifest.json   chỉ sha256 của meta.json;
       tong_ket.json               thời gian ("phut") và số lệch loss M8;
       M8_loss_2_epoch.csv         cột giây; cột loss của notebook lệch dưới 1e-7 (cộng số thực trên CPU);
       chuoi_kiem.csv              chỉ ô kết quả của dòng loss M8, lệch dưới 1e-7;
  3. từng dòng log (stdout), sau khi bỏ các dòng "  + file: out/…" mà V11 in thêm. Được phép khác: thời gian, số lệch
     loss M8, và dòng cuối "Đầu ra: […]" (phải chứa đủ tên file của V10);
  4. chuỗi kiểm: 38/38 trùng, cùng tên phép kiểm như V10;
  5. file mới: nội dung trùng phần tương ứng trong Gói mô hình hoặc file V10; tổng dung lượng out/ dưới 2 GB.
Mọi khác biệt khác: in ra và báo KHÔNG ĐẠT (mã thoát 1).

Dùng:  python so_sanh_v10_v11.py [--v10 <thư mục>] [--v11 <thư mục>] [--ghi <file log mới>]
"""
import argparse
import csv
import difflib
import hashlib
import io
import json
import re
import sys
from pathlib import Path

GOC = Path(r"E:\DATN\kaggle_pkg\pipeline_v4")
TEN_LOG = "camera-store-pipeline.log"
NGUONG = 1e-7                     # lệch loss M8 cho phép
TRAN_OUT = 2_000_000_000          # 2 GB
LOSS_KIEM = "Loss 2 epoch đầu trùng lần huấn luyện chính (lệch lớn nhất)"
DAU_FILE = "  + file: out/"       # dòng V11 in thêm trong phần ĐẦU RA của mỗi khối

# File mới của V11 -> file V10 phải trùng từng byte (None: không có bản tương ứng trong V10, kiểm riêng ở mục 5)
G = "goi_mo_hinh/"
CANH = ("compatible_with", "crops_sensor", "has_spec_aperture_class", "has_spec_focal_range", "has_spec_mount",
        "has_spec_sensor_format", "interacted_with", "requires_adapter", "suitable_for")
FILE_MOI = {
    "D_camera_reviews_domain.csv.gz": None, "D_camera_meta_domain.jsonl.gz": None,
    "D_xem_nhanh_1000_dong_reviews.csv": None, "D_xem_nhanh_1000_dong_meta.csv": None,
    "D_bang_thong_ke.csv": None, "D_dau_vao.csv": None,
    **{f"M1_{f}": G + f for f in ("train.txt", "val.txt", "test.txt", "user_map.json", "item_map.json")},
    "M2_item_attributes.csv": G + "item_attributes.csv",
    **{f"M3_{f}": G + f for f in ("compatibility_matrix.npz", "unknown_mask.npz", "compat_pairs.csv")},
    **{f"M4_{f}": G + f for f in ("kg_hetero.pt", "kg_node_index.json", *(f"kg_edges_{c}.csv" for c in CANH))},
    "M4_H.npz": None,
    "M5_vector_lightgcn.npz": None, "M5_vector_cakg.npz": None,
    **{f"M5_xem_nhanh_{m}_{v}.csv": None for m in ("lightgcn", "cakg") for v in ("e_u", "e_i")},
    "M6_vector_phan_cung.npz": None, "M6_xem_nhanh_h.csv": None, "M6_xem_nhanh_h_u.csv": None,
    "M7_diem_4_nguoi.csv": None,
    "M8_ckpt_lightgcn_s1_best.pt": None, "M8_ckpt_cakg_s1_best.pt": None,
    "E1_hang_tung_nguoi.npz": None, "E1_hang_tung_nguoi.csv": None,
    "M9_ung_vien_4_nguoi.csv": None, "M10_top10_4_nguoi.csv": None, "M10_ong_bi_chan_4_nguoi.csv": None}
# sha256 của các file mới đã biết trước (hai file lọc lĩnh vực: hằng SHA_LOC_TRUOC trong notebook)
SHA_BIET = {"D_camera_reviews_domain.csv.gz": "293a226df0b4ebb64179637d33b51e1b90b214150cafdf8949c93da725d7bed3",
            "D_camera_meta_domain.jsonl.gz": "efec4799ca8b16a0a7a9ccdf6db047d9363ba0219a6674f0e2bf2922bc474b88"}

LOI, DONG_IN = [], []


def in_(x=""):
    print(x)
    DONG_IN.append(str(x))


def loi(x):
    LOI.append(x)
    in_("  KHÔNG ĐẠT: " + x)


def sha(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 22), b""):
            h.update(b)
    return h.hexdigest()


def doc_json(p):
    return json.loads(p.read_text(encoding="utf-8"))


def doc_csv(p):
    return list(csv.reader(io.StringIO(p.read_text(encoding="utf-8"))))


def cac_so(x):
    """Các số có phần mũ trong một ô như "LightGCN 7.3e-09 | CaKG-Rec 4.9e-08"."""
    return [float(v) for v in re.findall(r"\d+(?:\.\d+)?e[+-]\d+", x)]


def lech_loss_duoc(a, b):
    """Hai chuỗi chỉ khác nhau ở các số lệch loss dạng …e-09, và các số đó lệch dưới NGUONG."""
    bo = lambda x: re.sub(r"\d+(?:\.\d+)?e[+-]\d+", "#", x)
    sa, sb = cac_so(a), cac_so(b)
    return bo(a) == bo(b) and len(sa) == len(sb) > 0 and all(abs(x - y) < NGUONG for x, y in zip(sa, sb))


# ---- 2. Các file được phép khác có điều kiện: trả về (đạt, mô tả) ----

def so_meta(a, b):
    a, b = doc_json(a), doc_json(b)
    khac = sorted(k for k in a.keys() | b.keys() if a.get(k) != b.get(k))
    return khac == ["created"], f"trường khác: {khac}"


def so_manifest(a, b):
    a, b = doc_json(a), doc_json(b)
    fa, fb = a.pop("files"), b.pop("files")
    khac = sorted((f, k) for f in fa.keys() | fb.keys() for k in ("thanh_phan", "bytes", "sha256")
                  if fa.get(f, {}).get(k) != fb.get(f, {}).get(k))
    return a == b and khac == [("meta.json", "sha256")], f"chỗ khác: {khac}"


def so_tong_ket(a, b):
    a, b = doc_json(a), doc_json(b)
    phut = (a.pop("phut"), b.pop("phut"))
    la, lb = a.pop("M8_lech_loss"), b.pop("M8_lech_loss")
    ca, cb = a["chuoi_kiem"].pop(LOSS_KIEM), b["chuoi_kiem"].pop(LOSS_KIEM)
    ok_loss = la.keys() == lb.keys() and all(abs(la[k] - lb[k]) < NGUONG for k in la) and (ca == cb or lech_loss_duoc(ca, cb))
    khac = sorted(k for k in a.keys() | b.keys() if a.get(k) != b.get(k))
    return ok_loss and not khac, (f"phút {phut[0]} -> {phut[1]}; lệch loss M8 " + ", ".join(
        f"{k} {la[k]:.2e} -> {lb.get(k, float('nan')):.2e}" for k in la) + (f"; trường khác: {khac}" if khac else ""))


def so_m8(a, b):
    a, b = doc_csv(a), doc_csv(b)
    if a[0] != b[0] or len(a) != len(b):
        return False, "khác cột hoặc số dòng"
    lech, xau = 0.0, []
    for da, db in zip(a[1:], b[1:]):
        for cot, x, y in zip(a[0], da, db):
            if cot == "giây" or x == y:
                continue
            if cot.endswith("(notebook)") and x and y and abs(float(x) - float(y)) < NGUONG:
                lech = max(lech, abs(float(x) - float(y)))
            else:
                xau.append((cot, x, y))
    return not xau, f"cột loss của notebook lệch V10 tối đa {lech:.1e}" + (f"; ô khác: {xau}" if xau else "")


def so_chuoi_kiem(a, b):
    a, b = doc_csv(a), doc_csv(b)
    khac = [(x, y) for x, y in zip(a, b) if x != y]
    ok = len(a) == len(b) and all(x[:2] == y[:2] and x[0] == LOSS_KIEM and lech_loss_duoc(x[2], y[2]) for x, y in khac)
    return ok, "; ".join(f"{x[0]}: {x[2]} -> {y[2]}" for x, y in khac)


CO_DIEU_KIEN = {G + "meta.json": so_meta, G + "manifest.json": so_manifest, "tong_ket.json": so_tong_ket,
                "M8_loss_2_epoch.csv": so_m8, "chuoi_kiem.csv": so_chuoi_kiem}


# ---- 3. Log ----

def doc_log(p):
    """Phần stdout của log Kaggle (JSON) thành danh sách dòng; nhận cả file văn bản thường."""
    t = p.read_text(encoding="utf-8")
    if t.lstrip().startswith("["):
        t = "".join(x["data"] for x in json.loads(t) if x["stream_name"] == "stdout")
    return t.splitlines()


def bo_thoi_gian(x):
    """Thay thời gian bằng <t>. Chỉ nhận số giây ở đúng các chỗ notebook in: "(463s)", ", 61s ->", ": 808s" cuối dòng."""
    x = re.sub(r"\((\d+)s\)", "(<t>)", x)
    x = re.sub(r", \d+s -> ", ", <t> -> ", x)
    x = re.sub(r": \d+s$", ": <t>", x)
    return re.sub(r'^ "phut": [\d.]+,$', ' "phut": <t>,', x)


def bang_loss(dong):
    """Chỉ số các dòng thuộc hai bảng loss M8 (dòng tiêu đề cột và các dòng epoch): cột cuối là số giây."""
    vt = set()
    for k, l in enumerate(dong):
        if re.search(r"seed 1, \d+ epoch đầu:$", l):
            j = k + 1
            while j < len(dong) and (dong[j].split()[:1] == ["epoch"] or re.match(r"\s+\d+\s+\d+\.\d{5}\s", dong[j])):
                vt.add(j)
                j += 1
    return vt


def ten_trong_dong_cuoi(x):
    return set(re.findall(r"'([^']+)'", x))


def loai_khac(a, b, trong_bang):
    """Phân loại một cặp dòng khác nhau; trả về None nếu là khác biệt không được phép."""
    if trong_bang:
        ta, tb = a.split(), b.split()
        return "thời gian" if ta[:-1] == tb[:-1] else None
    if bo_thoi_gian(a) == bo_thoi_gian(b):
        return "thời gian"
    if lech_loss_duoc(a, b) and ("lệch lớn nhất" in a or re.match(r'\s+"(LightGCN|CaKG-Rec)": [\d.e-]+,?$', a)):
        return "lệch loss M8"
    if a.startswith("Đầu ra: [") and b.startswith("Đầu ra: ["):
        return "danh sách file cuối log" if ten_trong_dong_cuoi(a) <= ten_trong_dong_cuoi(b) else None
    return None


def so_log(pa, pb):
    a, b = doc_log(pa), doc_log(pb)
    them = [l for l in b if l.startswith(DAU_FILE)]
    b = [l for l in b if not l.startswith(DAU_FILE)]
    in_(f"  V10 {len(a)} dòng; V11 {len(b) + len(them)} dòng, trong đó {len(them)} dòng \"+ file:\" in thêm")
    if not a or not b:
        loi("log rỗng")
        return them
    ba, dem, khac = bang_loss(a), {}, []
    for op, i1, i2, j1, j2 in difflib.SequenceMatcher(None, a, b, autojunk=False).get_opcodes():
        if op == "equal":
            continue
        if i2 - i1 != j2 - j1:
            khac.append((i1 + 1, a[i1:i2], b[j1:j2]))
            continue
        for k in range(i2 - i1):
            x, y = a[i1 + k], b[j1 + k]
            l_ = loai_khac(x, y, i1 + k in ba)
            if l_:
                dem[l_] = dem.get(l_, 0) + 1
            else:
                khac.append((i1 + k + 1, [x], [y]))
    in_("  dòng khác được phép: " + (", ".join(f"{k} {v}" for k, v in sorted(dem.items())) or "không có"))
    for n, x, y in khac:
        loi(f"log khác ở dòng {n} của V10:")
        for l in x:
            in_("      V10: " + l[:300])
        for l in y:
            in_("      V11: " + l[:300])
    if any("'python':" in l for _, x, _ in khac for l in x):
        in_("  (dòng môi trường đổi: Kaggle đã đổi phiên bản Python hoặc thư viện giữa hai lần chạy)")
    return them


# ---- 5. Nội dung file mới ----

def kiem_file_moi(oa, ob, moi):
    import numpy as np
    dat = 0

    def kiem(ten, ok, mo_ta):
        nonlocal dat
        dat += bool(ok)
        if not ok:
            loi(f"{ten}: {mo_ta}")

    for ten in moi:
        if FILE_MOI.get(ten):
            kiem(ten, sha(ob / ten) == sha(oa / FILE_MOI[ten]), f"khác {FILE_MOI[ten]} của V10")
        if ten in SHA_BIET:
            kiem(ten, sha(ob / ten) == SHA_BIET[ten], "sha256 khác lần lọc trước")
    if "M5_vector_lightgcn.npz" in moi:
        z, g = np.load(ob / "M5_vector_lightgcn.npz"), np.load(oa / G / "embeddings.npz")
        kiem("M5_vector_lightgcn.npz", np.array_equal(z["e_u"], g["eU"]) and np.array_equal(z["e_i"], g["eI"]),
             "khác embeddings.npz trong gói V10")
    dang = {"M4_H.npz": {"edge_index": (2, 186338), "edge_type": (186338,), "loai_dinh": (1822,), "ten_dinh": (1822,)},
            "M5_vector_cakg.npz": {"e_u": (67661, 64), "e_i": (27940, 64)},
            "M6_vector_phan_cung.npz": {"h": (1822, 64), "h_u": (10359, 64), "uid_h_u": (10359,)}}
    for ten, d in dang.items():
        if ten in moi:
            z = np.load(ob / ten)
            kiem(ten, all(k in z.files and z[k].shape == v for k, v in d.items()), f"sai kích thước mảng, cần {d}")
    if "E1_hang_tung_nguoi.npz" in moi:
        z = np.load(ob / "E1_hang_tung_nguoi.npz")
        kiem("E1_hang_tung_nguoi.npz", len(z.files) == 56, f"có {len(z.files)} mảng, cần 56")
        if "E1_hang_tung_nguoi.csv" in moi:
            e = np.array([[int(x) for x in d] for d in doc_csv(ob / "E1_hang_tung_nguoi.csv")[1:]])
            cot = [f"{m}_{n}_rank_full" for m in ("LightGCN", "CaKG-Rec") for n in ("truoc_mat_na", "mat_na_qd49")]
            # Recall@10 tính từ bảng hạng phải bằng số đã báo cáo ở E1_E2_so_chuong_2.csv của V10
            r10 = [round(float((e[:, 2 + k] <= 10).mean()), 6) for k in range(4)]
            bc = [float(d[3]) for d in doc_csv(oa / "E1_E2_so_chuong_2.csv")[1:] if d[2] == "R@10"]
            kiem("E1_hang_tung_nguoi.csv", len(e) == 67661 and r10 == bc and all(
                np.array_equal(e[:, 2 + k], z[c]) for k, c in enumerate(cot)), f"R@10 {r10}, V10 báo cáo {bc}")
    if "M9_ung_vien_4_nguoi.csv" in moi:
        t10 = doc_csv(oa / "M9_top10_4_nguoi.csv")
        uv = doc_csv(ob / "M9_ung_vien_4_nguoi.csv")
        kiem("M9_ung_vien_4_nguoi.csv", uv[0] == t10[0] and [d for d in uv[1:] if int(d[2]) <= 10] == t10[1:],
             "10 ứng viên đầu khác M9_top10_4_nguoi.csv của V10")
    if "M10_top10_4_nguoi.csv" in moi:
        t = [int(d[3]) for d in doc_csv(ob / "M10_top10_4_nguoi.csv")[1:] if d[0] == "409" and d[1] == "LightGCN"]
        dv = [g["item_id"] for g in doc_json(oa / "M11_dau_ra_dich_vu_409.json")["goi_y"]]
        kiem("M10_top10_4_nguoi.csv", t == dv, "top-10 của người 409 khác đầu ra dịch vụ trong V10")
    if "M10_ong_bi_chan_4_nguoi.csv" in moi:
        n = sum(d[0] == "409" for d in doc_csv(ob / "M10_ong_bi_chan_4_nguoi.csv")[1:])
        dv = doc_json(oa / "M11_dau_ra_dich_vu_409.json")["so_ong_bi_chan"]
        kiem("M10_ong_bi_chan_4_nguoi.csv", n == dv, f"người 409 có {n} ống bị chặn, V10 ghi {dv}")
    in_(f"  {dat} phép kiểm nội dung file mới ĐẠT")


def main():
    p = argparse.ArgumentParser(description="So output V11 với V10 của notebook camera-store-pipeline")
    p.add_argument("--v10", type=Path, default=GOC / "kmain_out_v10")
    p.add_argument("--v11", type=Path, default=GOC / "kmain_out_v11")
    p.add_argument("--ghi", type=Path, help="ghi kết quả ra file này (file đã có thì dừng)")
    a = p.parse_args()
    if a.ghi and a.ghi.exists():
        sys.exit(f"file đã có, không ghi đè: {a.ghi}")
    oa, ob = a.v10 / "out", a.v11 / "out"
    for d in (oa, ob, a.v10 / TEN_LOG, a.v11 / TEN_LOG):
        if not d.exists():
            sys.exit(f"không thấy {d}")
    in_(f"V10: {a.v10}\nV11: {a.v11}")
    liet = lambda o: {q.relative_to(o).as_posix(): q for q in o.rglob("*") if q.is_file()}
    fa, fb = liet(oa), liet(ob)
    chung, moi = sorted(fa.keys() & fb.keys()), sorted(fb.keys() - fa.keys())

    in_(f"\n1. Danh sách file: V10 {len(fa)} file, V11 {len(fb)} file, chung {len(chung)}, mới {len(moi)}")
    for f in sorted(fa.keys() - fb.keys()):
        loi(f"V11 thiếu file của V10: {f}")
    for f in sorted(FILE_MOI.keys() - fb.keys()):
        loi(f"V11 thiếu file mới đã định: {f}")
    for f in sorted(set(moi) - FILE_MOI.keys()):
        loi(f"file mới ngoài danh sách đã định: {f}")

    in_("\n2. Từng byte của các file chung")
    trung = [f for f in chung if sha(fa[f]) == sha(fb[f])]
    in_(f"  trùng từng byte: {len(trung)} / {len(chung)}")
    for f in sorted(set(chung) - set(trung)):
        if f in CO_DIEU_KIEN:
            try:
                ok, mo_ta = CO_DIEU_KIEN[f](fa[f], fb[f])
            except (KeyError, ValueError, IndexError) as e:
                ok, mo_ta = False, f"không đọc được như dạng của V10: {e!r}"
            if ok:
                in_(f"  khác được phép: {f} ({mo_ta})")
            else:
                loi(f"{f} ({mo_ta})")
        else:
            loi(f"{f}: khác từng byte ({fa[f].stat().st_size:,} B -> {fb[f].stat().st_size:,} B)")

    in_("\n3. Từng dòng log")
    them = so_log(a.v10 / TEN_LOG, a.v11 / TEN_LOG)
    in_ra = {m.group(1) for l in them if (m := re.match(re.escape(DAU_FILE) + r"([^ ,]+)", l))}
    for f in sorted(FILE_MOI.keys() - in_ra):
        loi(f"log không in tên file mới {f}")

    in_("\n4. Chuỗi kiểm")
    if {"tong_ket.json"} <= fa.keys() & fb.keys():
        ka, kb = doc_json(fa["tong_ket.json"])["kiem_v3"], doc_json(fb["tong_ket.json"])["kiem_v3"]
        n = sum(v is True for v in kb.values())
        in_(f"  V10 {sum(v is True for v in ka.values())} / {len(ka)} trùng; V11 {n} / {len(kb)} trùng")
        if not (ka == kb and n == len(kb) == 38):
            loi(f"chuỗi kiểm phải 38/38 và cùng phép kiểm như V10; khác ở {sorted(k for k in ka.keys() | kb.keys() if ka.get(k) != kb.get(k))}")

    in_("\n5. File mới của V11")
    for f in moi:
        in_(f"  {fb[f].stat().st_size:>13,} B  {f}")
    tong_a, tong_b = (sum(q.stat().st_size for q in x.values()) for x in (fa, fb))
    in_(f"  tổng file mới {sum(fb[f].stat().st_size for f in moi):,} B; out/ {tong_a:,} B -> {tong_b:,} B ({tong_b / 1e9:.3f} GB)")
    if tong_b >= TRAN_OUT:
        loi("out/ vượt 2 GB")
    kiem_file_moi(oa, ob, set(moi))

    in_("\nKẾT QUẢ: " + ("ĐẠT" if not LOI else f"KHÔNG ĐẠT, {len(LOI)} chỗ"))
    if a.ghi:
        a.ghi.parent.mkdir(parents=True, exist_ok=True)
        a.ghi.write_text("\n".join(DONG_IN) + "\n", encoding="utf-8")
        print("đã ghi", a.ghi)
    return 1 if LOI else 0


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    sys.exit(main())
