# HD7. Nikon D3100 với ống Sigma 14mm f/2.8 có ngàm "không chắc"

- Module: MD2. Use case: UC5 Kiểm tra ống kính lắp được với thân máy (gồm Chọn thân máy, Chọn ống kính).
- Lần chạy: `results/kiem_thu/hop_den_20261215_lan2` (commit `69907c2`, msedge 159.0.4402.55). Kết quả mong đợi định trước lúc 2026-12-15 22:58:39 (`mong_doi.json`), trình duyệt chạy lúc 2026-12-15 22:58:40.
- Mục đích: ống không có trong bảng tương thích vì ngàm đọc từ tên chưa chắc: báo rõ lý do, không xếp mức.

## Dữ liệu trước khi kiểm thử

In từ CSDL H2 bằng `tools/kiem_thu/InDuLieuCsdl.java` ngay trước khi chạy.

**tblSanPham: thân máy có tên chứa "d3100"**

| id | asin | ten | loai | ngam | khoCamBien | laMayPhim | ngamKhongChac | tieuCuNhoNhat | tieuCuLonNhat | khauDoTaiTieuCuNhoNhat | khauDoTaiTieuCuLonNhat | danhMuc | trongMaTran | soOngM1 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 5990 | B005PREXF6 | Nikon D3100 Digital SLR Camera Body (Kit Box) No Lens Included - International Version (No Warranty) | than | nikon_f | apsc | FALSE | FALSE | NULL | NULL | NULL | NULL | Electronics > Camera & Photo > Digital Cameras > DSLR Cameras | TRUE | 219 |
| 8954 | B00CCGZ6PO | Nikon D3100 14.2MP Digital SLR Double-Zoom Lens Kit with 18-55mm and 55-200mm DX Zoom Lenses (Black) (Discontinued by Manufacturer) | than | nikon_f | apsc | FALSE | FALSE | NULL | NULL | NULL | NULL | Electronics > Camera & Photo > Digital Cameras > DSLR Cameras | TRUE | 219 |
| 9022 | B00CIRLDC2 | Nikon D3100 DSLR Camera with 18-55mm f/3.5-5.6 Auto Focus-S Nikkor Zoom Lens (Discontinued by Manufacturer) | than | nikon_f | apsc | FALSE | FALSE | NULL | NULL | NULL | NULL | Electronics > Camera & Photo > Digital Cameras > DSLR Cameras | TRUE | 219 |

**tblSanPham: ống kính có tên chứa "sigma 14mm"**

| id | asin | ten | loai | ngam | khoCamBien | laMayPhim | ngamKhongChac | tieuCuNhoNhat | tieuCuLonNhat | khauDoTaiTieuCuNhoNhat | khauDoTaiTieuCuLonNhat | danhMuc | trongMaTran | soOngM1 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 118 | B00005NI79 | Sigma 14mm f/2.8 EX HSM RF Aspherical Ultra Wide Angle Lens for Nikon SLR Cameras | ong | nikon_f | khong_ro | FALSE | TRUE | 14.0 | 14.0 | 2.8 | 2.8 | Electronics > Camera & Photo > Lenses > Camera Lenses | FALSE | 0 |
| 24337 | B08Z3BJZ9W | Sigma 14mm F/1.8 Art DG HSM Lens (for Canon EOS Cameras) | ong | khong_ro | NULL | FALSE | FALSE | 14.0 | 14.0 | 1.8 | 1.8 | Electronics > Camera & Photo > Lenses > Camera Lenses > SLR Camera Lenses | FALSE | 0 |

**tblTuongThich: ô (9022, 118)**

_(không có dòng nào)_

**tblTuongThich: ống 118 có trong ma trận không**

| soO |
|---|
| 0 |

## Kịch bản và kết quả

| Bước | Thao tác | Kết quả mong đợi | Kết quả thực tế | Đạt |
|---|---|---|---|---|
| 1 | Mở ứng dụng | Màn hình: “Trang chủ”; Các nút: “Tìm kiếm sản phẩm”, “Kiểm tra ống kính lắp được”, “Đăng nhập”; Thanh trên ghi: không có | Màn hình: “Trang chủ”; Các nút: “Tìm kiếm sản phẩm”, “Kiểm tra ống kính lắp được”, “Đăng nhập”; Thanh trên ghi: không có | Đạt |
| 2 | Bấm nút Kiểm tra ống kính lắp được | Màn hình: “Kiểm tra ống kính lắp được: chọn thân máy”; Các ô nhập: “Tên thân máy”; Danh sách kết quả tìm: không có | Màn hình: “Kiểm tra ống kính lắp được: chọn thân máy”; Các ô nhập: “Tên thân máy”; Danh sách kết quả tìm: không có | Đạt |
| 3 | Nhập tên thân máy = d3100 và bấm nút Tìm | Danh sách kết quả tìm: 3 mục | Danh sách kết quả tìm: 3 mục | Đạt |
| 4 | Bấm thân máy Nikon D3100 DSLR Camera with 18-55mm f/3.5-5.6 Auto Focus-S Nikkor Zoom Lens (Discontinued by Manufacturer) | Màn hình: “Kiểm tra ống kính lắp được: chọn ống kính”; Thân máy đã chọn: “Nikon D3100 DSLR Camera with 18-55mm f/3.5-5.6 Auto Focus-S Nikkor Zoom Lens (Discontinued by Manufacturer)”; Các ô nhập: “Tên ống kính”; Danh sách kết quả tìm: không có | Màn hình: “Kiểm tra ống kính lắp được: chọn ống kính”; Thân máy đã chọn: “Nikon D3100 DSLR Camera with 18-55mm f/3.5-5.6 Auto Focus-S Nikkor Zoom Lens (Discontinued by Manufacturer)”; Các ô nhập: “Tên ống kính”; Danh sách kết quả tìm: không có | Đạt |
| 5 | Nhập tên ống kính = sigma 14mm và bấm nút Tìm | Màn hình: “Kiểm tra ống kính lắp được: chọn ống kính”; Thân máy đã chọn: “Nikon D3100 DSLR Camera with 18-55mm f/3.5-5.6 Auto Focus-S Nikkor Zoom Lens (Discontinued by Manufacturer)”; Danh sách kết quả tìm: 2 mục | Màn hình: “Kiểm tra ống kính lắp được: chọn ống kính”; Thân máy đã chọn: “Nikon D3100 DSLR Camera with 18-55mm f/3.5-5.6 Auto Focus-S Nikkor Zoom Lens (Discontinued by Manufacturer)”; Danh sách kết quả tìm: 2 mục | Đạt |
| 6 | Bấm ống kính Sigma 14mm f/2.8 EX HSM RF Aspherical Ultra Wide Angle Lens for Nikon SLR Cameras | Màn hình: “Kết quả kiểm tra ống kính lắp được”; Thân máy đã chọn: “Nikon D3100 DSLR Camera with 18-55mm f/3.5-5.6 Auto Focus-S Nikkor Zoom Lens (Discontinued by Manufacturer)”; Ống kính đã chọn: “Sigma 14mm f/2.8 EX HSM RF Aspherical Ultra Wide Angle Lens for Nikon SLR Cameras”; Hộp báo lỗi: “Ống kính này "không chắc" ngàm (ngàm đọc từ tên chưa chắc chắn) nên không có trong bảng tương thích; hệ thống không xếp mức cho cặp này.”; Mã mức: không có | Màn hình: “Kết quả kiểm tra ống kính lắp được”; Thân máy đã chọn: “Nikon D3100 DSLR Camera with 18-55mm f/3.5-5.6 Auto Focus-S Nikkor Zoom Lens (Discontinued by Manufacturer)”; Ống kính đã chọn: “Sigma 14mm f/2.8 EX HSM RF Aspherical Ultra Wide Angle Lens for Nikon SLR Cameras”; Hộp báo lỗi: “Ống kính này "không chắc" ngàm (ngàm đọc từ tên chưa chắc chắn) nên không có trong bảng tương thích; hệ thống không xếp mức cho cặp này.”; Mã mức: không có | Đạt |
| 7 | Bấm nút Kiểm tra ống kính khác | Màn hình: “Kiểm tra ống kính lắp được: chọn ống kính”; Thân máy đã chọn: “Nikon D3100 DSLR Camera with 18-55mm f/3.5-5.6 Auto Focus-S Nikkor Zoom Lens (Discontinued by Manufacturer)”; Danh sách kết quả tìm: 2 mục | Màn hình: “Kiểm tra ống kính lắp được: chọn ống kính”; Thân máy đã chọn: “Nikon D3100 DSLR Camera with 18-55mm f/3.5-5.6 Auto Focus-S Nikkor Zoom Lens (Discontinued by Manufacturer)”; Danh sách kết quả tìm: 2 mục | Đạt |

### So từng mục

**Bước 3, danh sách kết quả tìm**

| TT | Mong đợi | Thực tế | Khớp |
|---|---|---|---|
| 1 | ten: Nikon D3100 Digital SLR Camera Body (Kit Box) No Lens Included - International Version (No Warranty); thong_so: ngàm Nikon F, APS-C · lắp trực tiếp được 219 ống kính | ten: Nikon D3100 Digital SLR Camera Body (Kit Box) No Lens Included - International Version (No Warranty); thong_so: ngàm Nikon F, APS-C · lắp trực tiếp được 219 ống kính | có |
| 2 | ten: Nikon D3100 14.2MP Digital SLR Double-Zoom Lens Kit with 18-55mm and 55-200mm DX Zoom Lenses (Black) (Discontinued by Manufacturer); thong_so: ngàm Nikon F, APS-C · lắp trực tiếp được 219 ống kính | ten: Nikon D3100 14.2MP Digital SLR Double-Zoom Lens Kit with 18-55mm and 55-200mm DX Zoom Lenses (Black) (Discontinued by Manufacturer); thong_so: ngàm Nikon F, APS-C · lắp trực tiếp được 219 ống kính | có |
| 3 | ten: Nikon D3100 DSLR Camera with 18-55mm f/3.5-5.6 Auto Focus-S Nikkor Zoom Lens (Discontinued by Manufacturer); thong_so: ngàm Nikon F, APS-C · lắp trực tiếp được 219 ống kính | ten: Nikon D3100 DSLR Camera with 18-55mm f/3.5-5.6 Auto Focus-S Nikkor Zoom Lens (Discontinued by Manufacturer); thong_so: ngàm Nikon F, APS-C · lắp trực tiếp được 219 ống kính | có |

**Bước 5, danh sách kết quả tìm**

| TT | Mong đợi | Thực tế | Khớp |
|---|---|---|---|
| 1 | ten: Sigma 14mm f/2.8 EX HSM RF Aspherical Ultra Wide Angle Lens for Nikon SLR Cameras; thong_so: ngàm Nikon F (không chắc chắn), chưa rõ, 14 mm | ten: Sigma 14mm f/2.8 EX HSM RF Aspherical Ultra Wide Angle Lens for Nikon SLR Cameras; thong_so: ngàm Nikon F (không chắc chắn), chưa rõ, 14 mm | có |
| 2 | ten: Sigma 14mm F/1.8 Art DG HSM Lens (for Canon EOS Cameras); thong_so: ngàm chưa xác định, 14 mm | ten: Sigma 14mm F/1.8 Art DG HSM Lens (for Canon EOS Cameras); thong_so: ngàm chưa xác định, 14 mm | có |

**Bước 7, danh sách kết quả tìm**

| TT | Mong đợi | Thực tế | Khớp |
|---|---|---|---|
| 1 | ten: Sigma 14mm f/2.8 EX HSM RF Aspherical Ultra Wide Angle Lens for Nikon SLR Cameras; thong_so: ngàm Nikon F (không chắc chắn), chưa rõ, 14 mm | ten: Sigma 14mm f/2.8 EX HSM RF Aspherical Ultra Wide Angle Lens for Nikon SLR Cameras; thong_so: ngàm Nikon F (không chắc chắn), chưa rõ, 14 mm | có |
| 2 | ten: Sigma 14mm F/1.8 Art DG HSM Lens (for Canon EOS Cameras); thong_so: ngàm chưa xác định, 14 mm | ten: Sigma 14mm F/1.8 Art DG HSM Lens (for Canon EOS Cameras); thong_so: ngàm chưa xác định, 14 mm | có |


Yêu cầu trình duyệt gửi tới Spring Boot: GET /api/products?keyword=d3100&type=than → 200, GET /api/products?keyword=sigma+14mm&type=ong → 200, GET /api/compatibility?body_id=9022&lens_id=118 → 404, GET /api/compatibility?body_id=9022&lens_id=118 → 404.
Lỗi JavaScript trên trang: không có. Thông báo lỗi console (trình duyệt tự ghi khi máy chủ trả mã lỗi HTTP): 2.

## Ảnh màn hình

Bước 1: Mở ứng dụng

![Bước 1](anh/HD7_01.png)

Bước 2: Bấm nút Kiểm tra ống kính lắp được

![Bước 2](anh/HD7_02.png)

Bước 3: Nhập tên thân máy = d3100 và bấm nút Tìm

![Bước 3](anh/HD7_03.png)

Bước 4: Bấm thân máy Nikon D3100 DSLR Camera with 18-55mm f/3.5-5.6 Auto Focus-S Nikkor Zoom Lens (Discontinued by Manufacturer)

![Bước 4](anh/HD7_04.png)

Bước 5: Nhập tên ống kính = sigma 14mm và bấm nút Tìm

![Bước 5](anh/HD7_05.png)

Bước 6: Bấm ống kính Sigma 14mm f/2.8 EX HSM RF Aspherical Ultra Wide Angle Lens for Nikon SLR Cameras

![Bước 6](anh/HD7_06.png)

Bước 7: Bấm nút Kiểm tra ống kính khác

![Bước 7](anh/HD7_07.png)

## Dữ liệu sau khi kiểm thử

Không bảng nào thay đổi: script in lại các bảng ở mục dữ liệu trước ngay sau khi chạy và so từng dòng, giống hệt (mọi chức năng trong ca chỉ đọc dữ liệu).

## Kết luận: Đạt
