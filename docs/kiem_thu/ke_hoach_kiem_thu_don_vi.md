# Kế hoạch và kết quả kiểm thử đơn vị

Sinh bởi `tools/kiem_thu/bang_kiem_thu_don_vi.py` từ mã test và báo cáo surefire của lần chạy ghi trong
`results/csdl/mvn_test_20261215_c3198a5_lan2.log` (commit `c3198a5`). Không sửa tay: sửa test rồi chạy lại `mvn -o test` và script.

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

| TT | Use case | Lớp điều khiển | Phương thức | Trường hợp test | Kết quả |
|---|---|---|---|---|---|
| 1 | UC1 Đăng nhập | ThanhVienDAO | `boolean kiemTraDangNhap(ThanhVien tv)` | `kiemTraDangNhap_testChuan1` (chuẩn): tv409: thành viên dùng trong kịch bản demo MD1 | Đạt |
| 2 | UC1 Đăng nhập | ThanhVienDAO | `boolean kiemTraDangNhap(ThanhVien tv)` | `kiemTraDangNhap_testChuan2` (chuẩn): thành viên đầu bảng và cuối bảng (biên của mã thành viên) | Đạt |
| 3 | UC1 Đăng nhập | ThanhVienDAO | `boolean kiemTraDangNhap(ThanhVien tv)` | `kiemTraDangNhap_testNgoaile1` (ngoại lệ): đúng tên đăng nhập, sai mật khẩu | Đạt |
| 4 | UC1 Đăng nhập | ThanhVienDAO | `boolean kiemTraDangNhap(ThanhVien tv)` | `kiemTraDangNhap_testNgoaile2` (ngoại lệ): tên đăng nhập không có trong tblThanhVien | Đạt |
| 5 | UC1 Đăng nhập | ThanhVienDAO | `boolean kiemTraDangNhap(ThanhVien tv)` | `kiemTraDangNhap_testNgoaile3` (ngoại lệ): tên đăng nhập phân biệt hoa thường: "TV409" không phải "tv409" | Đạt |
| 6 | UC1 Đăng nhập | ThanhVienDAO | `boolean kiemTraDangNhap(ThanhVien tv)` | `kiemTraDangNhap_testNgoaile4` (ngoại lệ): thiếu tên, thiếu mật khẩu, mật khẩu rỗng, không có thành viên | Đạt |
| 7 | UC1 Đăng nhập | ThanhVienDAO | `boolean kiemTraDangNhap(ThanhVien tv)` | `kiemTraDangNhap_testNgoaile5` (ngoại lệ): CSDL không mở được: lỗi 500 DATABASE_ERROR, không lộ câu SQL | Đạt |
| 8 | UC2 Xem sản phẩm được tư vấn | KetQuaTuVanDAO | `KetQuaTuVan layKetQuaTuVan(ThanhVien tv, int k)` | `layKetQuaTuVan_testChuan1` (chuẩn): tv409 (MD1): 1 thân máy (D3100), mặt nạ ẩn ống không lắp được | Đạt |
| 9 | UC2 Xem sản phẩm được tư vấn | KetQuaTuVanDAO | `KetQuaTuVan layKetQuaTuVan(ThanhVien tv, int k)` | `layKetQuaTuVan_testChuan2` (chuẩn): tv47 (MD3): nhiều thân máy | Đạt |
| 10 | UC2 Xem sản phẩm được tư vấn | KetQuaTuVanDAO | `KetQuaTuVan layKetQuaTuVan(ThanhVien tv, int k)` | `layKetQuaTuVan_testNgoaile1` (ngoại lệ): thành viên dịch vụ không biết: lỗi USER_NOT_FOUND của dịch vụ chuyển tiếp nguyên dạng | Đạt |
| 11 | UC2 Xem sản phẩm được tư vấn | KetQuaTuVanDAO | `KetQuaTuVan layKetQuaTuVan(ThanhVien tv, int k)` | `layKetQuaTuVan_testNgoaile2` (ngoại lệ): dịch vụ trả thêm một trường lạ: dựng thực thể sẽ làm mất trường đó, phải báo lỗi thay vì trả dữ liệu thiếu | Đạt |
| 12 | UC2 Xem sản phẩm được tư vấn | KetQuaTuVanDAO | `KetQuaTuVan layKetQuaTuVan(ThanhVien tv, int k)` | `layKetQuaTuVan_testNgoaile3` (ngoại lệ): dịch vụ tắt (cổng không ai nghe): lỗi 503 MODEL_SERVICE_UNAVAILABLE | Đạt |
| 13 | UC2 Xem sản phẩm được tư vấn (GET /api/recommend) | KetQuaTuVanDAO | `KetQuaTuVan layKetQuaTuVan(BigInteger idThanhVien, BigInteger k, String exclude)` | `layKetQuaTuVanTheoThamSo_testChuan1` (chuẩn): exclude gửi tường minh: cả /recommend và /users/{id}/bodies nhận cùng exclude | Đạt |
| 14 | UC2 Xem sản phẩm được tư vấn (GET /api/recommend) | KetQuaTuVanDAO | `KetQuaTuVan layKetQuaTuVan(BigInteger idThanhVien, BigInteger k, String exclude)` | `layKetQuaTuVanTheoThamSo_testNgoaile1` (ngoại lệ): tham số dịch vụ không nhận (k = 0, mã thành viên vượt kiểu long): lỗi của dịch vụ chuyển tiếp nguyên dạng | Đạt |
| 15 | UC2 Xem sản phẩm được tư vấn (GET /api/recommend) | KetQuaTuVanDAO | `KetQuaTuVan layKetQuaTuVan(BigInteger idThanhVien, BigInteger k, String exclude)` | `layKetQuaTuVanTheoThamSo_testNgoaile2` (ngoại lệ): dịch vụ lỗi 500, trả chậm quá read-timeout, trả HTML thay vì JSON | Đạt |
| 16 | UC3 Xem lịch sử đánh giá | DanhGiaDAO | `List<DanhGia> layDanhGiaCuaThanhVien(int idThanhVien)` | `layDanhGiaCuaThanhVien_testChuan1` (chuẩn): tv409 (MD1, MD3): có thân máy, ống kính và phụ kiện trong lịch sử | Đạt |
| 17 | UC3 Xem lịch sử đánh giá | DanhGiaDAO | `List<DanhGia> layDanhGiaCuaThanhVien(int idThanhVien)` | `layDanhGiaCuaThanhVien_testChuan2` (chuẩn): tv47 (MD3) và thành viên đầu bảng (id 0) | Đạt |
| 18 | UC3 Xem lịch sử đánh giá | DanhGiaDAO | `List<DanhGia> layDanhGiaCuaThanhVien(int idThanhVien)` | `layDanhGiaCuaThanhVien_testNgoaile1` (ngoại lệ): mã thành viên không có trong tblThanhVien: danh sách rỗng | Đạt |
| 19 | UC3 Xem lịch sử đánh giá | DanhGiaDAO | `List<DanhGia> layDanhGiaCuaThanhVien(int idThanhVien)` | `layDanhGiaCuaThanhVien_testNgoaile2` (ngoại lệ): CSDL không mở được: lỗi 500 DATABASE_ERROR, không lộ câu SQL | Đạt |
| 20 | UC4 Tìm kiếm sản phẩm (cả Chọn thân máy, Chọn ống kính của UC5) | SanPhamDAO | `List<SanPham> timKiem(String tuKhoa, String loai)` | `timKiem_testChuan1` (chuẩn): một từ, lọc thân máy: "d3100" (bước chọn thân máy của MD2) | Đạt |
| 21 | UC4 Tìm kiếm sản phẩm (cả Chọn thân máy, Chọn ống kính của UC5) | SanPhamDAO | `List<SanPham> timKiem(String tuKhoa, String loai)` | `timKiem_testChuan2` (chuẩn): nhiều từ, khác hoa thường, thừa khoảng trắng, lọc ống kính: tên phải chứa đủ cả ba từ | Đạt |
| 22 | UC4 Tìm kiếm sản phẩm (cả Chọn thân máy, Chọn ống kính của UC5) | SanPhamDAO | `List<SanPham> timKiem(String tuKhoa, String loai)` | `timKiem_testChuan3` (chuẩn): không từ khóa, không lọc loại: SO_KET_QUA_TOI_DA sản phẩm đầu tiên theo id | Đạt |
| 23 | UC4 Tìm kiếm sản phẩm (cả Chọn thân máy, Chọn ống kính của UC5) | SanPhamDAO | `List<SanPham> timKiem(String tuKhoa, String loai)` | `timKiem_testChuan4` (chuẩn): từ khóa có ký tự đặc biệt của LIKE: "100%" phải tìm đúng chuỗi "100%", không coi % là ký tự đại diện | Đạt |
| 24 | UC4 Tìm kiếm sản phẩm (cả Chọn thân máy, Chọn ống kính của UC5) | SanPhamDAO | `List<SanPham> timKiem(String tuKhoa, String loai)` | `timKiem_testNgoaile1` (ngoại lệ): không sản phẩm nào chứa từ khóa: danh sách rỗng | Đạt |
| 25 | UC4 Tìm kiếm sản phẩm (cả Chọn thân máy, Chọn ống kính của UC5) | SanPhamDAO | `List<SanPham> timKiem(String tuKhoa, String loai)` | `timKiem_testNgoaile2` (ngoại lệ): từ khóa có sản phẩm nhưng không có sản phẩm nào thuộc loại lọc ("d3100" không có sản phẩm loại khac), và loại không có trong bảng | Đạt |
| 26 | UC4 Tìm kiếm sản phẩm (cả Chọn thân máy, Chọn ống kính của UC5) | SanPhamDAO | `List<SanPham> timKiem(String tuKhoa, String loai)` | `timKiem_testNgoaile3` (ngoại lệ): CSDL không mở được: lỗi 500 DATABASE_ERROR, không lộ câu SQL | Đạt |
| 27 | UC5 Kiểm tra ống kính lắp được với thân máy | TuongThichDAO | `TuongThich kiemTra(int idThanMay, int idOngKinh)` | `kiemTra_testChuan1` (chuẩn): MD2: Nikon D3100 (9022) + Nikon AF-S DX 35mm f/1.8G (13212) | Đạt |
| 28 | UC5 Kiểm tra ống kính lắp được với thân máy | TuongThichDAO | `TuongThich kiemTra(int idThanMay, int idOngKinh)` | `kiemTra_testChuan2` (chuẩn): MD2: Nikon D3100 (9022) + 13448 (ống Canon EF trong kịch bản demo) | Đạt |
| 29 | UC5 Kiểm tra ống kính lắp được với thân máy | TuongThichDAO | `TuongThich kiemTra(int idThanMay, int idOngKinh)` | `kiemTra_testChuan3` (chuẩn): đủ 5 mức tương thích: ô đầu tiên (theo id) của mỗi mức; có ô không có luật (maLuat trống trong CSV -> null) | Đạt |
| 30 | UC5 Kiểm tra ống kính lắp được với thân máy | TuongThichDAO | `TuongThich kiemTra(int idThanMay, int idOngKinh)` | `kiemTra_testNgoaile1` (ngoại lệ): MD2: ống 118 "không chắc" ngàm nên không có trong ma trận: không có ô, trả null | Đạt |
| 31 | UC5 Kiểm tra ống kính lắp được với thân máy | TuongThichDAO | `TuongThich kiemTra(int idThanMay, int idOngKinh)` | `kiemTra_testNgoaile2` (ngoại lệ): đảo thân và ống: (13212, 9022) không phải ô của ma trận | Đạt |
| 32 | UC5 Kiểm tra ống kính lắp được với thân máy | TuongThichDAO | `TuongThich kiemTra(int idThanMay, int idOngKinh)` | `kiemTra_testNgoaile3` (ngoại lệ): mã không có trong tblSanPham (thân, ống, cả hai) | Đạt |
| 33 | UC5 Kiểm tra ống kính lắp được với thân máy | TuongThichDAO | `TuongThich kiemTra(int idThanMay, int idOngKinh)` | `kiemTra_testNgoaile4` (ngoại lệ): CSDL không mở được: lỗi 500 DATABASE_ERROR, không lộ câu SQL | Đạt |
| 34 | UC6 Xem chi tiết sản phẩm | SanPhamDAO | `SanPham layChiTiet(int id)` | `layChiTiet_testChuan1` (chuẩn): thân máy 9022 (Nikon D3100 trong MD1, MD2): ThanMay, có số ống lắp được | Đạt |
| 35 | UC6 Xem chi tiết sản phẩm | SanPhamDAO | `SanPham layChiTiet(int id)` | `layChiTiet_testChuan2` (chuẩn): ống kính 13212 (Nikon AF-S DX 35mm f/1.8G trong MD2): OngKinh, có tiêu cự, khẩu độ; không có dòng nào trong tblPhuHopMucDich nên danh sách mục đích chụp rỗng | Đạt |
| 36 | UC6 Xem chi tiết sản phẩm | SanPhamDAO | `SanPham layChiTiet(int id)` | `layChiTiet_testChuan3` (chuẩn): ống kính có hai mục đích chụp: ống đầu tiên (theo tblPhuHopMucDich.id) có hai dòng trong tblPhuHopMucDich | Đạt |
| 37 | UC6 Xem chi tiết sản phẩm | SanPhamDAO | `SanPham layChiTiet(int id)` | `layChiTiet_testChuan4` (chuẩn): sản phẩm đầu bảng (id 0, phụ kiện, các cột ngàm để trống) và ống "không chắc" ngàm 118 (MD2) | Đạt |
| 38 | UC6 Xem chi tiết sản phẩm | SanPhamDAO | `SanPham layChiTiet(int id)` | `layChiTiet_testNgoaile1` (ngoại lệ): mã ngay sau mã cuối (= số sản phẩm) và mã âm: không có, trả null | Đạt |
| 39 | UC6 Xem chi tiết sản phẩm | SanPhamDAO | `SanPham layChiTiet(int id)` | `layChiTiet_testNgoaile2` (ngoại lệ): CSDL không mở được: lỗi 500 DATABASE_ERROR, không lộ câu SQL | Đạt |
| 40 | UC6 Xem chi tiết sản phẩm (câu báo lỗi mã không có) | SanPhamDAO | `int demSanPham()` | `demSanPham_testChuan1` (chuẩn): số sản phẩm bằng số dòng tblSanPham.csv | Đạt |
| 41 | UC6 Xem chi tiết sản phẩm (câu báo lỗi mã không có) | SanPhamDAO | `int demSanPham()` | `demSanPham_testNgoaile1` (ngoại lệ): CSDL không mở được: lỗi 500 DATABASE_ERROR, không lộ câu SQL | Đạt |

Tổng: 41 ca trên 8 phương thức của 5 DAO; 41 đạt,
0 không đạt.

## 3. Kết quả lần chạy (báo cáo surefire)

Cùng lần chạy còn có các test controller (kiểm điểm cuối HTTP qua MockMvc; giữ đủ các ca cũ, đổi tên theo lớp mới).

| Lớp test | Số ca | Lỗi khẳng định | Lỗi chạy | Bỏ qua | Thời gian (s) |
|---|---|---|---|---|---|
| `ChuyenTiepDichVuControllerTest` | 10 | 0 | 0 | 0 | 3.8 |
| `DichVuMoHinhTatTest` | 9 | 0 | 0 | 0 | 0.6 |
| `SanPhamControllerTest` | 5 | 0 | 0 | 0 | 0.1 |
| `TuVanControllerTest` | 18 | 0 | 0 | 0 | 0.7 |
| `DanhGiaDAOTest` | 4 | 0 | 0 | 0 | 10.2 |
| `KetQuaTuVanDAOTest` | 8 | 0 | 0 | 0 | 0.6 |
| `SanPhamDAOTest` | 15 | 0 | 0 | 0 | 4.2 |
| `ThanhVienDAOTest` | 7 | 0 | 0 | 0 | 1.0 |
| `TuongThichDAOTest` | 7 | 0 | 0 | 0 | 7.7 |
| **Tổng** | 83 | 0 | 0 | 0 | |

Số ca test DAO trong báo cáo: 41.
