# HD3. Thành viên tv1476 có thân máy chưa có trong bảng tương thích

- Module: MD1. Use case: UC1 Đăng nhập, UC2 Xem sản phẩm được tư vấn.
- Lần chạy: `results/kiem_thu/hop_den_20261215_lan2` (commit `69907c2`, msedge 159.0.4402.55). Kết quả mong đợi định trước lúc 2026-12-15 22:58:39 (`mong_doi.json`), trình duyệt chạy lúc 2026-12-15 22:58:40.
- Mục đích: người có một thân máy ngoài bảng tương thích thì hệ thống không ẩn ống kính nào (QĐ 4-9) và nói rõ lý do.

## Dữ liệu trước khi kiểm thử

In từ CSDL H2 bằng `tools/kiem_thu/InDuLieuCsdl.java` ngay trước khi chạy.

**tblThanhVien**

| id | tenDangNhap | matKhau (20 ký tự đầu) |
|---|---|---|
| 1476 | tv1476 | $2a$10$Rl.Hi6U4jhZmf… |

**tblDanhGia (kèm tên, loại, ngàm của sản phẩm)**

| id | idThanhVien | idSanPham | ten | loai | ngam | soSao | thoiDiem |
|---|---|---|---|---|---|---|---|
| 12884 | 1476 | 9663 | Amazon Basics Gadget Messenger Bag, Black | phu_kien | khong_co | 5 | 2018-06-21T05:23:57.680Z |
| 12885 | 1476 | 22020 | Joby GorillaPod 3K Video PRO, Black (JB01562) | phu_kien | khong_co | 5 | 2018-06-21T05:27:21.832Z |
| 12886 | 1476 | 18867 | Canon Cameras US 2252C001 EOS Rebel SL2 (WH) EF-S 18-55mm f/4-5.6 STM (BK) Digital SLR Camera Kit, 3", White | than | canon_efs | 3 | 2018-06-21T05:32:35.230Z |
| 12887 | 1476 | 16712 | Canon EF-S 24mm f/2.8 STM Lens | ong | canon_efs | 5 | 2018-06-21T05:34:12.619Z |
| 12888 | 1476 | 17375 | Canon Cameras US 24.2 Digital SLR Camera with 3-Inch LCD, Black (1894C001) | than | khong_ro | 5 | 2018-06-21T05:40:03.100Z |
| 12889 | 1476 | 16643 | PANASONIC LUMIX G85 4K Digital Camera, 12-60mm Power O.I.S. Lens, with Vario 45-150mm F4.0-5.6 ASPH Mirrorless Camera Lens with Optical Stabilizer | than | mft | 5 | 2018-06-21T05:40:12.319Z |
| 12890 | 1476 | 14112 | Peak Design Clutch CL-2 Quick-Attaching, Quick-Adjusting Black Hand | phu_kien | khong_co | 5 | 2019-01-17T13:34:06.163Z |

**tblSanPham: thân máy trong lịch sử**

| id | asin | ten | loai | ngam | khoCamBien | laMayPhim | ngamKhongChac | tieuCuNhoNhat | tieuCuLonNhat | khauDoTaiTieuCuNhoNhat | khauDoTaiTieuCuLonNhat | danhMuc | trongMaTran | soOngM1 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 16643 | B01LYCI04D | PANASONIC LUMIX G85 4K Digital Camera, 12-60mm Power O.I.S. Lens, with Vario 45-150mm F4.0-5.6 ASPH Mirrorless Camera Lens with Optical Stabilizer | than | mft | khac | FALSE | FALSE | NULL | NULL | NULL | NULL | Electronics > Camera & Photo > Digital Cameras > Mirrorless Cameras | TRUE | 103 |
| 17375 | B06W2KWJKY | Canon Cameras US 24.2 Digital SLR Camera with 3-Inch LCD, Black (1894C001) | than | khong_ro | NULL | FALSE | FALSE | NULL | NULL | NULL | NULL | Electronics > Camera & Photo > Digital Cameras > DSLR Cameras | FALSE | 0 |
| 18867 | B076BX9QXC | Canon Cameras US 2252C001 EOS Rebel SL2 (WH) EF-S 18-55mm f/4-5.6 STM (BK) Digital SLR Camera Kit, 3", White | than | canon_efs | apsc | FALSE | FALSE | NULL | NULL | NULL | NULL | Electronics > Camera & Photo > Digital Cameras > DSLR Cameras | TRUE | 286 |

**tblTuongThich: số ô theo mức của mỗi thân**

| idThanMay | muc | soO |
|---|---|---|
| 16643 | compatible_with | 103 |
| 16643 | incompatible | 912 |
| 16643 | requires_adapter | 18 |
| 18867 | compatible_with | 286 |
| 18867 | incompatible | 747 |

**tblSanPham: 10 sản phẩm dịch vụ gợi ý**

| id | asin | ten | loai | ngam | khoCamBien | laMayPhim | ngamKhongChac | tieuCuNhoNhat | tieuCuLonNhat | khauDoTaiTieuCuNhoNhat | khauDoTaiTieuCuLonNhat | danhMuc | trongMaTran | soOngM1 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 6211 | B0064I7J2E | Sigma 17-50mm f/2.8 EX DC OS HSM FLD Large Aperture Standard Zoom Lens for Nikon Digital DSLR Camera | ong | nikon_f | apsc | FALSE | TRUE | 17.0 | 50.0 | 2.8 | 2.8 | Electronics > Camera & Photo > Lenses > Camera Lenses > SLR Camera Lenses | FALSE | 0 |
| 6296 | B0067HY7HW | Tiffen 52UVP 52mm UV Protection Filter,black | phu_kien | khong_co | NULL | FALSE | FALSE | NULL | NULL | NULL | NULL | Electronics > Camera & Photo > Accessories > Filters & Accessories > Skylight & UV Filters | FALSE | 0 |
| 12508 | B00QEXM4YC | YONGNUO YN50mm F1.8 Lens Large Aperture Auto Focus Lens Compatible with Canon EF Mount EOS Camera | ong | canon_ef | khong_ro | FALSE | FALSE | 50.0 | 50.0 | 1.8 | 1.8 | Electronics > Camera & Photo > Lenses > Camera Lenses > SLR Camera Lenses | TRUE | 0 |
| 12951 | B00TG5FPHS | Canon EF-S 55-250mm f/4.0-5.6 IS II Telephoto Zoom Lens | ong | canon_efs | apsc | FALSE | FALSE | 55.0 | 250.0 | 4.0 | 5.6 | Electronics > Camera & Photo > Lenses > Camera Lenses > SLR Camera Lenses | TRUE | 0 |
| 13063 | B00UB7ZUBG | Canon EF 85mm f/1.8 USM Medium Telephoto Lens for Canon SLR Cameras - Fixed | ong | canon_ef | ff | FALSE | FALSE | 85.0 | 85.0 | 1.8 | 1.8 | Electronics > Camera & Photo > Lenses > Camera Lenses > SLR Camera Lenses | TRUE | 0 |
| 13419 | B00WUI07XK | Canon Cameras US 2514A002 EF 50mm f/1.8 II Camera Lens - Fixed (Discontinued by Manufacturer) | ong | canon_ef | ff | FALSE | FALSE | 50.0 | 50.0 | 1.8 | 1.8 | Electronics > Camera & Photo > Lenses > Camera Lenses > SLR Camera Lenses | TRUE | 0 |
| 14375 | B015IYIFTU | Amazon Basics UV Protection Camera Lens Filter - 67mm | phu_kien | khong_co | NULL | FALSE | FALSE | NULL | NULL | NULL | NULL | Electronics > Camera & Photo > Accessories > Filters & Accessories > Skylight & UV Filters | FALSE | 0 |
| 19161 | B0785NMZFJ | Canon EF 50mm f/1.8 STM Lens | ong | canon_ef | ff | FALSE | FALSE | 50.0 | 50.0 | 1.8 | 1.8 | Electronics > Camera & Photo > Lenses > Camera Lenses > SLR Camera Lenses | TRUE | 0 |
| 19275 | B078TMMDZZ | Canon EF-S 10-18mm f/4.5-5.6 is STM Lens, Lens Only | ong | canon_efs | apsc | FALSE | FALSE | 10.0 | 18.0 | 4.5 | 5.6 | Electronics > Camera & Photo > Lenses > Camera Lenses > SLR Camera Lenses | TRUE | 0 |
| 19651 | B07BX4X77P | Amazon Basics 60-Inch Lightweight Tripod With Bag, Black | phu_kien | khong_co | NULL | FALSE | FALSE | NULL | NULL | NULL | NULL | Electronics > Camera & Photo > Tripods & Monopods > Complete Tripods | FALSE | 0 |

**tblPhuHopMucDich: mục đích chụp của các ống kính được gợi ý**

| id | idOngKinh | ma | ten |
|---|---|---|---|
| 306 | 6211 | phong_canh | phong cảnh |
| 508 | 12951 | the_thao_chim | thể thao / chim |
| 519 | 13063 | chan_dung | chân dung |
| 807 | 19275 | phong_canh | phong cảnh |

## Kịch bản và kết quả

| Bước | Thao tác | Kết quả mong đợi | Kết quả thực tế | Đạt |
|---|---|---|---|---|
| 1 | Mở ứng dụng | Màn hình: “Trang chủ”; Các nút: “Tìm kiếm sản phẩm”, “Kiểm tra ống kính lắp được”, “Đăng nhập”; Thanh trên ghi: không có | Màn hình: “Trang chủ”; Các nút: “Tìm kiếm sản phẩm”, “Kiểm tra ống kính lắp được”, “Đăng nhập”; Thanh trên ghi: không có | Đạt |
| 2 | Bấm nút Đăng nhập | Màn hình: “Đăng nhập”; Các ô nhập: “Tên đăng nhập”, “Mật khẩu”; Các nút: “← Quay lại”, “Đăng nhập” | Màn hình: “Đăng nhập”; Các ô nhập: “Tên đăng nhập”, “Mật khẩu”; Các nút: “← Quay lại”, “Đăng nhập” | Đạt |
| 3 | Nhập tên đăng nhập = tv1476, mật khẩu = camera2026 và bấm nút Đăng nhập | Màn hình: “Trang chính thành viên”; Lời chào ghi tên: “tv1476”; Thanh trên ghi: “Thành viên: tv1476”; Các nút: “Xem sản phẩm được tư vấn”, “Xem lịch sử đánh giá”, “Tìm kiếm sản phẩm”, “Kiểm tra ống kính lắp được”, “Đăng xuất” | Màn hình: “Trang chính thành viên”; Lời chào ghi tên: “tv1476”; Thanh trên ghi: “Thành viên: tv1476”; Các nút: “Xem sản phẩm được tư vấn”, “Xem lịch sử đánh giá”, “Tìm kiếm sản phẩm”, “Kiểm tra ống kính lắp được”, “Đăng xuất” | Đạt |
| 4 | Bấm nút Xem sản phẩm được tư vấn | Màn hình: “Sản phẩm được tư vấn”; Thân máy: 3 mục; Dòng số ống kính bị ẩn: “Chưa ẩn ống kính nào: máy Canon Cameras US 24.2 Digital SLR Camera with 3-Inch LCD, Black (1894C001) chưa có trong bảng tương thích nên hệ thống không chắc ống kính nào không lắp được.”; Danh sách gợi ý: 10 mục | Màn hình: “Sản phẩm được tư vấn”; Thân máy: 3 mục; Dòng số ống kính bị ẩn: “Chưa ẩn ống kính nào: máy Canon Cameras US 24.2 Digital SLR Camera with 3-Inch LCD, Black (1894C001) chưa có trong bảng tương thích nên hệ thống không chắc ống kính nào không lắp được.”; Danh sách gợi ý: 10 mục | Đạt |

### So từng mục

**Bước 4, thân máy** (không xét thứ tự)

| TT | Mong đợi | Thực tế | Khớp |
|---|---|---|---|
| 1 | ten: Canon Cameras US 2252C001 EOS Rebel SL2 (WH) EF-S 18-55mm f/4-5.6 STM (BK) Digital SLR Camera Kit, 3", White; thong_so: ngàm Canon EF-S, APS-C | ten: Canon Cameras US 2252C001 EOS Rebel SL2 (WH) EF-S 18-55mm f/4-5.6 STM (BK) Digital SLR Camera Kit, 3", White; thong_so: ngàm Canon EF-S, APS-C | có |
| 2 | ten: Canon Cameras US 24.2 Digital SLR Camera with 3-Inch LCD, Black (1894C001); thong_so: ngàm chưa xác định · chưa có trong bảng tương thích | ten: Canon Cameras US 24.2 Digital SLR Camera with 3-Inch LCD, Black (1894C001); thong_so: ngàm chưa xác định · chưa có trong bảng tương thích | có |
| 3 | ten: PANASONIC LUMIX G85 4K Digital Camera, 12-60mm Power O.I.S. Lens, with Vario 45-150mm F4.0-5.6 ASPH Mirrorless Camera Lens with Optical Stabilizer; thong_so: ngàm Micro Four Thirds, khổ khác | ten: PANASONIC LUMIX G85 4K Digital Camera, 12-60mm Power O.I.S. Lens, with Vario 45-150mm F4.0-5.6 ASPH Mirrorless Camera Lens with Optical Stabilizer; thong_so: ngàm Micro Four Thirds, khổ khác | có |

**Bước 4, danh sách gợi ý**

| TT | Mong đợi | Thực tế | Khớp |
|---|---|---|---|
| 1 | hang: 1; nhan: ống kính; ten: Canon EF 50mm f/1.8 STM Lens; giai_thich: Gợi ý Canon EF 50mm f/1.8 STM Lens vì ống này lắp trực tiếp được trên Canon Cameras US 2252C001 EOS Rebel SL2 (WH) EF-S 18-55mm f/4-5.6 STM… bạn đã đánh giá (ngàm canon_efs). | hang: 1; nhan: ống kính; ten: Canon EF 50mm f/1.8 STM Lens; giai_thich: Gợi ý Canon EF 50mm f/1.8 STM Lens vì ống này lắp trực tiếp được trên Canon Cameras US 2252C001 EOS Rebel SL2 (WH) EF-S 18-55mm f/4-5.6 STM… bạn đã đánh giá (ngàm canon_efs). | có |
| 2 | hang: 2; nhan: phụ kiện; ten: Amazon Basics 60-Inch Lightweight Tripod With Bag, Black | hang: 2; nhan: phụ kiện; ten: Amazon Basics 60-Inch Lightweight Tripod With Bag, Black | có |
| 3 | hang: 3; nhan: phụ kiện; ten: Tiffen 52UVP 52mm UV Protection Filter,black | hang: 3; nhan: phụ kiện; ten: Tiffen 52UVP 52mm UV Protection Filter,black | có |
| 4 | hang: 4; nhan: ống kính; ten: YONGNUO YN50mm F1.8 Lens Large Aperture Auto Focus Lens Compatible with Canon EF Mount EOS Camera; giai_thich: Gợi ý YONGNUO YN50mm F1.8 Lens Large Aperture Auto Focus Lens Compatible wi… vì ống này lắp trực tiếp được trên Canon Cameras US 2252C001 EOS Rebel SL2 (WH) EF-S 18-55mm f/4-5.6 STM… bạn đã đánh giá (ngàm canon_efs). | hang: 4; nhan: ống kính; ten: YONGNUO YN50mm F1.8 Lens Large Aperture Auto Focus Lens Compatible with Canon EF Mount EOS Camera; giai_thich: Gợi ý YONGNUO YN50mm F1.8 Lens Large Aperture Auto Focus Lens Compatible wi… vì ống này lắp trực tiếp được trên Canon Cameras US 2252C001 EOS Rebel SL2 (WH) EF-S 18-55mm f/4-5.6 STM… bạn đã đánh giá (ngàm canon_efs). | có |
| 5 | hang: 5; nhan: ống kính; ten: Canon Cameras US 2514A002 EF 50mm f/1.8 II Camera Lens - Fixed (Discontinued by Manufacturer); giai_thich: Gợi ý Canon Cameras US 2514A002 EF 50mm f/1.8 II Camera Lens - Fixed (Disco… vì ống này lắp trực tiếp được trên Canon Cameras US 2252C001 EOS Rebel SL2 (WH) EF-S 18-55mm f/4-5.6 STM… bạn đã đánh giá (ngàm canon_efs). | hang: 5; nhan: ống kính; ten: Canon Cameras US 2514A002 EF 50mm f/1.8 II Camera Lens - Fixed (Discontinued by Manufacturer); giai_thich: Gợi ý Canon Cameras US 2514A002 EF 50mm f/1.8 II Camera Lens - Fixed (Disco… vì ống này lắp trực tiếp được trên Canon Cameras US 2252C001 EOS Rebel SL2 (WH) EF-S 18-55mm f/4-5.6 STM… bạn đã đánh giá (ngàm canon_efs). | có |
| 6 | hang: 6; nhan: ống kính; ten: Canon EF-S 10-18mm f/4.5-5.6 is STM Lens, Lens Only; giai_thich: Gợi ý Canon EF-S 10-18mm f/4.5-5.6 is STM Lens, Lens Only vì ống này lắp trực tiếp được trên Canon Cameras US 2252C001 EOS Rebel SL2 (WH) EF-S 18-55mm f/4-5.6 STM… bạn đã đánh giá (ngàm canon_efs), và phù hợp chụp phong cảnh (tiêu cự 10-18 mm, khẩu độ tối đa f/4.5-5.6). | hang: 6; nhan: ống kính; ten: Canon EF-S 10-18mm f/4.5-5.6 is STM Lens, Lens Only; giai_thich: Gợi ý Canon EF-S 10-18mm f/4.5-5.6 is STM Lens, Lens Only vì ống này lắp trực tiếp được trên Canon Cameras US 2252C001 EOS Rebel SL2 (WH) EF-S 18-55mm f/4-5.6 STM… bạn đã đánh giá (ngàm canon_efs), và phù hợp chụp phong cảnh (tiêu cự 10-18 mm, khẩu độ tối đa f/4.5-5.6). | có |
| 7 | hang: 7; nhan: phụ kiện; ten: Amazon Basics UV Protection Camera Lens Filter - 67mm | hang: 7; nhan: phụ kiện; ten: Amazon Basics UV Protection Camera Lens Filter - 67mm | có |
| 8 | hang: 8; nhan: ống kính; ten: Canon EF 85mm f/1.8 USM Medium Telephoto Lens for Canon SLR Cameras - Fixed; giai_thich: Gợi ý Canon EF 85mm f/1.8 USM Medium Telephoto Lens for Canon SLR Cameras -… vì ống này lắp trực tiếp được trên Canon Cameras US 2252C001 EOS Rebel SL2 (WH) EF-S 18-55mm f/4-5.6 STM… bạn đã đánh giá (ngàm canon_efs), và phù hợp chụp chân dung (tiêu cự 85 mm, khẩu độ tối đa f/1.8). | hang: 8; nhan: ống kính; ten: Canon EF 85mm f/1.8 USM Medium Telephoto Lens for Canon SLR Cameras - Fixed; giai_thich: Gợi ý Canon EF 85mm f/1.8 USM Medium Telephoto Lens for Canon SLR Cameras -… vì ống này lắp trực tiếp được trên Canon Cameras US 2252C001 EOS Rebel SL2 (WH) EF-S 18-55mm f/4-5.6 STM… bạn đã đánh giá (ngàm canon_efs), và phù hợp chụp chân dung (tiêu cự 85 mm, khẩu độ tối đa f/1.8). | có |
| 9 | hang: 9; nhan: ống kính; ten: Sigma 17-50mm f/2.8 EX DC OS HSM FLD Large Aperture Standard Zoom Lens for Nikon Digital DSLR Camera | hang: 9; nhan: ống kính; ten: Sigma 17-50mm f/2.8 EX DC OS HSM FLD Large Aperture Standard Zoom Lens for Nikon Digital DSLR Camera | có |
| 10 | hang: 10; nhan: ống kính; ten: Canon EF-S 55-250mm f/4.0-5.6 IS II Telephoto Zoom Lens; giai_thich: Gợi ý Canon EF-S 55-250mm f/4.0-5.6 IS II Telephoto Zoom Lens vì ống này lắp trực tiếp được trên Canon Cameras US 2252C001 EOS Rebel SL2 (WH) EF-S 18-55mm f/4-5.6 STM… bạn đã đánh giá (ngàm canon_efs), và phù hợp chụp thể thao / chim (tiêu cự 55-250 mm, khẩu độ tối đa f/4-5.6). | hang: 10; nhan: ống kính; ten: Canon EF-S 55-250mm f/4.0-5.6 IS II Telephoto Zoom Lens; giai_thich: Gợi ý Canon EF-S 55-250mm f/4.0-5.6 IS II Telephoto Zoom Lens vì ống này lắp trực tiếp được trên Canon Cameras US 2252C001 EOS Rebel SL2 (WH) EF-S 18-55mm f/4-5.6 STM… bạn đã đánh giá (ngàm canon_efs), và phù hợp chụp thể thao / chim (tiêu cự 55-250 mm, khẩu độ tối đa f/4-5.6). | có |


Yêu cầu trình duyệt gửi tới Spring Boot: POST /api/login → 200, GET /api/recommend?user_id=1476&k=10 → 200, GET /api/recommend?user_id=1476&k=10 → 200.
Lỗi JavaScript trên trang: không có.

## Ảnh màn hình

Bước 1: Mở ứng dụng

![Bước 1](anh/HD3_01.png)

Bước 2: Bấm nút Đăng nhập

![Bước 2](anh/HD3_02.png)

Bước 3: Nhập tên đăng nhập = tv1476, mật khẩu = camera2026 và bấm nút Đăng nhập

![Bước 3](anh/HD3_03.png)

Bước 4: Bấm nút Xem sản phẩm được tư vấn

![Bước 4](anh/HD3_04.png)

## Dữ liệu sau khi kiểm thử

Không bảng nào thay đổi: script in lại các bảng ở mục dữ liệu trước ngay sau khi chạy và so từng dòng, giống hệt (mọi chức năng trong ca chỉ đọc dữ liệu).

## Kết luận: Đạt
