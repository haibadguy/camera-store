"""Sinh docs/kiem_thu/ke_hoach_kiem_thu_don_vi.md từ mã test DAO và báo cáo surefire của lần chạy mvn test.

Chỉ đọc: backend/src/test/java/com/camerastore/dao/*DAOTest.java (tên ca, chú thích // ngay đầu thân phương thức) và
backend/target/surefire-reports/TEST-*.xml (kết quả). Không chạy test: chạy `mvn -o test` trước, ghi log tên mới, rồi
truyền tên log vào --log để ghi vào tài liệu.

    ai\\.venv\\Scripts\\python.exe tools/kiem_thu/bang_kiem_thu_don_vi.py --log results/csdl/<log mvn test> --out docs/kiem_thu/ke_hoach_kiem_thu_don_vi.md
"""
import argparse
import re
import subprocess
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
TEST_DIR = ROOT / "backend/src/test/java/com/camerastore/dao"
SUREFIRE = ROOT / "backend/target/surefire-reports"

# (lớp test, phương thức DAO) -> (use case, chữ ký phương thức). Tên use case theo mục 4.1 tài liệu điều phối 15/12.
PHUONG_THUC = {
    ("ThanhVienDAOTest", "kiemTraDangNhap"): ("UC1 Đăng nhập", "ThanhVienDAO", "boolean kiemTraDangNhap(ThanhVien tv)"),
    ("KetQuaTuVanDAOTest", "layKetQuaTuVan"): ("UC2 Xem sản phẩm được tư vấn", "KetQuaTuVanDAO",
                                               "KetQuaTuVan layKetQuaTuVan(ThanhVien tv, int k)"),
    ("KetQuaTuVanDAOTest", "layKetQuaTuVanTheoThamSo"): (
        "UC2 Xem sản phẩm được tư vấn (GET /api/recommend)", "KetQuaTuVanDAO",
        "KetQuaTuVan layKetQuaTuVan(BigInteger idThanhVien, BigInteger k, String exclude)"),
    ("DanhGiaDAOTest", "layDanhGiaCuaThanhVien"): ("UC3 Xem lịch sử đánh giá", "DanhGiaDAO",
                                                   "List<DanhGia> layDanhGiaCuaThanhVien(int idThanhVien)"),
    ("SanPhamDAOTest", "timKiem"): ("UC4 Tìm kiếm sản phẩm (cả Chọn thân máy, Chọn ống kính của UC5)", "SanPhamDAO",
                                    "List<SanPham> timKiem(String tuKhoa, String loai)"),
    ("TuongThichDAOTest", "kiemTra"): ("UC5 Kiểm tra ống kính lắp được với thân máy", "TuongThichDAO",
                                       "TuongThich kiemTra(int idThanMay, int idOngKinh)"),
    ("SanPhamDAOTest", "layChiTiet"): ("UC6 Xem chi tiết sản phẩm", "SanPhamDAO", "SanPham layChiTiet(int id)"),
    ("SanPhamDAOTest", "demSanPham"): ("UC6 Xem chi tiết sản phẩm (câu báo lỗi mã không có)", "SanPhamDAO",
                                       "int demSanPham()"),
}
THU_TU_UC = [k for k in PHUONG_THUC]

CA = re.compile(r"void (\w+)_test(Chuan|Ngoaile)(\d+)\(\)[^{]*\{\n((?:\s*//[^\n]*\n)*)")


def doc_ca_test():
    """[(lớp test, phương thức, loại ca, số, mô tả)] theo thứ tự trong file."""
    ds = []
    for f in sorted(TEST_DIR.glob("*DAOTest.java")):
        s = f.read_text(encoding="utf-8")
        for m in CA.finditer(s):
            mo_ta = " ".join(l.strip()[2:].strip() for l in m.group(4).strip().splitlines())
            if not mo_ta:
                sys.exit(f"DỪNG: {f.name} {m.group(1)}_test{m.group(2)}{m.group(3)} không có chú thích mô tả ca")
            ds.append((f.stem, m.group(1), m.group(2), int(m.group(3)), mo_ta))
        so_test = len(re.findall(r"@Test\b", s))
        if so_test != sum(1 for d in ds if d[0] == f.stem):
            sys.exit(f"DỪNG: {f.name} có {so_test} @Test nhưng chỉ đọc được "
                     f"{sum(1 for d in ds if d[0] == f.stem)} ca đặt tên <phươngThức>_testChuanN/_testNgoaileN")
    return ds


def doc_surefire():
    """{(lớp test đầy đủ, tên ca): 'Đạt' | 'Không đạt: ...'}, và tóm tắt từng lớp."""
    kq, tom_tat = {}, []
    for f in sorted(SUREFIRE.glob("TEST-*.xml")):
        su = ET.parse(f).getroot()
        tom_tat.append((su.get("name"), int(su.get("tests")), int(su.get("failures")), int(su.get("errors")),
                        int(su.get("skipped")), float(su.get("time"))))
        for tc in su.iter("testcase"):
            hong = [c.tag for c in tc if c.tag in ("failure", "error", "skipped")]
            kq[(tc.get("classname"), tc.get("name"))] = "Đạt" if not hong else "Không đạt (" + ", ".join(hong) + ")"
    return kq, tom_tat


def main():
    if sys.platform == "win32":
        sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser()
    ap.add_argument("--log", required=True, help="log của lần chạy mvn test sinh ra báo cáo surefire")
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    out = ROOT / a.out
    commit = subprocess.run(["git", "rev-parse", "--short", "HEAD"], cwd=ROOT, capture_output=True,
                            text=True).stdout.strip()
    ca = doc_ca_test()
    kq, tom_tat = doc_surefire()
    thieu = [c for c in ca if ("com.camerastore.dao." + c[0], f"{c[1]}_test{c[2]}{c[3]}") not in kq]
    if thieu:
        sys.exit(f"DỪNG: {len(thieu)} ca không có trong báo cáo surefire (chạy lại mvn test?): {thieu[:3]}")
    la = [c for c in ca if (c[0], c[1]) not in PHUONG_THUC]
    if la:
        sys.exit(f"DỪNG: chưa khai báo use case cho {sorted({(c[0], c[1]) for c in la})}")

    ca.sort(key=lambda c: (THU_TU_UC.index((c[0], c[1])), c[2] != "Chuan", c[3]))
    dong = ["| TT | Use case | Lớp điều khiển | Phương thức | Trường hợp test | Kết quả |", "|---|---|---|---|---|---|"]
    dem = {"Đạt": 0}
    for i, c in enumerate(ca, 1):
        uc, lop, pt = PHUONG_THUC[(c[0], c[1])]
        ten = f"{c[1]}_test{c[2]}{c[3]}"
        k = kq[("com.camerastore.dao." + c[0], ten)]
        dem[k] = dem.get(k, 0) + 1
        loai = "chuẩn" if c[2] == "Chuan" else "ngoại lệ"
        dong.append(f"| {i} | {uc} | {lop} | `{pt}` | `{ten}` ({loai}): {c[4]} | {k} |")

    so_dao = sum(t[1] for t in tom_tat if t[0].startswith("com.camerastore.dao."))
    bang_lop = ["| Lớp test | Số ca | Lỗi khẳng định | Lỗi chạy | Bỏ qua | Thời gian (s) |", "|---|---|---|---|---|---|"]
    for t in tom_tat:
        bang_lop.append(f"| `{t[0].rsplit('.', 1)[1]}` | {t[1]} | {t[2]} | {t[3]} | {t[4]} | {t[5]:.1f} |")
    tong = [sum(t[i] for t in tom_tat) for i in (1, 2, 3, 4)]
    bang_lop.append(f"| **Tổng** | {tong[0]} | {tong[1]} | {tong[2]} | {tong[3]} | |")

    md = f"""# Kế hoạch và kết quả kiểm thử đơn vị

Sinh bởi `tools/kiem_thu/bang_kiem_thu_don_vi.py` từ mã test và báo cáo surefire của lần chạy ghi trong
`{a.log}` (commit `{commit}`). Không sửa tay: sửa test rồi chạy lại `mvn -o test` và script.

## 1. Đối tượng và cách làm

- Đối tượng: 5 lớp DAO, đóng vai lớp điều khiển trong MVC thực thể thuần (`backend/src/main/java/com/camerastore/dao`):
  `ThanhVienDAO`, `SanPhamDAO`, `TuongThichDAO`, `DanhGiaDAO` đọc CSDL H2; `KetQuaTuVanDAO` lấy dữ liệu từ
  Recommendation Service.
- Công cụ: JUnit 5 (spring-boot-starter-test), chạy `cd backend` rồi `mvn -o test`. Mã test ở
  `backend/src/test/java/com/camerastore/dao/`, mỗi DAO một lớp `<TenDAO>Test`.
- Đặt tên ca theo mẫu kiểm thử đơn vị trang 43: `<phươngThức>_testChuanN` (đầu vào hợp lệ),
  `<phươngThức>_testNgoaileN` (đầu vào không có trong dữ liệu, thiếu, sai, hoặc nguồn dữ liệu hỏng). Mỗi phương
  thức có ít nhất một ca chuẩn và một ca ngoại lệ.
- Môi trường: test chạy Spring Boot đầy đủ với đúng CSDL H2 của hệ thống; trước khi test chạy, ngữ cảnh Spring kiểm
  sha256 của 6 file CSV và số dòng 6 bảng so với `csdl_manifest.json`. `KetQuaTuVanDAO` gọi Recommendation Service
  giả lập (`DichVuMoHinhGia`), trả phản hồi thật của FastAPI (Gói mô hình v3 seed 1) đã lưu trong
  `backend/src/test/resources/fastapi/`.
- **Không cần rollback:** mọi phương thức DAO chỉ đọc (SELECT; `KetQuaTuVanDAO` chỉ gửi GET), nên khác ca thêm, sửa
  dữ liệu của mẫu trang 43, các ca không mở giao dịch và không rollback: CSDL trước và sau mỗi ca là một.
- **Giá trị mong đợi lấy từ dữ liệu, không viết tay:** lớp `DuLieuCsv` đọc thẳng 6 file CSV mà CSDL được nạp từ
  (`results/csdl/du_lieu_csdl_v1/`, sinh bởi `ai/service/tao_du_lieu_csdl.py`), bằng bộ đọc CSV riêng, độc lập với
  lệnh nạp của H2; ca `KetQuaTuVanDAO` so với phản hồi thật của FastAPI. Mã đầu vào (409, 9022, 13212...) là dữ liệu
  chọn để thử, lý do ghi ở cột Trường hợp test.
- Ca "CSDL không mở được" dùng một nguồn kết nối luôn lỗi (`DAOThuNghiem.csdlHong()`); ca "dịch vụ tắt" dùng một
  cổng không ai nghe.

## 2. Bảng ca kiểm thử

{chr(10).join(dong)}

Tổng: {len(ca)} ca trên {len(PHUONG_THUC)} phương thức của 5 DAO; {dem.get('Đạt', 0)} đạt,
{len(ca) - dem.get('Đạt', 0)} không đạt.

## 3. Kết quả lần chạy (báo cáo surefire)

Cùng lần chạy còn có các test controller (kiểm điểm cuối HTTP qua MockMvc; giữ đủ các ca cũ, đổi tên theo lớp mới).

{chr(10).join(bang_lop)}

Số ca test DAO trong báo cáo: {so_dao}.
"""
    out.write_text(md, encoding="utf-8", newline="\n")
    print(f"ghi {out}: {len(ca)} ca DAO, đạt {dem.get('Đạt', 0)}; tổng {tong[0]} ca, "
          f"lỗi {tong[1] + tong[2]}, bỏ qua {tong[3]}")


if __name__ == "__main__":
    main()
