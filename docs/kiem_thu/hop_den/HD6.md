# HD6. Nikon D3100 với ống Canon EF 24-70mm f/4L

- Module: MD2. Use case: UC5 Kiểm tra ống kính lắp được với thân máy (gồm Chọn thân máy, Chọn ống kính).
- Lần chạy: `results/kiem_thu/hop_den_20261215_lan2` (commit `69907c2`, msedge 159.0.4402.55). Kết quả mong đợi định trước lúc 2026-12-15 22:58:39 (`mong_doi.json`), trình duyệt chạy lúc 2026-12-15 22:58:40.
- Mục đích: cặp khác ngàm không có luật nào khớp: hiện mức không lắp được và câu mức mặc định.

## Dữ liệu trước khi kiểm thử

In từ CSDL H2 bằng `tools/kiem_thu/InDuLieuCsdl.java` ngay trước khi chạy.

**tblSanPham: thân máy có tên chứa "d3100"**

| id | asin | ten | loai | ngam | khoCamBien | laMayPhim | ngamKhongChac | tieuCuNhoNhat | tieuCuLonNhat | khauDoTaiTieuCuNhoNhat | khauDoTaiTieuCuLonNhat | danhMuc | trongMaTran | soOngM1 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 5990 | B005PREXF6 | Nikon D3100 Digital SLR Camera Body (Kit Box) No Lens Included - International Version (No Warranty) | than | nikon_f | apsc | FALSE | FALSE | NULL | NULL | NULL | NULL | Electronics > Camera & Photo > Digital Cameras > DSLR Cameras | TRUE | 219 |
| 8954 | B00CCGZ6PO | Nikon D3100 14.2MP Digital SLR Double-Zoom Lens Kit with 18-55mm and 55-200mm DX Zoom Lenses (Black) (Discontinued by Manufacturer) | than | nikon_f | apsc | FALSE | FALSE | NULL | NULL | NULL | NULL | Electronics > Camera & Photo > Digital Cameras > DSLR Cameras | TRUE | 219 |
| 9022 | B00CIRLDC2 | Nikon D3100 DSLR Camera with 18-55mm f/3.5-5.6 Auto Focus-S Nikkor Zoom Lens (Discontinued by Manufacturer) | than | nikon_f | apsc | FALSE | FALSE | NULL | NULL | NULL | NULL | Electronics > Camera & Photo > Digital Cameras > DSLR Cameras | TRUE | 219 |

**tblSanPham: ống kính có tên chứa "canon ef 24-70mm f/4"**

| id | asin | ten | loai | ngam | khoCamBien | laMayPhim | ngamKhongChac | tieuCuNhoNhat | tieuCuLonNhat | khauDoTaiTieuCuNhoNhat | khauDoTaiTieuCuLonNhat | danhMuc | trongMaTran | soOngM1 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 13448 | B00WUI9ITO | Canon EF 24-70mm f/4.0L is USM Standard Zoom Lens - 6313B002 | ong | canon_ef | ff | FALSE | FALSE | 24.0 | 70.0 | 4.0 | 4.0 | Electronics > Camera & Photo > Lenses > Camera Lenses > SLR Camera Lenses | TRUE | 0 |

**tblTuongThich: ô (9022, 13448)**

| id | idThanMay | idOngKinh | muc | maLuat |
|---|---|---|---|---|
| 216368 | 9022 | 13448 | incompatible | NULL |

**tblTuongThich: ống 13448 có trong ma trận không**

| soO |
|---|
| 537 |

## Kịch bản và kết quả

| Bước | Thao tác | Kết quả mong đợi | Kết quả thực tế | Đạt |
|---|---|---|---|---|
| 1 | Mở ứng dụng | Màn hình: “Trang chủ”; Các nút: “Tìm kiếm sản phẩm”, “Kiểm tra ống kính lắp được”, “Đăng nhập”; Thanh trên ghi: không có | Màn hình: “Trang chủ”; Các nút: “Tìm kiếm sản phẩm”, “Kiểm tra ống kính lắp được”, “Đăng nhập”; Thanh trên ghi: không có | Đạt |
| 2 | Bấm nút Kiểm tra ống kính lắp được | Màn hình: “Kiểm tra ống kính lắp được: chọn thân máy”; Các ô nhập: “Tên thân máy”; Danh sách kết quả tìm: không có | Màn hình: “Kiểm tra ống kính lắp được: chọn thân máy”; Các ô nhập: “Tên thân máy”; Danh sách kết quả tìm: không có | Đạt |
| 3 | Nhập tên thân máy = d3100 và bấm nút Tìm | Danh sách kết quả tìm: 3 mục | Danh sách kết quả tìm: 3 mục | Đạt |
| 4 | Bấm thân máy Nikon D3100 DSLR Camera with 18-55mm f/3.5-5.6 Auto Focus-S Nikkor Zoom Lens (Discontinued by Manufacturer) | Màn hình: “Kiểm tra ống kính lắp được: chọn ống kính”; Thân máy đã chọn: “Nikon D3100 DSLR Camera with 18-55mm f/3.5-5.6 Auto Focus-S Nikkor Zoom Lens (Discontinued by Manufacturer)”; Các ô nhập: “Tên ống kính”; Danh sách kết quả tìm: không có | Màn hình: “Kiểm tra ống kính lắp được: chọn ống kính”; Thân máy đã chọn: “Nikon D3100 DSLR Camera with 18-55mm f/3.5-5.6 Auto Focus-S Nikkor Zoom Lens (Discontinued by Manufacturer)”; Các ô nhập: “Tên ống kính”; Danh sách kết quả tìm: không có | Đạt |
| 5 | Nhập tên ống kính = canon ef 24-70mm f/4 và bấm nút Tìm | Màn hình: “Kiểm tra ống kính lắp được: chọn ống kính”; Thân máy đã chọn: “Nikon D3100 DSLR Camera with 18-55mm f/3.5-5.6 Auto Focus-S Nikkor Zoom Lens (Discontinued by Manufacturer)”; Danh sách kết quả tìm: 1 mục | Màn hình: “Kiểm tra ống kính lắp được: chọn ống kính”; Thân máy đã chọn: “Nikon D3100 DSLR Camera with 18-55mm f/3.5-5.6 Auto Focus-S Nikkor Zoom Lens (Discontinued by Manufacturer)”; Danh sách kết quả tìm: 1 mục | Đạt |
| 6 | Bấm ống kính Canon EF 24-70mm f/4.0L is USM Standard Zoom Lens - 6313B002 | Màn hình: “Kết quả kiểm tra ống kính lắp được”; Thân máy đã chọn: “Nikon D3100 DSLR Camera with 18-55mm f/3.5-5.6 Auto Focus-S Nikkor Zoom Lens (Discontinued by Manufacturer)”; Ống kính đã chọn: “Canon EF 24-70mm f/4.0L is USM Standard Zoom Lens - 6313B002”; Kết luận: “Không lắp được”; Mã mức: “incompatible”; Nghĩa của mức: “không lắp được”; Dòng luật: “Luật quyết định mức: không luật nào khớp, nên lấy mức mặc định (khác ngàm, không có ngàm chuyển chính hãng trong bảng luật)”; Hộp báo lỗi: không có | Màn hình: “Kết quả kiểm tra ống kính lắp được”; Thân máy đã chọn: “Nikon D3100 DSLR Camera with 18-55mm f/3.5-5.6 Auto Focus-S Nikkor Zoom Lens (Discontinued by Manufacturer)”; Ống kính đã chọn: “Canon EF 24-70mm f/4.0L is USM Standard Zoom Lens - 6313B002”; Kết luận: “Không lắp được”; Mã mức: “incompatible”; Nghĩa của mức: “không lắp được”; Dòng luật: “Luật quyết định mức: không luật nào khớp, nên lấy mức mặc định (khác ngàm, không có ngàm chuyển chính hãng trong bảng luật)”; Hộp báo lỗi: không có | Đạt |
| 7 | Bấm nút Kiểm tra ống kính khác | Màn hình: “Kiểm tra ống kính lắp được: chọn ống kính”; Thân máy đã chọn: “Nikon D3100 DSLR Camera with 18-55mm f/3.5-5.6 Auto Focus-S Nikkor Zoom Lens (Discontinued by Manufacturer)”; Danh sách kết quả tìm: 1 mục | Màn hình: “Kiểm tra ống kính lắp được: chọn ống kính”; Thân máy đã chọn: “Nikon D3100 DSLR Camera with 18-55mm f/3.5-5.6 Auto Focus-S Nikkor Zoom Lens (Discontinued by Manufacturer)”; Danh sách kết quả tìm: 1 mục | Đạt |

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
| 1 | ten: Canon EF 24-70mm f/4.0L is USM Standard Zoom Lens - 6313B002; thong_so: ngàm Canon EF, Full-frame, 24–70 mm | ten: Canon EF 24-70mm f/4.0L is USM Standard Zoom Lens - 6313B002; thong_so: ngàm Canon EF, Full-frame, 24–70 mm | có |

**Bước 7, danh sách kết quả tìm**

| TT | Mong đợi | Thực tế | Khớp |
|---|---|---|---|
| 1 | ten: Canon EF 24-70mm f/4.0L is USM Standard Zoom Lens - 6313B002; thong_so: ngàm Canon EF, Full-frame, 24–70 mm | ten: Canon EF 24-70mm f/4.0L is USM Standard Zoom Lens - 6313B002; thong_so: ngàm Canon EF, Full-frame, 24–70 mm | có |


Yêu cầu trình duyệt gửi tới Spring Boot: GET /api/products?keyword=d3100&type=than → 200, GET /api/products?keyword=canon+ef+24-70mm+f%2F4&type=ong → 200, GET /api/compatibility?body_id=9022&lens_id=13448 → 200, GET /api/compatibility?body_id=9022&lens_id=13448 → 200.
Lỗi JavaScript trên trang: không có.

## Ảnh màn hình

Bước 1: Mở ứng dụng

![Bước 1](anh/HD6_01.png)

Bước 2: Bấm nút Kiểm tra ống kính lắp được

![Bước 2](anh/HD6_02.png)

Bước 3: Nhập tên thân máy = d3100 và bấm nút Tìm

![Bước 3](anh/HD6_03.png)

Bước 4: Bấm thân máy Nikon D3100 DSLR Camera with 18-55mm f/3.5-5.6 Auto Focus-S Nikkor Zoom Lens (Discontinued by Manufacturer)

![Bước 4](anh/HD6_04.png)

Bước 5: Nhập tên ống kính = canon ef 24-70mm f/4 và bấm nút Tìm

![Bước 5](anh/HD6_05.png)

Bước 6: Bấm ống kính Canon EF 24-70mm f/4.0L is USM Standard Zoom Lens - 6313B002

![Bước 6](anh/HD6_06.png)

Bước 7: Bấm nút Kiểm tra ống kính khác

![Bước 7](anh/HD6_07.png)

## Dữ liệu sau khi kiểm thử

Không bảng nào thay đổi: script in lại các bảng ở mục dữ liệu trước ngay sau khi chạy và so từng dòng, giống hệt (mọi chức năng trong ca chỉ đọc dữ liệu).

## Kết luận: Đạt
