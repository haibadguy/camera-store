# HD8. Thành viên tv409 xem lịch sử đánh giá

- Module: MD3. Use case: UC1 Đăng nhập, UC3 Xem lịch sử đánh giá, UC6 Xem chi tiết sản phẩm.
- Lần chạy: `results/kiem_thu/hop_den_20261215_lan2` (commit `69907c2`, msedge 159.0.4402.55). Kết quả mong đợi định trước lúc 2026-12-15 22:58:39 (`mong_doi.json`), trình duyệt chạy lúc 2026-12-15 22:58:40.
- Mục đích: bảng đánh giá đúng tblDanhGia (sản phẩm, loại, số sao, ngày), thân máy dùng để lọc ống kính, chi tiết sản phẩm.

## Dữ liệu trước khi kiểm thử

In từ CSDL H2 bằng `tools/kiem_thu/InDuLieuCsdl.java` ngay trước khi chạy.

**tblThanhVien**

| id | tenDangNhap | matKhau (20 ký tự đầu) |
|---|---|---|
| 409 | tv409 | $2a$10$Rl.Hi6U4jhZmf… |

**tblDanhGia (kèm tên, loại, ngàm của sản phẩm)**

| id | idThanhVien | idSanPham | ten | loai | ngam | soSao | thoiDiem |
|---|---|---|---|---|---|---|---|
| 3606 | 409 | 155 | Tamrac 5747 Velocity 7 Photo Sling Pack (Black) | phu_kien | khong_co | 5 | 2005-04-09T17:48:31Z |
| 3607 | 409 | 1138 | Canon PowerShot IXY D800 (SD700is) 6MP Digital Elph Camera with 4x Image Stabilized Zoom - International Version | khac | khong_co | 5 | 2006-10-11T21:19:25Z |
| 3608 | 409 | 9022 | Nikon D3100 DSLR Camera with 18-55mm f/3.5-5.6 Auto Focus-S Nikkor Zoom Lens (Discontinued by Manufacturer) | than | nikon_f | 5 | 2010-09-24T06:44:24Z |
| 3609 | 409 | 6726 | Canon PowerShot SX260 HS 12.1 MP CMOS Digital Camera with 20x Image Stabilized Zoom 25mm Wide-Angle Optical Lens and 1080p HD Video (Red) | khac | khong_co | 4 | 2013-06-16T04:38:59Z |
| 3610 | 409 | 21410 | Aproca Hard Carry Travel Case fit Sony RX100 VA/ RX100 VI/ RX100 V/ RX100 IV/RX100 III /RX100 II 20.1MP Digital Camera | phu_kien | khong_co | 5 | 2020-03-11T04:16:51.276Z |

**tblSanPham: thân máy trong lịch sử**

| id | asin | ten | loai | ngam | khoCamBien | laMayPhim | ngamKhongChac | tieuCuNhoNhat | tieuCuLonNhat | khauDoTaiTieuCuNhoNhat | khauDoTaiTieuCuLonNhat | danhMuc | trongMaTran | soOngM1 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 9022 | B00CIRLDC2 | Nikon D3100 DSLR Camera with 18-55mm f/3.5-5.6 Auto Focus-S Nikkor Zoom Lens (Discontinued by Manufacturer) | than | nikon_f | apsc | FALSE | FALSE | NULL | NULL | NULL | NULL | Electronics > Camera & Photo > Digital Cameras > DSLR Cameras | TRUE | 219 |

**tblTuongThich: số ô theo mức của mỗi thân**

| idThanMay | muc | soO |
|---|---|---|
| 9022 | compatible_with | 219 |
| 9022 | incompatible | 814 |

## Kịch bản và kết quả

| Bước | Thao tác | Kết quả mong đợi | Kết quả thực tế | Đạt |
|---|---|---|---|---|
| 1 | Mở ứng dụng | Màn hình: “Trang chủ”; Các nút: “Tìm kiếm sản phẩm”, “Kiểm tra ống kính lắp được”, “Đăng nhập”; Thanh trên ghi: không có | Màn hình: “Trang chủ”; Các nút: “Tìm kiếm sản phẩm”, “Kiểm tra ống kính lắp được”, “Đăng nhập”; Thanh trên ghi: không có | Đạt |
| 2 | Bấm nút Đăng nhập | Màn hình: “Đăng nhập”; Các ô nhập: “Tên đăng nhập”, “Mật khẩu”; Các nút: “← Quay lại”, “Đăng nhập” | Màn hình: “Đăng nhập”; Các ô nhập: “Tên đăng nhập”, “Mật khẩu”; Các nút: “← Quay lại”, “Đăng nhập” | Đạt |
| 3 | Nhập tên đăng nhập = tv409, mật khẩu = camera2026 và bấm nút Đăng nhập | Màn hình: “Trang chính thành viên”; Lời chào ghi tên: “tv409”; Thanh trên ghi: “Thành viên: tv409”; Các nút: “Xem sản phẩm được tư vấn”, “Xem lịch sử đánh giá”, “Tìm kiếm sản phẩm”, “Kiểm tra ống kính lắp được”, “Đăng xuất” | Màn hình: “Trang chính thành viên”; Lời chào ghi tên: “tv409”; Thanh trên ghi: “Thành viên: tv409”; Các nút: “Xem sản phẩm được tư vấn”, “Xem lịch sử đánh giá”, “Tìm kiếm sản phẩm”, “Kiểm tra ống kính lắp được”, “Đăng xuất” | Đạt |
| 4 | Bấm nút Xem lịch sử đánh giá | Màn hình: “Lịch sử đánh giá”; Thân máy: 1 mục; Dòng số sản phẩm đã đánh giá: “5 sản phẩm đã đánh giá”; Bảng đánh giá: 5 mục | Màn hình: “Lịch sử đánh giá”; Thân máy: 1 mục; Dòng số sản phẩm đã đánh giá: “5 sản phẩm đã đánh giá”; Bảng đánh giá: 5 mục | Đạt |
| 5 | Bấm tên sản phẩm Nikon D3100 DSLR Camera with 18-55mm f/3.5-5.6 Auto Focus-S Nikkor Zoom Lens (Discontinued by Manufacturer) | Màn hình: “Chi tiết sản phẩm”; Tên sản phẩm: “Nikon D3100 DSLR Camera with 18-55mm f/3.5-5.6 Auto Focus-S Nikkor Zoom Lens (Discontinued by Manufacturer)”; Bảng thông tin: 7 dòng; Câu giải thích: không có | Màn hình: “Chi tiết sản phẩm”; Tên sản phẩm: “Nikon D3100 DSLR Camera with 18-55mm f/3.5-5.6 Auto Focus-S Nikkor Zoom Lens (Discontinued by Manufacturer)”; Bảng thông tin: 7 dòng; Câu giải thích: không có | Đạt |
| 6 | Bấm nút Quay lại | Màn hình: “Lịch sử đánh giá”; Thân máy: 1 mục; Dòng số sản phẩm đã đánh giá: “5 sản phẩm đã đánh giá”; Bảng đánh giá: 5 mục | Màn hình: “Lịch sử đánh giá”; Thân máy: 1 mục; Dòng số sản phẩm đã đánh giá: “5 sản phẩm đã đánh giá”; Bảng đánh giá: 5 mục | Đạt |

### So từng mục

**Bước 4, thân máy**

| TT | Mong đợi | Thực tế | Khớp |
|---|---|---|---|
| 1 | ten: Nikon D3100 DSLR Camera with 18-55mm f/3.5-5.6 Auto Focus-S Nikkor Zoom Lens (Discontinued by Manufacturer); thong_so: ngàm Nikon F | ten: Nikon D3100 DSLR Camera with 18-55mm f/3.5-5.6 Auto Focus-S Nikkor Zoom Lens (Discontinued by Manufacturer); thong_so: ngàm Nikon F | có |

**Bước 4, bảng đánh giá**

| TT | Mong đợi | Thực tế | Khớp |
|---|---|---|---|
| 1 | 1 · Tamrac 5747 Velocity 7 Photo Sling Pack (Black) · phụ kiện · ★★★★★ · 09/04/2005 | 1 · Tamrac 5747 Velocity 7 Photo Sling Pack (Black) · phụ kiện · ★★★★★ · 09/04/2005 | có |
| 2 | 2 · Canon PowerShot IXY D800 (SD700is) 6MP Digital Elph Camera with 4x Image Stabilized Zoom - International Version · khác · ★★★★★ · 11/10/2006 | 2 · Canon PowerShot IXY D800 (SD700is) 6MP Digital Elph Camera with 4x Image Stabilized Zoom - International Version · khác · ★★★★★ · 11/10/2006 | có |
| 3 | 3 · Nikon D3100 DSLR Camera with 18-55mm f/3.5-5.6 Auto Focus-S Nikkor Zoom Lens (Discontinued by Manufacturer) · thân máy · ★★★★★ · 24/09/2010 | 3 · Nikon D3100 DSLR Camera with 18-55mm f/3.5-5.6 Auto Focus-S Nikkor Zoom Lens (Discontinued by Manufacturer) · thân máy · ★★★★★ · 24/09/2010 | có |
| 4 | 4 · Canon PowerShot SX260 HS 12.1 MP CMOS Digital Camera with 20x Image Stabilized Zoom 25mm Wide-Angle Optical Lens and 1080p HD Video (Red) · khác · ★★★★☆ · 16/06/2013 | 4 · Canon PowerShot SX260 HS 12.1 MP CMOS Digital Camera with 20x Image Stabilized Zoom 25mm Wide-Angle Optical Lens and 1080p HD Video (Red) · khác · ★★★★☆ · 16/06/2013 | có |
| 5 | 5 · Aproca Hard Carry Travel Case fit Sony RX100 VA/ RX100 VI/ RX100 V/ RX100 IV/RX100 III /RX100 II 20.1MP Digital Camera · phụ kiện · ★★★★★ · 11/03/2020 | 5 · Aproca Hard Carry Travel Case fit Sony RX100 VA/ RX100 VI/ RX100 V/ RX100 IV/RX100 III /RX100 II 20.1MP Digital Camera · phụ kiện · ★★★★★ · 11/03/2020 | có |

**Bước 5, bảng thông tin**

| TT | Mong đợi | Thực tế | Khớp |
|---|---|---|---|
| Loại | thân máy | thân máy | có |
| Mã ASIN | B00CIRLDC2 | B00CIRLDC2 | có |
| Ngàm | Nikon F | Nikon F | có |
| Khổ cảm biến | APS-C | APS-C | có |
| Trong bảng tương thích | có | có | có |
| Số ống kính lắp trực tiếp được | 219 | 219 | có |
| Danh mục | Electronics > Camera & Photo > Digital Cameras > DSLR Cameras | Electronics > Camera & Photo > Digital Cameras > DSLR Cameras | có |

**Bước 6, thân máy**

| TT | Mong đợi | Thực tế | Khớp |
|---|---|---|---|
| 1 | ten: Nikon D3100 DSLR Camera with 18-55mm f/3.5-5.6 Auto Focus-S Nikkor Zoom Lens (Discontinued by Manufacturer); thong_so: ngàm Nikon F | ten: Nikon D3100 DSLR Camera with 18-55mm f/3.5-5.6 Auto Focus-S Nikkor Zoom Lens (Discontinued by Manufacturer); thong_so: ngàm Nikon F | có |

**Bước 6, bảng đánh giá**

| TT | Mong đợi | Thực tế | Khớp |
|---|---|---|---|
| 1 | 1 · Tamrac 5747 Velocity 7 Photo Sling Pack (Black) · phụ kiện · ★★★★★ · 09/04/2005 | 1 · Tamrac 5747 Velocity 7 Photo Sling Pack (Black) · phụ kiện · ★★★★★ · 09/04/2005 | có |
| 2 | 2 · Canon PowerShot IXY D800 (SD700is) 6MP Digital Elph Camera with 4x Image Stabilized Zoom - International Version · khác · ★★★★★ · 11/10/2006 | 2 · Canon PowerShot IXY D800 (SD700is) 6MP Digital Elph Camera with 4x Image Stabilized Zoom - International Version · khác · ★★★★★ · 11/10/2006 | có |
| 3 | 3 · Nikon D3100 DSLR Camera with 18-55mm f/3.5-5.6 Auto Focus-S Nikkor Zoom Lens (Discontinued by Manufacturer) · thân máy · ★★★★★ · 24/09/2010 | 3 · Nikon D3100 DSLR Camera with 18-55mm f/3.5-5.6 Auto Focus-S Nikkor Zoom Lens (Discontinued by Manufacturer) · thân máy · ★★★★★ · 24/09/2010 | có |
| 4 | 4 · Canon PowerShot SX260 HS 12.1 MP CMOS Digital Camera with 20x Image Stabilized Zoom 25mm Wide-Angle Optical Lens and 1080p HD Video (Red) · khác · ★★★★☆ · 16/06/2013 | 4 · Canon PowerShot SX260 HS 12.1 MP CMOS Digital Camera with 20x Image Stabilized Zoom 25mm Wide-Angle Optical Lens and 1080p HD Video (Red) · khác · ★★★★☆ · 16/06/2013 | có |
| 5 | 5 · Aproca Hard Carry Travel Case fit Sony RX100 VA/ RX100 VI/ RX100 V/ RX100 IV/RX100 III /RX100 II 20.1MP Digital Camera · phụ kiện · ★★★★★ · 11/03/2020 | 5 · Aproca Hard Carry Travel Case fit Sony RX100 VA/ RX100 VI/ RX100 V/ RX100 IV/RX100 III /RX100 II 20.1MP Digital Camera · phụ kiện · ★★★★★ · 11/03/2020 | có |


Yêu cầu trình duyệt gửi tới Spring Boot: POST /api/login → 200, GET /api/users/409/reviews → 200, GET /api/users/409/reviews → 200, GET /api/items/9022 → 200, GET /api/items/9022 → 200.
Lỗi JavaScript trên trang: không có.

## Ảnh màn hình

Bước 1: Mở ứng dụng

![Bước 1](anh/HD8_01.png)

Bước 2: Bấm nút Đăng nhập

![Bước 2](anh/HD8_02.png)

Bước 3: Nhập tên đăng nhập = tv409, mật khẩu = camera2026 và bấm nút Đăng nhập

![Bước 3](anh/HD8_03.png)

Bước 4: Bấm nút Xem lịch sử đánh giá

![Bước 4](anh/HD8_04.png)

Bước 5: Bấm tên sản phẩm Nikon D3100 DSLR Camera with 18-55mm f/3.5-5.6 Auto Focus-S Nikkor Zoom Lens (Discontinued by Manufacturer)

![Bước 5](anh/HD8_05.png)

Bước 6: Bấm nút Quay lại

![Bước 6](anh/HD8_06.png)

## Dữ liệu sau khi kiểm thử

Không bảng nào thay đổi: script in lại các bảng ở mục dữ liệu trước ngay sau khi chạy và so từng dòng, giống hệt (mọi chức năng trong ca chỉ đọc dữ liệu).

## Kết luận: Đạt
