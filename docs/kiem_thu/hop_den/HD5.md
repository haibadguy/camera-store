# HD5. Nikon D3100 với ống Nikon AF-S DX 35mm f/1.8G

- Module: MD2. Use case: UC5 Kiểm tra ống kính lắp được với thân máy (gồm Chọn thân máy, Chọn ống kính).
- Lần chạy: `results/kiem_thu/hop_den_20261215_lan2` (commit `69907c2`, msedge 159.0.4402.55). Kết quả mong đợi định trước lúc 2026-12-15 22:58:39 (`mong_doi.json`), trình duyệt chạy lúc 2026-12-15 22:58:40.
- Mục đích: cặp cùng ngàm: hiện mức lắp được và luật quyết định mức; nút Kiểm tra ống kính khác quay về danh sách ống.

## Dữ liệu trước khi kiểm thử

In từ CSDL H2 bằng `tools/kiem_thu/InDuLieuCsdl.java` ngay trước khi chạy.

**tblSanPham: thân máy có tên chứa "d3100"**

| id | asin | ten | loai | ngam | khoCamBien | laMayPhim | ngamKhongChac | tieuCuNhoNhat | tieuCuLonNhat | khauDoTaiTieuCuNhoNhat | khauDoTaiTieuCuLonNhat | danhMuc | trongMaTran | soOngM1 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 5990 | B005PREXF6 | Nikon D3100 Digital SLR Camera Body (Kit Box) No Lens Included - International Version (No Warranty) | than | nikon_f | apsc | FALSE | FALSE | NULL | NULL | NULL | NULL | Electronics > Camera & Photo > Digital Cameras > DSLR Cameras | TRUE | 219 |
| 8954 | B00CCGZ6PO | Nikon D3100 14.2MP Digital SLR Double-Zoom Lens Kit with 18-55mm and 55-200mm DX Zoom Lenses (Black) (Discontinued by Manufacturer) | than | nikon_f | apsc | FALSE | FALSE | NULL | NULL | NULL | NULL | Electronics > Camera & Photo > Digital Cameras > DSLR Cameras | TRUE | 219 |
| 9022 | B00CIRLDC2 | Nikon D3100 DSLR Camera with 18-55mm f/3.5-5.6 Auto Focus-S Nikkor Zoom Lens (Discontinued by Manufacturer) | than | nikon_f | apsc | FALSE | FALSE | NULL | NULL | NULL | NULL | Electronics > Camera & Photo > Digital Cameras > DSLR Cameras | TRUE | 219 |

**tblSanPham: ống kính có tên chứa "nikon 35mm 1.8g"**

| id | asin | ten | loai | ngam | khoCamBien | laMayPhim | ngamKhongChac | tieuCuNhoNhat | tieuCuLonNhat | khauDoTaiTieuCuNhoNhat | khauDoTaiTieuCuLonNhat | danhMuc | trongMaTran | soOngM1 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 2560 | B001RTTO4Q | Nikon 35mm f/1.8G AF-S DX | ong | nikon_f | apsc | FALSE | FALSE | 35.0 | 35.0 | 1.8 | 1.8 | Electronics > Camera & Photo > Lenses > Camera Lenses > SLR Camera Lenses | TRUE | 0 |
| 2981 | B002MVHZ0S | Nikon 35mm F/1.8G AF-S DX Nikkor Lens with Deluxe Accessory Kit | ong | nikon_f | apsc | FALSE | FALSE | 35.0 | 35.0 | 1.8 | 1.8 | Electronics > Camera & Photo > Accessories > Accessory Bundles | TRUE | 0 |
| 12283 | B00P2NZLYA | Nikon 35mm f/1.8G AF-S DX Lens + Pixi-Basic Accessory Bundle | ong | nikon_f | apsc | FALSE | FALSE | 35.0 | 35.0 | 1.8 | 1.8 | Electronics > Camera & Photo > Accessories > Digital Camera Accessories > Accessory Kits | TRUE | 0 |
| 13212 | B00V8VMLA2 | Nikon AF-S DX NIKKOR 35mm f/1.8G Lens with Auto Focus for Nikon DSLR Cameras, 2183, Black | ong | nikon_f | apsc | FALSE | FALSE | 35.0 | 35.0 | 1.8 | 1.8 | Electronics > Camera & Photo > Lenses > Camera Lenses > SLR Camera Lenses | TRUE | 0 |
| 13322 | B00W3SCHNU | Nikon 35mm f/1.8G AF-S DX Lens for Nikon DSLR Cameras (Renewed) | ong | nikon_f | apsc | FALSE | FALSE | 35.0 | 35.0 | 1.8 | 1.8 | Electronics > Camera & Photo > Lenses > Camera Lenses > SLR Camera Lenses | TRUE | 0 |
| 13438 | B00WUI6M5C | Nikon AF-S NIKKOR 35mm f/1.8G ED Fixed Zoom Lens with Auto Focus for Nikon DSLR Cameras | ong | nikon_f | ff | FALSE | FALSE | 35.0 | 35.0 | 1.8 | 1.8 | Electronics > Camera & Photo > Lenses > Camera Lenses > SLR Camera Lenses | TRUE | 0 |

**tblTuongThich: ô (9022, 13212)**

| id | idThanMay | idOngKinh | muc | maLuat |
|---|---|---|---|---|
| 216346 | 9022 | 13212 | compatible_with | same_mount_lens_covers_body |

**tblTuongThich: ống 13212 có trong ma trận không**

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
| 5 | Nhập tên ống kính = nikon 35mm 1.8g và bấm nút Tìm | Màn hình: “Kiểm tra ống kính lắp được: chọn ống kính”; Thân máy đã chọn: “Nikon D3100 DSLR Camera with 18-55mm f/3.5-5.6 Auto Focus-S Nikkor Zoom Lens (Discontinued by Manufacturer)”; Danh sách kết quả tìm: 6 mục | Màn hình: “Kiểm tra ống kính lắp được: chọn ống kính”; Thân máy đã chọn: “Nikon D3100 DSLR Camera with 18-55mm f/3.5-5.6 Auto Focus-S Nikkor Zoom Lens (Discontinued by Manufacturer)”; Danh sách kết quả tìm: 6 mục | Đạt |
| 6 | Bấm ống kính Nikon AF-S DX NIKKOR 35mm f/1.8G Lens with Auto Focus for Nikon DSLR Cameras, 2183, Black | Màn hình: “Kết quả kiểm tra ống kính lắp được”; Thân máy đã chọn: “Nikon D3100 DSLR Camera with 18-55mm f/3.5-5.6 Auto Focus-S Nikkor Zoom Lens (Discontinued by Manufacturer)”; Ống kính đã chọn: “Nikon AF-S DX NIKKOR 35mm f/1.8G Lens with Auto Focus for Nikon DSLR Cameras, 2183, Black”; Kết luận: “Lắp được”; Mã mức: “compatible_with”; Nghĩa của mức: “lắp trực tiếp, đủ khung hình”; Dòng luật: “Luật quyết định mức: same_mount_lens_covers_body”; Hộp báo lỗi: không có | Màn hình: “Kết quả kiểm tra ống kính lắp được”; Thân máy đã chọn: “Nikon D3100 DSLR Camera with 18-55mm f/3.5-5.6 Auto Focus-S Nikkor Zoom Lens (Discontinued by Manufacturer)”; Ống kính đã chọn: “Nikon AF-S DX NIKKOR 35mm f/1.8G Lens with Auto Focus for Nikon DSLR Cameras, 2183, Black”; Kết luận: “Lắp được”; Mã mức: “compatible_with”; Nghĩa của mức: “lắp trực tiếp, đủ khung hình”; Dòng luật: “Luật quyết định mức: same_mount_lens_covers_body”; Hộp báo lỗi: không có | Đạt |
| 7 | Bấm nút Kiểm tra ống kính khác | Màn hình: “Kiểm tra ống kính lắp được: chọn ống kính”; Thân máy đã chọn: “Nikon D3100 DSLR Camera with 18-55mm f/3.5-5.6 Auto Focus-S Nikkor Zoom Lens (Discontinued by Manufacturer)”; Danh sách kết quả tìm: 6 mục | Màn hình: “Kiểm tra ống kính lắp được: chọn ống kính”; Thân máy đã chọn: “Nikon D3100 DSLR Camera with 18-55mm f/3.5-5.6 Auto Focus-S Nikkor Zoom Lens (Discontinued by Manufacturer)”; Danh sách kết quả tìm: 6 mục | Đạt |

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
| 1 | ten: Nikon 35mm f/1.8G AF-S DX; thong_so: ngàm Nikon F, APS-C, 35 mm | ten: Nikon 35mm f/1.8G AF-S DX; thong_so: ngàm Nikon F, APS-C, 35 mm | có |
| 2 | ten: Nikon 35mm F/1.8G AF-S DX Nikkor Lens with Deluxe Accessory Kit; thong_so: ngàm Nikon F, APS-C, 35 mm | ten: Nikon 35mm F/1.8G AF-S DX Nikkor Lens with Deluxe Accessory Kit; thong_so: ngàm Nikon F, APS-C, 35 mm | có |
| 3 | ten: Nikon 35mm f/1.8G AF-S DX Lens + Pixi-Basic Accessory Bundle; thong_so: ngàm Nikon F, APS-C, 35 mm | ten: Nikon 35mm f/1.8G AF-S DX Lens + Pixi-Basic Accessory Bundle; thong_so: ngàm Nikon F, APS-C, 35 mm | có |
| 4 | ten: Nikon AF-S DX NIKKOR 35mm f/1.8G Lens with Auto Focus for Nikon DSLR Cameras, 2183, Black; thong_so: ngàm Nikon F, APS-C, 35 mm | ten: Nikon AF-S DX NIKKOR 35mm f/1.8G Lens with Auto Focus for Nikon DSLR Cameras, 2183, Black; thong_so: ngàm Nikon F, APS-C, 35 mm | có |
| 5 | ten: Nikon 35mm f/1.8G AF-S DX Lens for Nikon DSLR Cameras (Renewed); thong_so: ngàm Nikon F, APS-C, 35 mm | ten: Nikon 35mm f/1.8G AF-S DX Lens for Nikon DSLR Cameras (Renewed); thong_so: ngàm Nikon F, APS-C, 35 mm | có |
| 6 | ten: Nikon AF-S NIKKOR 35mm f/1.8G ED Fixed Zoom Lens with Auto Focus for Nikon DSLR Cameras; thong_so: ngàm Nikon F, Full-frame, 35 mm | ten: Nikon AF-S NIKKOR 35mm f/1.8G ED Fixed Zoom Lens with Auto Focus for Nikon DSLR Cameras; thong_so: ngàm Nikon F, Full-frame, 35 mm | có |

**Bước 7, danh sách kết quả tìm**

| TT | Mong đợi | Thực tế | Khớp |
|---|---|---|---|
| 1 | ten: Nikon 35mm f/1.8G AF-S DX; thong_so: ngàm Nikon F, APS-C, 35 mm | ten: Nikon 35mm f/1.8G AF-S DX; thong_so: ngàm Nikon F, APS-C, 35 mm | có |
| 2 | ten: Nikon 35mm F/1.8G AF-S DX Nikkor Lens with Deluxe Accessory Kit; thong_so: ngàm Nikon F, APS-C, 35 mm | ten: Nikon 35mm F/1.8G AF-S DX Nikkor Lens with Deluxe Accessory Kit; thong_so: ngàm Nikon F, APS-C, 35 mm | có |
| 3 | ten: Nikon 35mm f/1.8G AF-S DX Lens + Pixi-Basic Accessory Bundle; thong_so: ngàm Nikon F, APS-C, 35 mm | ten: Nikon 35mm f/1.8G AF-S DX Lens + Pixi-Basic Accessory Bundle; thong_so: ngàm Nikon F, APS-C, 35 mm | có |
| 4 | ten: Nikon AF-S DX NIKKOR 35mm f/1.8G Lens with Auto Focus for Nikon DSLR Cameras, 2183, Black; thong_so: ngàm Nikon F, APS-C, 35 mm | ten: Nikon AF-S DX NIKKOR 35mm f/1.8G Lens with Auto Focus for Nikon DSLR Cameras, 2183, Black; thong_so: ngàm Nikon F, APS-C, 35 mm | có |
| 5 | ten: Nikon 35mm f/1.8G AF-S DX Lens for Nikon DSLR Cameras (Renewed); thong_so: ngàm Nikon F, APS-C, 35 mm | ten: Nikon 35mm f/1.8G AF-S DX Lens for Nikon DSLR Cameras (Renewed); thong_so: ngàm Nikon F, APS-C, 35 mm | có |
| 6 | ten: Nikon AF-S NIKKOR 35mm f/1.8G ED Fixed Zoom Lens with Auto Focus for Nikon DSLR Cameras; thong_so: ngàm Nikon F, Full-frame, 35 mm | ten: Nikon AF-S NIKKOR 35mm f/1.8G ED Fixed Zoom Lens with Auto Focus for Nikon DSLR Cameras; thong_so: ngàm Nikon F, Full-frame, 35 mm | có |


Yêu cầu trình duyệt gửi tới Spring Boot: GET /api/products?keyword=d3100&type=than → 200, GET /api/products?keyword=nikon+35mm+1.8g&type=ong → 200, GET /api/compatibility?body_id=9022&lens_id=13212 → 200, GET /api/compatibility?body_id=9022&lens_id=13212 → 200.
Lỗi JavaScript trên trang: không có.

## Ảnh màn hình

Bước 1: Mở ứng dụng

![Bước 1](anh/HD5_01.png)

Bước 2: Bấm nút Kiểm tra ống kính lắp được

![Bước 2](anh/HD5_02.png)

Bước 3: Nhập tên thân máy = d3100 và bấm nút Tìm

![Bước 3](anh/HD5_03.png)

Bước 4: Bấm thân máy Nikon D3100 DSLR Camera with 18-55mm f/3.5-5.6 Auto Focus-S Nikkor Zoom Lens (Discontinued by Manufacturer)

![Bước 4](anh/HD5_04.png)

Bước 5: Nhập tên ống kính = nikon 35mm 1.8g và bấm nút Tìm

![Bước 5](anh/HD5_05.png)

Bước 6: Bấm ống kính Nikon AF-S DX NIKKOR 35mm f/1.8G Lens with Auto Focus for Nikon DSLR Cameras, 2183, Black

![Bước 6](anh/HD5_06.png)

Bước 7: Bấm nút Kiểm tra ống kính khác

![Bước 7](anh/HD5_07.png)

## Dữ liệu sau khi kiểm thử

Không bảng nào thay đổi: script in lại các bảng ở mục dữ liệu trước ngay sau khi chạy và so từng dòng, giống hệt (mọi chức năng trong ca chỉ đọc dữ liệu).

## Kết luận: Đạt
