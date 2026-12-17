"""
hop_den.py -- Kiểm thử hộp đen giao diện (chương 3, mục kiểm thử hộp đen; theo mẫu "Black-box testing" của thầy Hùng).

Mỗi ca:
  - dữ liệu trước khi kiểm: in từ CSDL H2 bằng tools/kiem_thu/InDuLieuCsdl.java (chỉ chạy SELECT);
  - kết quả mong đợi của từng bước định trước từ dữ liệu: CSDL, và với danh sách gợi ý là phản hồi gọi thẳng
    Recommendation Service (không qua Spring, React). Ghi ra mong_doi.json TRƯỚC khi lái trình duyệt;
  - tools/demo_e2e/hop_den.mjs làm từng bước trên giao diện thật (React -> Spring Boot -> CSDL / FastAPI), ghi lại
    nội dung màn hình và ảnh sau mỗi bước;
  - dữ liệu sau khi kiểm: in lại đúng các bảng đó và so với lúc trước.
Câu chữ cố định của giao diện (tên ngàm, nhãn mức tương thích...) đọc từ frontend/src/chung/dinhDang.ts; câu báo lỗi
lấy đúng chữ đặc tả.

Các bước:
  0. Đóng gói Spring (mvn -o -q -DskipTests package), kiểm tools/demo_e2e đã cài.
  1. Bật FastAPI (Gói mô hình v3 seed 1), Spring (-Xmx512m, chỉ nghe 127.0.0.1), Vite (VITE_API_URL trỏ Spring).
  2. In dữ liệu trước, tính kết quả mong đợi mọi ca, ghi mong_doi.json. Dữ liệu dịch vụ lệch CSDL thì DỪNG.
  3. Lái trình duyệt các ca khi dịch vụ chạy; tắt FastAPI; lái ca "dịch vụ tắt".
  4. In dữ liệu sau, so; sinh docs/kiem_thu/hop_den/ (README.md, HDn.md, anh/).

Chạy (từ thư mục gốc repo; cần JDK 21+, Maven, Node; npm ci trong frontend/, npm install trong tools/demo_e2e/):
  ai\\.venv\\Scripts\\python.exe tools/kiem_thu/hop_den.py --label <nhãn> [--ghi-de-docs]
Kết quả: results/kiem_thu/hop_den_<nhãn>/ (thư mục mới): log, log FastAPI / Spring / Vite / trình duyệt, du_lieu.json,
mong_doi.json, trinh_duyet_*/thuc_te.json và ảnh, ket_qua.json.
"""

import argparse
import json
import os
import re
import shutil
import subprocess
import sys
import time
from datetime import datetime
from pathlib import Path

import httpx

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "ai" / "service"))
import check_demo as CD  # noqa: E402  (start_vite, kill, free_gb; CB.build, CB.start_spring; CS.start_server)

CB, CS, C, E = CD.CB, CD.CS, CD.C, CD.E
H2_JAR = Path.home() / ".m2" / "repository" / "com" / "h2database" / "h2" / "2.3.232" / "h2-2.3.232.jar"
TEP_H2 = "./results/csdl/du_lieu_csdl_v1/h2/camera_store"
IN_DU_LIEU = "tools/kiem_thu/InDuLieuCsdl.java"
HOP_DEN_MJS = ROOT / "tools" / "demo_e2e" / "hop_den.mjs"
DINH_DANG_TS = ROOT / "frontend" / "src" / "chung" / "dinhDang.ts"
DOCS = ROOT / "docs" / "kiem_thu" / "hop_den"
MAT_KHAU = "camera2026"     # mật khẩu demo chung của mọi tài khoản (nhóm chốt 15/12/2026)
MUC_M1 = ("compatible_with", "crops_sensor")
SO_GOI_Y = 10               # GDGoiY luôn xin 10 gợi ý (UC2)
SPRING_JVM = ("-Xmx512m",)
SPRING_EXTRA = ("--server.address=127.0.0.1",)

# Câu cố định theo đặc tả giao diện và hợp đồng câu lỗi (frontend/src/services/api.ts)
CAU_SAI_DANG_NHAP = "Tên đăng nhập hoặc mật khẩu không đúng."
CAU_DICH_VU_TAT = "Dịch vụ gợi ý đang tạm dừng, thử lại sau."
CAU_ONG_KHONG_CHAC = ("Ống kính này \"không chắc\" ngàm (ngàm đọc từ tên chưa chắc chắn) nên không có trong bảng "
                      "tương thích; hệ thống không xếp mức cho cặp này.")
CAU_LUAT_MAC_DINH = "Hai ngàm khác nhau. Bảng luật không có ngàm chuyển chính hãng cho cặp này."
CAU_LUAT = {"same_mount_lens_covers_body":
            "Ống kính và thân máy cùng ngàm. Vòng ảnh của ống kính bao phủ toàn bộ cảm biến."}
NUT_TRANG_CHU = ["Đăng nhập", "Tìm kiếm sản phẩm", "Kiểm tra ống kính lắp được"]
NUT_THANH_VIEN = ["Đăng xuất", "Tìm kiếm sản phẩm", "Kiểm tra ống kính lắp được",
                  "Xem sản phẩm được tư vấn", "Xem lịch sử đánh giá"]
QUAY_LAI = "Quay lại"

NHAN = {
    "tieu_de": "Màn hình", "nguoi_dung": "Thanh trên ghi", "nut": "Các nút", "o_nhap": "Các ô nhập",
    "bao_loi": "Hộp báo lỗi", "ten_dang_nhap": "Lời chào ghi tên", "danh_sach_than": "Thân máy",
    "so_ong_bi_an": "Dòng số ống kính bị ẩn", "goi_y": "Danh sách gợi ý", "san_pham": "Tên sản phẩm",
    "thong_tin": "Bảng thông tin", "cau_giai_thich": "Câu giải thích", "danh_sach_chon": "Danh sách kết quả tìm",
    "than_da_chon": "Thân máy đã chọn", "ong_da_chon": "Ống kính đã chọn", "muc_tom": "Kết luận",
    "muc_ma": "Mã mức", "muc_nghia": "Nghĩa của mức", "luat": "Dòng luật", "ma_luat": "Mã luật", "so_danh_gia": "Dòng số sản phẩm đã đánh giá",
    "danh_gia": "Bảng đánh giá",
}


# ---- đọc CSDL và câu chữ giao diện ----------------------------------------------------------------------------------

LOP_JAVA = None   # thư mục chứa InDuLieuCsdl.class (biên dịch một lần mỗi lần chạy, trong thư mục kết quả)


def bien_dich_in_du_lieu(thu_muc):
    global LOP_JAVA
    LOP_JAVA = thu_muc.relative_to(ROOT).as_posix()   # đường dẫn tương đối: java.exe đọc tham số theo bảng mã ANSI
    r = subprocess.run(["javac", "-encoding", "UTF-8", "-cp", str(H2_JAR), "-d", LOP_JAVA, IN_DU_LIEU], cwd=ROOT,
                       capture_output=True, text=True)
    if r.returncode != 0:
        sys.exit("DỪNG: biên dịch InDuLieuCsdl.java lỗi\n" + r.stdout + r.stderr)


def sql(cau):
    """cau: {tên: câu SELECT} -> {tên: {"cot": [...], "dong": [[...], ...]}}, đọc qua InDuLieuCsdl.java."""
    vao = "".join(f"{k}\t{' '.join(v.split())}\n" for k, v in cau.items())
    r = subprocess.run(["java", "-cp", str(H2_JAR) + os.pathsep + LOP_JAVA, "InDuLieuCsdl", TEP_H2], cwd=ROOT,
                       input=vao.encode("utf-8"), capture_output=True, timeout=300)
    if r.returncode != 0:
        sys.exit("DỪNG: InDuLieuCsdl lỗi\n" + r.stderr.decode("utf-8", "replace")[-3000:])
    kq = {}
    for dong in r.stdout.decode("utf-8").splitlines():
        j = json.loads(dong)
        kq[j["ten"]] = {"cot": j["cot"], "dong": j["dong"]}
    assert list(kq) == list(cau), (list(kq), list(cau))
    return kq


def ban_ghi(bang):
    return [dict(zip(bang["cot"], d)) for d in bang["dong"]]


def doc_dinh_dang():
    s = DINH_DANG_TS.read_text(encoding="utf-8")

    def bang(ten):
        m = re.search(r"const %s[^=]*= \{(.*?)\};" % ten, s, re.S)
        return dict(re.findall(r'(\w+): "([^"]*)"', m.group(1)))

    m = re.search(r"NGHIA_MUC[^=]*= \{(.*?)\n\};", s, re.S)
    muc = {k: {"tom": t, "nghia": n}
           for k, t, n in re.findall(r'(\w+): \{\s*tom: "([^"]*)",\s*nghia: "([^"]*)"', m.group(1))}
    d = {"ngam": bang("TEN_NGAM"), "kho": bang("TEN_KHO"), "loai": bang("TEN_LOAI"), "muc": muc}
    assert len(d["loai"]) == 4 and len(d["muc"]) == 5 and "nikon_f" in d["ngam"], d
    return d


DD = None   # câu chữ của dinhDang.ts, nạp trong main


def ten_ngam(ma):
    return "chưa xác định" if not ma else DD["ngam"].get(ma, ma)


def ten_kho(ma):
    return None if not ma else DD["kho"].get(ma, ma)


def so_js(x):
    """Số như JavaScript in ra: 35.0 -> "35", 1.8 -> "1.8"."""
    if x is None:
        return "null"
    x = float(x)
    return str(int(x)) if x.is_integer() else repr(x)


def khoang_so(a, b, don_vi, tien_to=""):
    return f"{tien_to}{so_js(a)}{don_vi}" if a == b else f"{tien_to}{so_js(a)}–{so_js(b)}{don_vi}"


def ngay(iso):
    """Ngày theo giờ UTC, dạng dd/mm/yyyy (như ô Ngày đánh giá)."""
    return datetime.fromisoformat(iso.replace("Z", "+00:00")).strftime("%d/%m/%Y")


# ---- câu SELECT dùng chung ---------------------------------------------------------------------------------------------

COT_SP = ('s.id AS "id", s.asin AS "asin", s.ten AS "ten", s.loai AS "loai", s.ngam AS "ngam", '
          's.khoCamBien AS "khoCamBien", s.laMayPhim AS "laMayPhim", s.ngamKhongChac AS "ngamKhongChac", '
          's.tieuCuNhoNhat AS "tieuCuNhoNhat", s.tieuCuLonNhat AS "tieuCuLonNhat", '
          's.khauDoTaiTieuCuNhoNhat AS "khauDoTaiTieuCuNhoNhat", s.khauDoTaiTieuCuLonNhat AS "khauDoTaiTieuCuLonNhat", '
          's.danhMuc AS "danhMuc", '
          '(EXISTS (SELECT 1 FROM tblTuongThich a WHERE a.idThanMay = s.id) OR '
          'EXISTS (SELECT 1 FROM tblTuongThich b WHERE b.idOngKinh = s.id)) AS "trongMaTran", '
          "(SELECT COUNT(*) FROM tblTuongThich c WHERE c.idThanMay = s.id AND c.muc IN ('compatible_with', "
          "'crops_sensor')) AS \"soOngM1\"")


def cau_thanh_vien(ten):
    return (f'SELECT id AS "id", tenDangNhap AS "tenDangNhap", LEFT(matKhau, 20) || \'…\' AS "matKhau (20 ký tự đầu)" '
            f"FROM tblThanhVien WHERE tenDangNhap = '{ten}'")


def cau_danh_gia(id_tv):
    return ('SELECT d.id AS "id", d.idThanhVien AS "idThanhVien", d.idSanPham AS "idSanPham", s.ten AS "ten", '
            's.loai AS "loai", s.ngam AS "ngam", d.soSao AS "soSao", d.thoiDiem AS "thoiDiem" '
            f"FROM tblDanhGia d JOIN tblSanPham s ON s.id = d.idSanPham WHERE d.idThanhVien = {id_tv} ORDER BY d.id")


def cau_san_pham(ids):
    return f"SELECT {COT_SP} FROM tblSanPham s WHERE s.id IN ({', '.join(map(str, ids))}) ORDER BY s.id"


def cau_muc_dich(ids):
    return ('SELECT p.id AS "id", p.idOngKinh AS "idOngKinh", m.ma AS "ma", m.ten AS "ten" FROM tblPhuHopMucDich p '
            f"JOIN tblMucDichChup m ON m.id = p.idMucDichChup WHERE p.idOngKinh IN ({', '.join(map(str, ids))}) "
            "ORDER BY p.id")


def cau_tim(tu_khoa, loai):
    dk = " ".join(f"AND LOWER(s.ten) LIKE '%{t}%'" for t in tu_khoa.lower().split())
    return f"SELECT {COT_SP} FROM tblSanPham s WHERE s.loai = '{loai}' {dk} ORDER BY s.id LIMIT 100"


def cau_dem_muc(ids):
    return ('SELECT idThanMay AS "idThanMay", muc AS "muc", COUNT(*) AS "soO" FROM tblTuongThich '
            f"WHERE idThanMay IN ({', '.join(map(str, ids))}) GROUP BY idThanMay, muc ORDER BY idThanMay, muc")


def cau_so_ong_bi_an(ids):
    """Số ống mà mọi thân trong ids đều không lắp trực tiếp được và không có ô unknown (QĐ 4-9, tính trên CSDL)."""
    return ('SELECT COUNT(*) AS "soOngBiAn" FROM (SELECT idOngKinh FROM tblTuongThich '
            f"WHERE idThanMay IN ({', '.join(map(str, ids))}) GROUP BY idOngKinh HAVING COUNT(*) = {len(ids)} "
            "AND SUM(CASE WHEN muc IN ('compatible_with', 'crops_sensor', 'unknown') THEN 1 ELSE 0 END) = 0) x")


# ---- kết quả mong đợi của các màn hình --------------------------------------------------------------------------------

def thong_tin_chi_tiet(sp, muc_dich):
    """Bảng thông tin GDChiTietSanPham mong đợi cho sản phẩm sp (dòng CSDL) và các mục đích chụp của nó."""
    d = {"Loại": DD["loai"][sp["loai"]], "Mã ASIN": sp["asin"]}
    if sp["loai"] in ("than", "ong"):
        d["Ngàm"] = ten_ngam(sp["ngam"]) + (" (không chắc chắn)" if sp["loai"] == "ong" and sp["ngamKhongChac"] else "")
        if ten_kho(sp["khoCamBien"]):
            d["Khổ cảm biến"] = ten_kho(sp["khoCamBien"])
    if sp["loai"] == "than" and sp["laMayPhim"]:
        d["Máy phim"] = "có"
    if sp["loai"] == "ong" and sp["tieuCuNhoNhat"] is not None:
        d["Tiêu cự"] = khoang_so(sp["tieuCuNhoNhat"], sp["tieuCuLonNhat"], " mm")
    if sp["loai"] == "ong" and sp["khauDoTaiTieuCuNhoNhat"] is not None:
        d["Khẩu độ lớn nhất"] = khoang_so(sp["khauDoTaiTieuCuNhoNhat"], sp["khauDoTaiTieuCuLonNhat"], "", "f/")
    if muc_dich:
        d["Phù hợp để chụp"] = ", ".join(m["ten"] for m in muc_dich)
    if sp["loai"] in ("than", "ong"):
        d["Trong bảng tương thích"] = "có" if sp["trongMaTran"] else "không"
    if sp["loai"] == "than":
        d["Số ống kính lắp trực tiếp được"] = str(sp["soOngM1"])
    if sp["danhMuc"]:
        d["Danh mục"] = sp["danhMuc"]
    return d


def thong_so_than_chon(sp):
    s = f"ngàm {ten_ngam(sp['ngam'])}" + (f", {ten_kho(sp['khoCamBien'])}" if ten_kho(sp["khoCamBien"]) else "")
    return s + (f" · lắp trực tiếp được {sp['soOngM1']} ống kính" if sp["trongMaTran"]
                else " · chưa có trong bảng tương thích")


def thong_so_ong_chon(sp):
    s = f"ngàm {ten_ngam(sp['ngam'])}" + (" (không chắc chắn)" if sp["ngamKhongChac"] else "")
    s += f", {ten_kho(sp['khoCamBien'])}" if ten_kho(sp["khoCamBien"]) else ""
    if sp["tieuCuNhoNhat"] is not None and sp["tieuCuLonNhat"] is not None:
        s += ", " + khoang_so(sp["tieuCuNhoNhat"], sp["tieuCuLonNhat"], " mm")
    return s


def b(lam, mo_ta, mong):
    return {"lam": lam, "mo_ta": mo_ta, "mong": [list(x) for x in mong]}


def b_mo_trang():
    return b({"lam": "mo_trang"}, "Mở ứng dụng",
             [("tieu_de", "bang", "Trang chủ"), ("nut", "bang", NUT_TRANG_CHU), ("nguoi_dung", "bang", None)])


def b_bam_dang_nhap():
    return b({"lam": "bam", "tp": "subDangNhap"}, "Bấm nút Đăng nhập",
             [("tieu_de", "bang", "Đăng nhập"), ("o_nhap", "bang", ["Tên đăng nhập", "Mật khẩu"]),
              ("nut", "bang", [QUAY_LAI, "Đăng nhập"])])


def b_nhap_dang_nhap(ten, mat_khau, dung):
    lam = {"lam": "nhap", "o": {"inTenDangNhap": ten, "inMatKhau": mat_khau}, "bam": "subDangNhap"}
    mo_ta = f"Nhập tên đăng nhập = {ten}, mật khẩu = {mat_khau} và bấm nút Đăng nhập"
    if dung:
        return b(lam, mo_ta, [("tieu_de", "bang", "Trang chính thành viên"), ("ten_dang_nhap", "bang", ten),
                              ("nguoi_dung", "bang", f"Thành viên: {ten}"), ("nut", "bang", NUT_THANH_VIEN)])
    return b(lam, mo_ta, [("tieu_de", "bang", "Đăng nhập"), ("bao_loi", "bang", CAU_SAI_DANG_NHAP),
                          ("nguoi_dung", "bang", None)])


def du_lieu_thanh_vien(fb, ten):
    """Dữ liệu trước của một thành viên và các số mong đợi tính từ CSDL; với fb (địa chỉ FastAPI) thì lấy cả gợi ý."""
    tv = ban_ghi(sql({"tv": cau_thanh_vien(ten)})["tv"])
    assert len(tv) == 1, f"không có {ten} trong tblThanhVien"
    id_tv = tv[0]["id"]
    dg = sql({"dg": cau_danh_gia(id_tv)})["dg"]
    than_ids = [r["idSanPham"] for r in ban_ghi(dg) if r["loai"] == "than"]
    cau = {"tblThanhVien": cau_thanh_vien(ten), "tblDanhGia (kèm tên, loại, ngàm của sản phẩm)": cau_danh_gia(id_tv)}
    if than_ids:
        cau["tblSanPham: thân máy trong lịch sử"] = cau_san_pham(than_ids)
        cau["tblTuongThich: số ô theo mức của mỗi thân"] = cau_dem_muc(than_ids)
    return id_tv, cau


def ca_goi_y(ma, ten, chi_tiet, fb, log):
    """MD1: đăng nhập đúng, xem 10 sản phẩm được tư vấn, (xem chi tiết một gợi ý có câu giải thích, quay lại)."""
    id_tv, cau = du_lieu_thanh_vien(fb, ten)
    d = sql(cau)
    dg = ban_ghi(d["tblDanhGia (kèm tên, loại, ngàm của sản phẩm)"])
    than = ban_ghi(d["tblSanPham: thân máy trong lịch sử"]) if "tblSanPham: thân máy trong lịch sử" in d else []
    ngoai = [t for t in than if not t["trongMaTran"]]
    so_an = 0
    if than and not ngoai:
        so_an = ban_ghi(sql({"x": cau_so_ong_bi_an([t["id"] for t in than])})["x"])[0]["soOngBiAn"]
    # gợi ý: gọi thẳng Recommendation Service, cùng tham số giao diện gửi (k = 10, exclude mặc định)
    r = httpx.get(fb + "/recommend", params={"user_id": id_tv, "k": SO_GOI_Y}, timeout=30).json()
    bd = httpx.get(fb + "/users/%d/bodies" % id_tv, timeout=30).json()
    lech = []
    if r["mask"]["n_lenses_blocked"] != so_an:
        lech.append(f"số ống bị ẩn: dịch vụ {r['mask']['n_lenses_blocked']}, CSDL {so_an}")
    if sorted(x["item_id"] for x in bd["bodies"]) != sorted(t["id"] for t in than):
        lech.append(f"thân máy: dịch vụ {[x['item_id'] for x in bd['bodies']]}, CSDL {[t['id'] for t in than]}")
    ids = [it["item_id"] for it in r["items"]]
    cau[f"tblSanPham: {len(ids)} sản phẩm dịch vụ gợi ý"] = cau_san_pham(ids)
    ong_ids = [it["item_id"] for it in r["items"] if it["type"] == "ong"] or [-1]
    cau["tblPhuHopMucDich: mục đích chụp của các ống kính được gợi ý"] = cau_muc_dich(ong_ids)
    d = sql(cau)
    sp = {x["id"]: x for x in ban_ghi(d[f"tblSanPham: {len(ids)} sản phẩm dịch vụ gợi ý"])}
    md = ban_ghi(d["tblPhuHopMucDich: mục đích chụp của các ống kính được gợi ý"])
    for it in r["items"]:
        if sp[it["item_id"]]["ten"] != it["title"] or sp[it["item_id"]]["loai"] != it["type"]:
            lech.append(f"sản phẩm {it['item_id']}: tên / loại của dịch vụ khác CSDL")
    if lech:
        log(f"  LỆCH giữa dịch vụ và CSDL ở {ma}: {lech}")
        sys.exit(f"DỪNG: dữ liệu dịch vụ lệch CSDL ở {ma}: {lech}")

    than_mong = [{"ten": t["ten"], "thong_so": f"Mã {t['id']} · Ngàm {ten_ngam(t['ngam'])}"
                  + (f", {ten_kho(t['khoCamBien'])}" if ten_kho(t["khoCamBien"]) else "")
                  + ("" if t["trongMaTran"] else " · chưa có trong bảng tương thích")} for t in than]
    if so_an > 0:
        cau_an = f"Đã loại {so_an} ống kính khỏi danh mục xét gợi ý."
    elif not than:
        cau_an = "Chưa lọc ống kính vì chưa có đánh giá thân máy."
    elif ngoai:
        # thứ tự máy theo dịch vụ trả (/users/{id}/bodies), giao diện nối tên theo thứ tự đó
        ten_ngoai = [x["title"] for x in bd["bodies"] if not x["in_matrix"]]
        cau_an = f"Chưa lọc ống kính vì {', '.join(ten_ngoai)} chưa có trong bảng tương thích."
    else:
        cau_an = "Không có ống kính nào phải ẩn."
    goi_y = [{"hang": f"{it['rank']:02d}", "nhan": DD["loai"][sp[it["item_id"]]["loai"]], "ten": sp[it["item_id"]]["ten"],
              "giai_thich": None if it["explanation"] is None else it["explanation"]["text"]
              + ("" if it["explanation"]["verified"] else " (câu chưa qua bước kiểm)")} for it in r["items"]]
    buoc = [b_mo_trang(), b_bam_dang_nhap(), b_nhap_dang_nhap(ten, MAT_KHAU, True),
            b({"lam": "bam", "tp": "subXemGoiY"}, "Bấm nút Xem sản phẩm được tư vấn",
              [("tieu_de", "bang", "Gợi ý dành cho bạn"), ("danh_sach_than", "tap", than_mong),
               ("so_ong_bi_an", "bang", cau_an), ("goi_y", "bang", goi_y)])]
    if chi_tiet:
        it = next(x for x in r["items"] if x["explanation"] is not None)
        s = sp[it["item_id"]]
        buoc.append(b({"lam": "bam_muc", "muc": "[data-tp=outsubDanhSachGoiY] > li", "khop": {".hang": f"{it['rank']:02d}"},
                       "nut": "button"},
                      f"Bấm nút Xem chi tiết ở sản phẩm hạng {it['rank']} (sản phẩm đầu tiên có câu giải thích)",
                      [("tieu_de", "bang", "Chi tiết sản phẩm"), ("san_pham", "bang", s["ten"]),
                       ("thong_tin", "bang", thong_tin_chi_tiet(s, [m for m in md if m["idOngKinh"] == s["id"]])),
                       ("cau_giai_thich", "bang", it["explanation"]["text"])]))
        buoc.append(b({"lam": "bam", "tp": "subQuayLai"}, "Bấm nút Quay lại",
                      [("tieu_de", "bang", "Gợi ý dành cho bạn"), ("goi_y", "bang", goi_y)]))
    phu = {"user_id": id_tv, "recommend": r, "bodies": bd, "so_ong_bi_an_csdl": so_an}
    log(f"  {ma}: {ten} (id {id_tv}), {len(dg)} đánh giá, {len(than)} thân ({len(ngoai)} ngoài bảng), số ống bị ẩn "
        f"CSDL {so_an} = dịch vụ {r['mask']['n_lenses_blocked']}, {len(r['items'])} gợi ý, "
        f"{sum(x['explanation'] is not None for x in r['items'])} câu giải thích")
    return cau, buoc, phu


def ca_dang_nhap_sai(ma, ten, log):
    cau = {"tblThanhVien": cau_thanh_vien(ten)}
    assert sql(cau)["tblThanhVien"]["dong"], ten
    log(f"  {ma}: {ten}, mật khẩu sai")
    return cau, [b_mo_trang(), b_bam_dang_nhap(), b_nhap_dang_nhap(ten, "matkhausai", False)], {}


def man_lich_su(dg, than):
    ghi_chu = "Dùng để lọc ống kính" if all(t["trongMaTran"] for t in than) else "Chưa lọc ống kính"
    rows = [[str(i + 1), r["ten"] or "(sản phẩm không có tên)",
             DD["loai"][r["loai"]] + ("\n" + ghi_chu if r["loai"] == "than" else ""),
             "★" * r["soSao"] + "☆" * (5 - r["soSao"]), ngay(r["thoiDiem"])] for i, r in enumerate(dg)]
    tm = {t["id"]: t for t in than}
    than_mong = [{"ten": r["ten"], "thong_so": f"Mã {r['idSanPham']} · Ngàm {ten_ngam(r['ngam'])}"
                  + ("" if tm[r["idSanPham"]]["trongMaTran"] else " · chưa có trong bảng tương thích")}
                 for r in dg if r["loai"] == "than"]
    return [("tieu_de", "bang", "Lịch sử đánh giá"), ("danh_sach_than", "bang", than_mong),
            ("so_danh_gia", "bang", f"{len(dg)} sản phẩm đã đánh giá"), ("danh_gia", "bang", rows)]


def ca_dich_vu_tat(ma, ten, log):
    """MD1 khi Recommendation Service tắt: báo lỗi; chức năng đọc CSDL (lịch sử đánh giá) vẫn chạy."""
    id_tv, cau = du_lieu_thanh_vien(None, ten)
    d = sql(cau)
    dg = ban_ghi(d["tblDanhGia (kèm tên, loại, ngàm của sản phẩm)"])
    than = ban_ghi(d.get("tblSanPham: thân máy trong lịch sử", {"cot": [], "dong": []}))
    buoc = [b_mo_trang(), b_bam_dang_nhap(), b_nhap_dang_nhap(ten, MAT_KHAU, True),
            b({"lam": "bam", "tp": "subXemGoiY"}, "Bấm nút Xem sản phẩm được tư vấn",
              [("tieu_de", "bang", "Gợi ý dành cho bạn"), ("bao_loi", "bang", CAU_DICH_VU_TAT),
               ("nut", "bang", [QUAY_LAI, "Thử lại"]), ("goi_y", "bang", [])]),
            b({"lam": "bam", "tp": "subQuayLai"}, "Bấm nút Quay lại",
              [("tieu_de", "bang", "Trang chính thành viên"), ("ten_dang_nhap", "bang", ten)]),
            b({"lam": "bam", "tp": "subXemLichSu"}, "Bấm nút Xem lịch sử đánh giá", man_lich_su(dg, than))]
    log(f"  {ma}: {ten} (id {id_tv}), dịch vụ tắt; lịch sử {len(dg)} đánh giá")
    return cau, buoc, {"user_id": id_tv}


def ca_tuong_thich(ma, tu_khoa_than, id_than, tu_khoa_ong, id_ong, log):
    """MD2: Khách chọn thân, chọn ống, xem mức tương thích, kiểm tra ống khác."""
    cau = {f"tblSanPham: thân máy có tên chứa \"{tu_khoa_than}\"": cau_tim(tu_khoa_than, "than"),
           f"tblSanPham: ống kính có tên chứa \"{tu_khoa_ong}\"": cau_tim(tu_khoa_ong, "ong"),
           f"tblTuongThich: ô ({id_than}, {id_ong})":
               'SELECT id AS "id", idThanMay AS "idThanMay", idOngKinh AS "idOngKinh", muc AS "muc", maLuat AS "maLuat" '
               f"FROM tblTuongThich WHERE idThanMay = {id_than} AND idOngKinh = {id_ong}",
           f"tblTuongThich: ống {id_ong} có trong ma trận không":
               f'SELECT COUNT(*) AS "soO" FROM tblTuongThich WHERE idOngKinh = {id_ong}'}
    d = sql(cau)
    ds_than = ban_ghi(d[f"tblSanPham: thân máy có tên chứa \"{tu_khoa_than}\""])
    ds_ong = ban_ghi(d[f"tblSanPham: ống kính có tên chứa \"{tu_khoa_ong}\""])
    o = ban_ghi(d[f"tblTuongThich: ô ({id_than}, {id_ong})"])
    than = next(t for t in ds_than if t["id"] == id_than)
    ong = next(t for t in ds_ong if t["id"] == id_ong)
    # tên dùng để bấm phải duy nhất trong danh sách
    assert sum(t["ten"] == than["ten"] for t in ds_than) == 1 and sum(t["ten"] == ong["ten"] for t in ds_ong) == 1
    chon_ong = [("tieu_de", "bang", "Kiểm tra ống kính lắp được: chọn ống kính"), ("than_da_chon", "bang", than["ten"]),
                ("danh_sach_chon", "bang", [{"ten": t["ten"], "thong_so": thong_so_ong_chon(t)} for t in ds_ong])]
    if o:
        muc, luat = o[0]["muc"], o[0]["maLuat"]
        ket = [("tieu_de", "bang", "Kết quả kiểm tra ống kính lắp được"), ("than_da_chon", "bang", than["ten"]),
               ("ong_da_chon", "bang", ong["ten"]), ("muc_tom", "bang", DD["muc"][muc]["tom"]),
               ("muc_ma", "bang", muc), ("muc_nghia", "bang", None if DD["muc"][muc]["nghia"] == DD["muc"][muc]["tom"].lower() else DD["muc"][muc]["nghia"]),
               ("ma_luat", "bang", luat or "mặc định"), ("luat", "bang", CAU_LUAT[luat] if luat else CAU_LUAT_MAC_DINH), ("bao_loi", "bang", None)]
    else:
        assert ong["ngamKhongChac"] and not ong["trongMaTran"], "ca này dành cho ống \"không chắc\" ngàm"
        ket = [("tieu_de", "bang", "Kết quả kiểm tra ống kính lắp được"), ("than_da_chon", "bang", than["ten"]),
               ("ong_da_chon", "bang", ong["ten"]), ("bao_loi", "bang", CAU_ONG_KHONG_CHAC), ("muc_ma", "bang", None)]
    buoc = [b_mo_trang(),
            b({"lam": "bam", "tp": "subKiemTraLapDuoc"}, "Bấm nút Kiểm tra ống kính lắp được",
              [("tieu_de", "bang", "Kiểm tra ống kính lắp được: chọn thân máy"), ("o_nhap", "bang", ["Tên thân máy"]),
               ("danh_sach_chon", "bang", [])]),
            b({"lam": "nhap", "o": {"inTuKhoa": tu_khoa_than}, "bam": "subTim"},
              f"Nhập tên thân máy = {tu_khoa_than} và bấm nút Tìm",
              [("danh_sach_chon", "bang", [{"ten": t["ten"], "thong_so": thong_so_than_chon(t)} for t in ds_than])]),
            b({"lam": "bam_muc", "muc": ".danh-sach-chon > li", "khop": {"strong": than["ten"]}, "nut": "button"},
              f"Bấm thân máy {than['ten']}",
              [("tieu_de", "bang", "Kiểm tra ống kính lắp được: chọn ống kính"), ("than_da_chon", "bang", than["ten"]),
               ("o_nhap", "bang", ["Tên ống kính"]), ("danh_sach_chon", "bang", [])]),
            b({"lam": "nhap", "o": {"inTuKhoa": tu_khoa_ong}, "bam": "subTim"},
              f"Nhập tên ống kính = {tu_khoa_ong} và bấm nút Tìm", chon_ong),
            b({"lam": "bam_muc", "muc": ".danh-sach-chon > li", "khop": {"strong": ong["ten"]}, "nut": "button"},
              f"Bấm ống kính {ong['ten']}", ket),
            b({"lam": "bam", "tp": "subKiemTraTiep"}, "Bấm nút Kiểm tra ống kính khác", chon_ong)]
    log(f"  {ma}: thân {id_than}, ống {id_ong}: {len(ds_than)} thân, {len(ds_ong)} ống khớp từ khóa; ô "
        f"{o[0] if o else 'không có'}")
    return cau, buoc, {}


def ca_lich_su(ma, ten, log):
    """MD3: đăng nhập, xem lịch sử đánh giá, mở chi tiết thân máy đầu tiên, quay lại."""
    id_tv, cau = du_lieu_thanh_vien(None, ten)
    d = sql(cau)
    dg = ban_ghi(d["tblDanhGia (kèm tên, loại, ngàm của sản phẩm)"])
    than = ban_ghi(d["tblSanPham: thân máy trong lịch sử"])
    t0 = next(r for r in dg if r["loai"] == "than")
    s = next(t for t in than if t["id"] == t0["idSanPham"])
    assert sum(r["ten"] == s["ten"] for r in dg) == 1
    man = man_lich_su(dg, than)
    buoc = [b_mo_trang(), b_bam_dang_nhap(), b_nhap_dang_nhap(ten, MAT_KHAU, True),
            b({"lam": "bam", "tp": "subXemLichSu"}, "Bấm nút Xem lịch sử đánh giá", man),
            b({"lam": "bam_muc", "muc": "[data-tp=outsubDanhSachDanhGia] tbody tr", "khop": {"button.lien-ket": s["ten"]},
               "nut": "button.lien-ket"}, f"Bấm tên sản phẩm {s['ten']}",
              [("tieu_de", "bang", "Chi tiết sản phẩm"), ("san_pham", "bang", s["ten"]),
               ("thong_tin", "bang", thong_tin_chi_tiet(s, [])), ("cau_giai_thich", "bang", None)]),
            b({"lam": "bam", "tp": "subQuayLai"}, "Bấm nút Quay lại", man)]
    log(f"  {ma}: {ten} (id {id_tv}), {len(dg)} đánh giá, {len(than)} thân; mở chi tiết {s['id']}")
    return cau, buoc, {"user_id": id_tv}


# ---- so sánh và viết tài liệu -------------------------------------------------------------------------------------------

def khop(kieu, mong, thuc):
    if kieu == "bang":
        return mong == thuc
    if kieu == "tap":
        k = lambda x: json.dumps(x, sort_keys=True, ensure_ascii=False)  # noqa: E731
        return thuc is not None and sorted(map(k, mong)) == sorted(map(k, thuc))
    raise ValueError(kieu)


def chu(v):
    """Giá trị ngắn để ghi trong ô bảng."""
    if v is None:
        return "không có"
    if isinstance(v, str):
        return f"“{v}”" if v else "“” (trống)"
    if isinstance(v, list) and all(isinstance(x, str) for x in v):
        return ", ".join(f"“{x}”" for x in v) if v else "không có"
    if isinstance(v, list):
        return f"{len(v)} mục" if v else "không có mục nào"
    if isinstance(v, dict):
        return f"{len(v)} dòng"
    return str(v)


def o_md(s):
    return str(s).replace("|", "\\|").replace("\n", " ")


def bang_md(bang):
    if not bang["dong"]:
        return "_(không có dòng nào)_\n"
    dong = ["| " + " | ".join(o_md(c) for c in bang["cot"]) + " |", "|" + "---|" * len(bang["cot"])]
    for d in bang["dong"]:
        dong.append("| " + " | ".join("NULL" if x is None else str(x).upper() if isinstance(x, bool) else o_md(x)
                                      for x in d) + " |")
    return "\n".join(dong) + "\n"


def chi_tiet_md(so, truong, kieu, mong, thuc):
    """Bảng so từng mục của một trường dạng danh sách / bảng."""
    def mo(x):
        if isinstance(x, dict):
            return "; ".join(f"{k}: {v}" for k, v in x.items() if v is not None) or "trống"
        if isinstance(x, list):
            return " · ".join(map(str, x))
        return str(x)

    out = [f"**Bước {so}, {NHAN[truong].lower()}**" + (" (không xét thứ tự)" if kieu == "tap" else "") + "\n",
           "| TT | Mong đợi | Thực tế | Khớp |", "|---|---|---|---|"]
    if isinstance(mong, dict):
        thuc = thuc or {}
        for k in list(mong) + [k for k in thuc if k not in mong]:
            out.append(f"| {o_md(k)} | {o_md(mong.get(k, '(không có)'))} | {o_md(thuc.get(k, '(không có)'))} | "
                       f"{'có' if mong.get(k) == thuc.get(k) else 'KHÔNG'} |")
    else:
        thuc = thuc or []
        if kieu == "tap":
            k = lambda x: json.dumps(x, sort_keys=True, ensure_ascii=False)  # noqa: E731
            mong, thuc = sorted(mong, key=k), sorted(thuc, key=k)
        for i in range(max(len(mong), len(thuc))):
            m = mong[i] if i < len(mong) else None
            t = thuc[i] if i < len(thuc) else None
            out.append(f"| {i + 1} | {o_md(mo(m)) if m is not None else '(không có)'} | "
                       f"{o_md(mo(t)) if t is not None else '(không có)'} | {'có' if m == t else 'KHÔNG'} |")
    return "\n".join(out) + "\n"


def viet_ca(ca, thuc_ca, sau_giong, du_lieu_truoc, meta):
    """Trả (nội dung Markdown, đạt?)."""
    dong = [f"# {ca['ma']}. {ca['ten']}", "",
            f"- Module: {ca['module']}. Use case: {ca['use_case']}.",
            f"- Lần chạy: `{meta['thu_muc']}` (commit `{meta['commit']}`, {meta['trinh_duyet']}). Kết quả mong đợi "
            f"định trước lúc {meta['luc_mong_doi']} (`mong_doi.json`), trình duyệt chạy lúc {meta['luc_chay'][ca['ma']]}.",
            f"- Mục đích: {ca['muc_dich']}", "", "## Dữ liệu trước khi kiểm thử", "",
            "In từ CSDL H2 bằng `tools/kiem_thu/InDuLieuCsdl.java` ngay trước khi chạy.", ""]
    for ten, bang in du_lieu_truoc.items():
        dong += [f"**{ten}**", "", bang_md(bang)]
    if ca.get("ghi_chu_du_lieu"):
        dong += [ca["ghi_chu_du_lieu"], ""]
    dong += ["## Kịch bản và kết quả", "", "| Bước | Thao tác | Kết quả mong đợi | Kết quả thực tế | Đạt |",
             "|---|---|---|---|---|"]
    dat_ca, chi_tiet, anh = True, [], []
    buoc_thuc = {x["so"]: x for x in thuc_ca["buoc"]}
    for i, bc in enumerate(ca["buoc"], 1):
        t = buoc_thuc.get(i)
        if t is None or "loi" in t:
            dat_ca = False
            dong.append(f"| {i} | {o_md(bc['mo_ta'])} | | {'không làm được: ' + o_md(t['loi']) if t else 'không chạy tới'} "
                        "| KHÔNG |")
            continue
        mh = t["man_hinh"]
        mong_o, thuc_o, dat = [], [], True
        for truong, kieu, gia_tri in bc["mong"]:
            ok = khop(kieu, gia_tri, mh.get(truong))
            dat &= ok
            mong_o.append(f"{NHAN[truong]}: {chu(gia_tri)}")
            thuc_o.append(f"{NHAN[truong]}: {chu(mh.get(truong))}" + ("" if ok else " **(khác)**"))
            if isinstance(gia_tri, dict) or (isinstance(gia_tri, list) and gia_tri
                                             and not all(isinstance(x, str) for x in gia_tri)):
                chi_tiet.append(chi_tiet_md(i, truong, kieu, gia_tri, mh.get(truong)))
        dat_ca &= dat
        dong.append(f"| {i} | {o_md(bc['mo_ta'])} | {o_md('; '.join(mong_o))} | {o_md('; '.join(thuc_o))} | "
                    f"{'Đạt' if dat else 'KHÔNG'} |")
        anh.append((i, t["anh"]))
    if chi_tiet:
        dong += ["", "### So từng mục", ""] + chi_tiet
    loi_trang = [x for x in thuc_ca["loi_console"] if x.startswith("pageerror")]
    dat_ca &= not loi_trang
    api = ", ".join(f"{x['lenh']} {x['duong_dan']} → {x['trang_thai']}" for x in thuc_ca["yeu_cau_api"])
    dong += ["", f"Yêu cầu trình duyệt gửi tới Spring Boot: {api or 'không có'}.",
             f"Lỗi JavaScript trên trang: {'; '.join(loi_trang) if loi_trang else 'không có'}."
             + (f" Thông báo lỗi console (trình duyệt tự ghi khi máy chủ trả mã lỗi HTTP): "
                f"{len(thuc_ca['loi_console']) - len(loi_trang)}." if len(thuc_ca["loi_console"]) > len(loi_trang)
                else ""), "", "## Ảnh màn hình", ""]
    for i, tep in anh:
        dong += [f"Bước {i}: {ca['buoc'][i - 1]['mo_ta']}", "", f"![Bước {i}](anh/{tep})", ""]
    dong += ["## Dữ liệu sau khi kiểm thử", ""]
    if sau_giong:
        dong += ["Không bảng nào thay đổi: script in lại các bảng ở mục dữ liệu trước ngay sau khi chạy và so từng dòng, "
                 "giống hệt (mọi chức năng trong ca chỉ đọc dữ liệu).", ""]
    else:
        dat_ca = False
        dong += ["**Dữ liệu sau KHÁC dữ liệu trước**, xem `du_lieu.json` của lần chạy.", ""]
    dong += [f"## Kết luận: {'Đạt' if dat_ca else 'KHÔNG ĐẠT'}", ""]
    return "\n".join(dong), dat_ca


def chay_trinh_duyet(cac_ca, web, thu_muc, log):
    thu_muc.mkdir()
    tep = thu_muc / "cac_ca.json"
    tep.write_text(json.dumps([{"ma": c["ma"], "buoc": [x["lam"] for x in c["buoc"]]} for c in cac_ca],
                              ensure_ascii=False, indent=1), encoding="utf-8")
    node = shutil.which("node")
    cmd = [node, str(HOP_DEN_MJS), "--web", web, "--ca", str(tep), "--out", str(thu_muc)]
    log(f"trình duyệt: {len(cac_ca)} ca ({', '.join(c['ma'] for c in cac_ca)}), node {HOP_DEN_MJS.name}")
    luc = time.strftime("%Y-%m-%d %H:%M:%S")
    r = subprocess.run(cmd, cwd=ROOT, capture_output=True, text=True, encoding="utf-8", timeout=900)
    (thu_muc / "trinh_duyet.log").write_text(r.stdout + r.stderr, encoding="utf-8")
    for line in r.stdout.splitlines():
        log("  | " + line)
    if r.returncode != 0:
        log(r.stderr[-3000:])
        sys.exit("DỪNG: hop_den.mjs lỗi")
    return json.loads((thu_muc / "thuc_te.json").read_text(encoding="utf-8")), luc


def main():
    global DD
    ap = argparse.ArgumentParser()
    ap.add_argument("--label", required=True)
    ap.add_argument("--emb-dir", default="results/service/emb_v3_s1_goi")
    ap.add_argument("--fastapi-port", type=int, default=8061)
    ap.add_argument("--spring-port", type=int, default=8098)
    ap.add_argument("--vite-port", type=int, default=5173)   # đúng cors.allowed-origins mặc định của Spring
    ap.add_argument("--ghi-de-docs", action="store_true", help="xóa docs/kiem_thu/hop_den/ cũ rồi ghi lại")
    a = ap.parse_args()
    run_dir = ROOT / "results" / "kiem_thu" / f"hop_den_{a.label}"
    run_dir.mkdir(parents=True, exist_ok=False)
    if DOCS.exists() and not a.ghi_de_docs:
        sys.exit(f"DỪNG: {DOCS} đã có; thêm --ghi-de-docs để ghi lại")
    tag = E.now_tag()
    log = E.Log(run_dir / f"hop_den_{tag}.log")
    gs = E.git_state()
    log(f"hop_den | git {gs} | script sha256 {E.sha256(__file__)} | hop_den.mjs sha256 "
        f"{E.sha256(HOP_DEN_MJS)} | RAM trống {CD.free_gb()} GB")
    assert H2_JAR.exists(), f"không thấy {H2_JAR} (chạy mvn package một lần cho Maven tải h2)"
    assert (ROOT / "tools" / "demo_e2e" / "node_modules" / "playwright-core").exists(), "npm install trong tools/demo_e2e/"
    DD = doc_dinh_dang()
    bien_dich_in_du_lieu(run_dir / "lop_java")
    CB.build(log)
    meta_emb = json.loads((ROOT / a.emb_dir / "meta.json").read_text(encoding="utf-8"))
    fp, fbase, h = CS.start_server(a.emb_dir, a.fastapi_port, run_dir / f"serve_{tag}.log", log)
    assert h["best_pt_sha256"] == meta_emb["best_pt_sha256"] and h["seed"] == 1
    sp = vp = None
    try:
        sp, _, sbase = CB.start_spring(a.spring_port, fbase, run_dir / f"spring_{tag}.log", log, SPRING_JVM,
                                       SPRING_EXTRA)
        vp, _, web = CD.start_vite(a.vite_port, sbase + "/api", run_dir / f"vite_{tag}.log", log)

        log("bước 2: dữ liệu trước và kết quả mong đợi")
        dinh_nghia = [
            ("HD1", "MD1", "UC1 Đăng nhập, UC2 Xem sản phẩm được tư vấn, UC6 Xem chi tiết sản phẩm",
             "Thành viên tv409 đăng nhập đúng, xem 10 sản phẩm được tư vấn và chi tiết một gợi ý",
             "kiểm luồng chính của MD1: thân máy dùng để lọc, số ống kính bị ẩn, 10 gợi ý đúng thứ tự dịch vụ trả, "
             "câu giải thích hiện nguyên văn, chi tiết sản phẩm đọc từ CSDL.",
             lambda: ca_goi_y("HD1", "tv409", True, fbase, log)),
            ("HD2", "MD1", "UC1 Đăng nhập", "Đăng nhập sai mật khẩu",
             "đúng tên đăng nhập nhưng sai mật khẩu thì báo lỗi, không vào trang thành viên.",
             lambda: ca_dang_nhap_sai("HD2", "tv409", log)),
            ("HD3", "MD1", "UC1 Đăng nhập, UC2 Xem sản phẩm được tư vấn",
             "Thành viên tv1476 có thân máy chưa có trong bảng tương thích",
             "người có một thân máy ngoài bảng tương thích thì hệ thống không ẩn ống kính nào (QĐ 4-9) và nói rõ lý do.",
             lambda: ca_goi_y("HD3", "tv1476", False, fbase, log)),
            ("HD5", "MD2", "UC5 Kiểm tra ống kính lắp được với thân máy (gồm Chọn thân máy, Chọn ống kính)",
             "Nikon D3100 với ống Nikon AF-S DX 35mm f/1.8G",
             "cặp cùng ngàm: hiện mức lắp được và luật quyết định mức; nút Kiểm tra ống kính khác quay về danh sách ống.",
             lambda: ca_tuong_thich("HD5", "d3100", 9022, "nikon 35mm 1.8g", 13212, log)),
            ("HD6", "MD2", "UC5 Kiểm tra ống kính lắp được với thân máy (gồm Chọn thân máy, Chọn ống kính)",
             "Nikon D3100 với ống Canon EF 24-70mm f/4L",
             "cặp khác ngàm không có luật nào khớp: hiện mức không lắp được và câu mức mặc định.",
             lambda: ca_tuong_thich("HD6", "d3100", 9022, "canon ef 24-70mm f/4", 13448, log)),
            ("HD7", "MD2", "UC5 Kiểm tra ống kính lắp được với thân máy (gồm Chọn thân máy, Chọn ống kính)",
             "Nikon D3100 với ống Sigma 14mm f/2.8 có ngàm \"không chắc\"",
             "ống không có trong bảng tương thích vì ngàm đọc từ tên chưa chắc: báo rõ lý do, không xếp mức.",
             lambda: ca_tuong_thich("HD7", "d3100", 9022, "sigma 14mm", 118, log)),
            ("HD8", "MD3", "UC1 Đăng nhập, UC3 Xem lịch sử đánh giá, UC6 Xem chi tiết sản phẩm",
             "Thành viên tv409 xem lịch sử đánh giá",
             "bảng đánh giá đúng tblDanhGia (sản phẩm, loại, số sao, ngày), thân máy dùng để lọc ống kính, chi tiết sản phẩm.",
             lambda: ca_lich_su("HD8", "tv409", log)),
            ("HD9", "MD3", "UC1 Đăng nhập, UC3 Xem lịch sử đánh giá, UC6 Xem chi tiết sản phẩm",
             "Thành viên tv47 (hai thân máy) xem lịch sử đánh giá",
             "như HD8 với người có hai thân máy.",
             lambda: ca_lich_su("HD9", "tv47", log)),
            ("HD4", "MD1", "UC1 Đăng nhập, UC2 Xem sản phẩm được tư vấn, UC3 Xem lịch sử đánh giá",
             "Recommendation Service tắt",
             "khi dịch vụ gợi ý tắt: đăng nhập vẫn được (CSDL), màn hình gợi ý báo lỗi rõ ràng có nút Thử lại, "
             "lịch sử đánh giá (CSDL) vẫn xem được.",
             lambda: ca_dich_vu_tat("HD4", "tv409", log)),
        ]
        cac_ca = []
        for ma, module, uc, ten, muc_dich, f in dinh_nghia:
            cau, buoc, phu = f()
            cac_ca.append({"ma": ma, "module": module, "use_case": uc, "ten": ten, "muc_dich": muc_dich, "cau": cau,
                           "buoc": buoc, "phu": phu})
        truoc = {c["ma"]: sql(c["cau"]) for c in cac_ca}
        tong_cau = {t: f'SELECT COUNT(*) AS "soDong" FROM {t}' for t in
                    ("tblThanhVien", "tblSanPham", "tblMucDichChup", "tblPhuHopMucDich", "tblDanhGia", "tblTuongThich")}
        tong_truoc = sql(tong_cau)
        luc_mong_doi = time.strftime("%Y-%m-%d %H:%M:%S")
        (run_dir / "mong_doi.json").write_text(json.dumps(
            {"luc": luc_mong_doi, "ca": [{k: c[k] for k in ("ma", "module", "use_case", "ten", "buoc", "phu")}
                                         for c in cac_ca]}, ensure_ascii=False, indent=1), encoding="utf-8")
        log(f"đã ghi mong_doi.json lúc {luc_mong_doi}; số dòng 6 bảng: "
            f"{ {t: v['dong'][0][0] for t, v in tong_truoc.items()} }")

        log("bước 3: lái trình duyệt khi mọi dịch vụ chạy")
        thuc, luc_chay = {}, {}
        tt1, l1 = chay_trinh_duyet([c for c in cac_ca if c["ma"] != "HD4"], web, run_dir / "trinh_duyet_1", log)
        trinh_duyet = tt1["trinh_duyet"]
        for c in tt1["ca"]:
            thuc[c["ma"]], luc_chay[c["ma"]] = (c, run_dir / "trinh_duyet_1"), l1
        log("tắt FastAPI cho ca HD4")
        CD.kill(fp)
        fp = None
        tt2, l2 = chay_trinh_duyet([c for c in cac_ca if c["ma"] == "HD4"], web, run_dir / "trinh_duyet_2", log)
        for c in tt2["ca"]:
            thuc[c["ma"]], luc_chay[c["ma"]] = (c, run_dir / "trinh_duyet_2"), l2

        log("bước 4: dữ liệu sau")
        sau = {c["ma"]: sql(c["cau"]) for c in cac_ca}
        tong_sau = sql(tong_cau)
    finally:
        for p in (fp, sp, vp):
            if p is not None:
                CD.kill(p)
        log(f"đã tắt mọi tiến trình đã bật; RAM trống {CD.free_gb()} GB")

    (run_dir / "du_lieu.json").write_text(json.dumps({"truoc": truoc, "sau": sau, "tong_truoc": tong_truoc,
                                                      "tong_sau": tong_sau}, ensure_ascii=False, indent=1),
                                          encoding="utf-8")
    if DOCS.exists():
        shutil.rmtree(DOCS)
    (DOCS / "anh").mkdir(parents=True)
    meta = {"thu_muc": run_dir.relative_to(ROOT).as_posix(), "commit": gs["commit"][:7] + (" (cây có sửa chưa commit)" if gs["dirty"] else ""), "trinh_duyet": trinh_duyet,
            "luc_mong_doi": luc_mong_doi, "luc_chay": luc_chay}
    ket_qua, muc_luc = {}, []
    for i, c in enumerate(sorted(cac_ca, key=lambda x: int(x["ma"][2:])), 1):
        tc, thu_muc = thuc[c["ma"]]
        md, dat = viet_ca(c, tc, truoc[c["ma"]] == sau[c["ma"]], truoc[c["ma"]], meta)
        (DOCS / f"{c['ma']}.md").write_text(md, encoding="utf-8", newline="\n")
        for x in tc["buoc"]:
            if "anh" in x:
                shutil.copy2(thu_muc / "anh" / x["anh"], DOCS / "anh" / x["anh"])
        ket_qua[c["ma"]] = dat
        muc_luc.append(f"| {i} | {c['module']} | [{c['ma']}]({c['ma']}.md) {c['ten']} | {c['use_case']} | "
                       f"{'Đạt' if dat else 'KHÔNG ĐẠT'} |")
        log(f"  {c['ma']}: {'Đạt' if dat else 'KHÔNG ĐẠT'}")
    tong_giong = tong_truoc == tong_sau
    readme = ["# Kiểm thử hộp đen", "",
              f"Sinh bởi `tools/kiem_thu/hop_den.py` (lần chạy `{meta['thu_muc']}`, commit `{meta['commit']}`, "
              f"{trinh_duyet}). Không sửa tay: sửa script hoặc giao diện rồi chạy lại.", "",
              "Mỗi ca ghi: dữ liệu trước khi kiểm (in từ CSDL), bảng bước | kết quả mong đợi | kết quả thực tế, ảnh màn "
              "hình từng bước, dữ liệu sau khi kiểm. Kết quả mong đợi định trước từ dữ liệu (CSDL; danh sách gợi ý lấy "
              "từ phản hồi gọi thẳng Recommendation Service) và ghi ra tệp trước khi lái trình duyệt. Trình duyệt thật "
              "(Edge, Playwright) bấm và gõ như người dùng; script đọc lại chữ trên màn hình để so.", "",
              "| No. | Module | Ca kiểm thử | Use case | Kết quả |", "|---|---|---|---|---|", *muc_luc, "",
              f"Số dòng 6 bảng trước và sau cả lần chạy: "
              f"{', '.join(f'{t} {v['dong'][0][0]}' for t, v in tong_truoc.items())}; "
              f"{'không đổi' if tong_giong else 'CÓ THAY ĐỔI'}.", ""]
    (DOCS / "README.md").write_text("\n".join(readme), encoding="utf-8", newline="\n")
    tat_ca = all(ket_qua.values()) and tong_giong
    (run_dir / "ket_qua.json").write_text(json.dumps({"ca": ket_qua, "so_dong_khong_doi": tong_giong, "dat": tat_ca},
                                                     ensure_ascii=False, indent=1), encoding="utf-8")
    log(f"KẾT QUẢ: {ket_qua}, số dòng không đổi {tong_giong} -> {'ĐẠT' if tat_ca else 'KHÔNG ĐẠT'}; tài liệu {DOCS}")
    log.close()
    sys.exit(0 if tat_ca else 1)


if __name__ == "__main__":
    main()
