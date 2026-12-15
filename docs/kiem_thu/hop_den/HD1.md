# HD1. Thành viên tv409 đăng nhập đúng, xem 10 sản phẩm được tư vấn và chi tiết một gợi ý

- Module: MD1. Use case: UC1 Đăng nhập, UC2 Xem sản phẩm được tư vấn, UC6 Xem chi tiết sản phẩm.
- Lần chạy: `results/kiem_thu/hop_den_20261215_lan2` (commit `69907c2`, msedge 159.0.4402.55). Kết quả mong đợi định trước lúc 2026-12-15 22:58:39 (`mong_doi.json`), trình duyệt chạy lúc 2026-12-15 22:58:40.
- Mục đích: kiểm luồng chính của MD1: thân máy dùng để lọc, số ống kính bị ẩn, 10 gợi ý đúng thứ tự dịch vụ trả, câu giải thích hiện nguyên văn, chi tiết sản phẩm đọc từ CSDL.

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

**tblSanPham: 10 sản phẩm dịch vụ gợi ý**

| id | asin | ten | loai | ngam | khoCamBien | laMayPhim | ngamKhongChac | tieuCuNhoNhat | tieuCuLonNhat | khauDoTaiTieuCuNhoNhat | khauDoTaiTieuCuLonNhat | danhMuc | trongMaTran | soOngM1 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1154 | B000EVLS4C | Canon PSC-55 Deluxe Leather Compact Case for SD430, SD500, SD550, SD600, SD630, SD700IS, SD800IS, SD850 IS, SD900,SD950IS & SD870IS 300 HS , 100 HS Canon Digital Cameras models | phu_kien | khong_co | NULL | FALSE | FALSE | NULL | NULL | NULL | NULL | Electronics > Camera & Photo > Bags & Cases > Camera Cases | FALSE | 0 |
| 1262 | B000HAOVGM | Canon PowerShot SD800 IS 7.1MP Digital Elph Camera with 3.8x Wide Angle Image-Stabilized Optical Zoom (OLD MODEL) | khac | khong_co | NULL | FALSE | FALSE | NULL | NULL | NULL | NULL | Electronics > Camera & Photo > Digital Cameras > Point & Shoot Digital Cameras | FALSE | 0 |
| 1291 | B000I7TV3W | Canon Rebel XTi DSLR Camera with EF-S 18-55mm f/3.5-5.6 Lens (OLD MODEL) | than | canon_efs | apsc | FALSE | FALSE | NULL | NULL | NULL | NULL | Electronics > Camera & Photo > Digital Cameras > DSLR Cameras | TRUE | 286 |
| 1665 | B000V9CQJI | Canon EOS 40D 10.1MP Digital SLR Camera with EF 28-135mm f/3.5-5.6 IS USM Standard Zoom Lens | than | canon_efs | apsc | FALSE | FALSE | NULL | NULL | NULL | NULL | Electronics > Camera & Photo > Digital Cameras > DSLR Cameras | TRUE | 286 |
| 1889 | B0012YARXI | Canon PowerShot SD1100IS 8MP Digital Camera with 3x Optical Image Stabilized Zoom (Blue) (OLD MODEL) | khac | khong_co | NULL | FALSE | FALSE | NULL | NULL | NULL | NULL | Electronics > Camera & Photo > Digital Cameras > Point & Shoot Digital Cameras | FALSE | 0 |
| 1890 | B0012YB17Y | Canon Digital Rebel XSI 12MP Digital SLR Camera (Silver Body Only) | than | canon_efs | apsc | FALSE | FALSE | NULL | NULL | NULL | NULL | Electronics > Camera & Photo > Digital Cameras > DSLR Cameras | TRUE | 286 |
| 4091 | B003ZSHNGS | Canon PowerShot S95 10 MP Digital Camera with 3.8x Wide Angle Optical Image Stabilized Zoom and 3.0-Inch LCD | khac | khong_co | NULL | FALSE | FALSE | NULL | NULL | NULL | NULL | Electronics > Camera & Photo > Digital Cameras > Point & Shoot Digital Cameras | FALSE | 0 |
| 13212 | B00V8VMLA2 | Nikon AF-S DX NIKKOR 35mm f/1.8G Lens with Auto Focus for Nikon DSLR Cameras, 2183, Black | ong | nikon_f | apsc | FALSE | FALSE | 35.0 | 35.0 | 1.8 | 1.8 | Electronics > Camera & Photo > Lenses > Camera Lenses > SLR Camera Lenses | TRUE | 0 |
| 13442 | B00WUI7VC0 | Canon Deluxe Backpack 200EG-water resistant back pack made-holds 1-2 Canon digital SLR cameras with 3-4 lenses, flash and accessories | phu_kien | khong_co | NULL | FALSE | FALSE | NULL | NULL | NULL | NULL | Electronics > Camera & Photo > Bags & Cases > Camera Cases | FALSE | 0 |
| 15485 | B01DZP4UAM | Nikon 55-200mm f/4-5.6G ED IF AF-S DX VR [Vibration Reduction] Nikkor Zoom Lens Bulk packaging (White box, New) | ong | nikon_f | apsc | FALSE | FALSE | 55.0 | 200.0 | 4.0 | 5.6 | Electronics > Camera & Photo > Lenses > Camera Lenses > SLR Camera Lenses | TRUE | 0 |

**tblPhuHopMucDich: mục đích chụp của các ống kính được gợi ý**

| id | idOngKinh | ma | ten |
|---|---|---|---|
| 646 | 15485 | the_thao_chim | thể thao / chim |

## Kịch bản và kết quả

| Bước | Thao tác | Kết quả mong đợi | Kết quả thực tế | Đạt |
|---|---|---|---|---|
| 1 | Mở ứng dụng | Màn hình: “Trang chủ”; Các nút: “Tìm kiếm sản phẩm”, “Kiểm tra ống kính lắp được”, “Đăng nhập”; Thanh trên ghi: không có | Màn hình: “Trang chủ”; Các nút: “Tìm kiếm sản phẩm”, “Kiểm tra ống kính lắp được”, “Đăng nhập”; Thanh trên ghi: không có | Đạt |
| 2 | Bấm nút Đăng nhập | Màn hình: “Đăng nhập”; Các ô nhập: “Tên đăng nhập”, “Mật khẩu”; Các nút: “← Quay lại”, “Đăng nhập” | Màn hình: “Đăng nhập”; Các ô nhập: “Tên đăng nhập”, “Mật khẩu”; Các nút: “← Quay lại”, “Đăng nhập” | Đạt |
| 3 | Nhập tên đăng nhập = tv409, mật khẩu = camera2026 và bấm nút Đăng nhập | Màn hình: “Trang chính thành viên”; Lời chào ghi tên: “tv409”; Thanh trên ghi: “Thành viên: tv409”; Các nút: “Xem sản phẩm được tư vấn”, “Xem lịch sử đánh giá”, “Tìm kiếm sản phẩm”, “Kiểm tra ống kính lắp được”, “Đăng xuất” | Màn hình: “Trang chính thành viên”; Lời chào ghi tên: “tv409”; Thanh trên ghi: “Thành viên: tv409”; Các nút: “Xem sản phẩm được tư vấn”, “Xem lịch sử đánh giá”, “Tìm kiếm sản phẩm”, “Kiểm tra ống kính lắp được”, “Đăng xuất” | Đạt |
| 4 | Bấm nút Xem sản phẩm được tư vấn | Màn hình: “Sản phẩm được tư vấn”; Thân máy: 1 mục; Dòng số ống kính bị ẩn: “Đã ẩn 814 ống kính không lắp được trên máy của bạn.”; Danh sách gợi ý: 10 mục | Màn hình: “Sản phẩm được tư vấn”; Thân máy: 1 mục; Dòng số ống kính bị ẩn: “Đã ẩn 814 ống kính không lắp được trên máy của bạn.”; Danh sách gợi ý: 10 mục | Đạt |
| 5 | Bấm nút Xem chi tiết ở sản phẩm hạng 2 (sản phẩm đầu tiên có câu giải thích) | Màn hình: “Chi tiết sản phẩm”; Tên sản phẩm: “Nikon AF-S DX NIKKOR 35mm f/1.8G Lens with Auto Focus for Nikon DSLR Cameras, 2183, Black”; Bảng thông tin: 8 dòng; Câu giải thích: “Gợi ý Nikon AF-S DX NIKKOR 35mm f/1.8G Lens with Auto Focus for Nikon DSLR… vì ống này lắp trực tiếp được trên Nikon D3100 DSLR Camera with 18-55mm f/3.5-5.6 Auto Focus-S Nikkor Zo… bạn đã đánh giá (ngàm nikon_f).” | Màn hình: “Chi tiết sản phẩm”; Tên sản phẩm: “Nikon AF-S DX NIKKOR 35mm f/1.8G Lens with Auto Focus for Nikon DSLR Cameras, 2183, Black”; Bảng thông tin: 8 dòng; Câu giải thích: “Gợi ý Nikon AF-S DX NIKKOR 35mm f/1.8G Lens with Auto Focus for Nikon DSLR… vì ống này lắp trực tiếp được trên Nikon D3100 DSLR Camera with 18-55mm f/3.5-5.6 Auto Focus-S Nikkor Zo… bạn đã đánh giá (ngàm nikon_f).” | Đạt |
| 6 | Bấm nút Quay lại | Màn hình: “Sản phẩm được tư vấn”; Danh sách gợi ý: 10 mục | Màn hình: “Sản phẩm được tư vấn”; Danh sách gợi ý: 10 mục | Đạt |

### So từng mục

**Bước 4, thân máy** (không xét thứ tự)

| TT | Mong đợi | Thực tế | Khớp |
|---|---|---|---|
| 1 | ten: Nikon D3100 DSLR Camera with 18-55mm f/3.5-5.6 Auto Focus-S Nikkor Zoom Lens (Discontinued by Manufacturer); thong_so: ngàm Nikon F, APS-C | ten: Nikon D3100 DSLR Camera with 18-55mm f/3.5-5.6 Auto Focus-S Nikkor Zoom Lens (Discontinued by Manufacturer); thong_so: ngàm Nikon F, APS-C | có |

**Bước 4, danh sách gợi ý**

| TT | Mong đợi | Thực tế | Khớp |
|---|---|---|---|
| 1 | hang: 1; nhan: phụ kiện; ten: Canon PSC-55 Deluxe Leather Compact Case for SD430, SD500, SD550, SD600, SD630, SD700IS, SD800IS, SD850 IS, SD900,SD950IS & SD870IS 300 HS , 100 HS Canon Digital Cameras models | hang: 1; nhan: phụ kiện; ten: Canon PSC-55 Deluxe Leather Compact Case for SD430, SD500, SD550, SD600, SD630, SD700IS, SD800IS, SD850 IS, SD900,SD950IS & SD870IS 300 HS , 100 HS Canon Digital Cameras models | có |
| 2 | hang: 2; nhan: ống kính; ten: Nikon AF-S DX NIKKOR 35mm f/1.8G Lens with Auto Focus for Nikon DSLR Cameras, 2183, Black; giai_thich: Gợi ý Nikon AF-S DX NIKKOR 35mm f/1.8G Lens with Auto Focus for Nikon DSLR… vì ống này lắp trực tiếp được trên Nikon D3100 DSLR Camera with 18-55mm f/3.5-5.6 Auto Focus-S Nikkor Zo… bạn đã đánh giá (ngàm nikon_f). | hang: 2; nhan: ống kính; ten: Nikon AF-S DX NIKKOR 35mm f/1.8G Lens with Auto Focus for Nikon DSLR Cameras, 2183, Black; giai_thich: Gợi ý Nikon AF-S DX NIKKOR 35mm f/1.8G Lens with Auto Focus for Nikon DSLR… vì ống này lắp trực tiếp được trên Nikon D3100 DSLR Camera with 18-55mm f/3.5-5.6 Auto Focus-S Nikkor Zo… bạn đã đánh giá (ngàm nikon_f). | có |
| 3 | hang: 3; nhan: ống kính; ten: Nikon 55-200mm f/4-5.6G ED IF AF-S DX VR [Vibration Reduction] Nikkor Zoom Lens Bulk packaging (White box, New); giai_thich: Gợi ý Nikon 55-200mm f/4-5.6G ED IF AF-S DX VR [Vibration Reduction] Nikkor… vì ống này lắp trực tiếp được trên Nikon D3100 DSLR Camera with 18-55mm f/3.5-5.6 Auto Focus-S Nikkor Zo… bạn đã đánh giá (ngàm nikon_f), và phù hợp chụp thể thao / chim (tiêu cự 55-200 mm, khẩu độ tối đa f/4-5.6). | hang: 3; nhan: ống kính; ten: Nikon 55-200mm f/4-5.6G ED IF AF-S DX VR [Vibration Reduction] Nikkor Zoom Lens Bulk packaging (White box, New); giai_thich: Gợi ý Nikon 55-200mm f/4-5.6G ED IF AF-S DX VR [Vibration Reduction] Nikkor… vì ống này lắp trực tiếp được trên Nikon D3100 DSLR Camera with 18-55mm f/3.5-5.6 Auto Focus-S Nikkor Zo… bạn đã đánh giá (ngàm nikon_f), và phù hợp chụp thể thao / chim (tiêu cự 55-200 mm, khẩu độ tối đa f/4-5.6). | có |
| 4 | hang: 4; nhan: khác; ten: Canon PowerShot SD800 IS 7.1MP Digital Elph Camera with 3.8x Wide Angle Image-Stabilized Optical Zoom (OLD MODEL) | hang: 4; nhan: khác; ten: Canon PowerShot SD800 IS 7.1MP Digital Elph Camera with 3.8x Wide Angle Image-Stabilized Optical Zoom (OLD MODEL) | có |
| 5 | hang: 5; nhan: thân máy; ten: Canon Rebel XTi DSLR Camera with EF-S 18-55mm f/3.5-5.6 Lens (OLD MODEL) | hang: 5; nhan: thân máy; ten: Canon Rebel XTi DSLR Camera with EF-S 18-55mm f/3.5-5.6 Lens (OLD MODEL) | có |
| 6 | hang: 6; nhan: thân máy; ten: Canon Digital Rebel XSI 12MP Digital SLR Camera (Silver Body Only) | hang: 6; nhan: thân máy; ten: Canon Digital Rebel XSI 12MP Digital SLR Camera (Silver Body Only) | có |
| 7 | hang: 7; nhan: khác; ten: Canon PowerShot SD1100IS 8MP Digital Camera with 3x Optical Image Stabilized Zoom (Blue) (OLD MODEL) | hang: 7; nhan: khác; ten: Canon PowerShot SD1100IS 8MP Digital Camera with 3x Optical Image Stabilized Zoom (Blue) (OLD MODEL) | có |
| 8 | hang: 8; nhan: thân máy; ten: Canon EOS 40D 10.1MP Digital SLR Camera with EF 28-135mm f/3.5-5.6 IS USM Standard Zoom Lens | hang: 8; nhan: thân máy; ten: Canon EOS 40D 10.1MP Digital SLR Camera with EF 28-135mm f/3.5-5.6 IS USM Standard Zoom Lens | có |
| 9 | hang: 9; nhan: phụ kiện; ten: Canon Deluxe Backpack 200EG-water resistant back pack made-holds 1-2 Canon digital SLR cameras with 3-4 lenses, flash and accessories | hang: 9; nhan: phụ kiện; ten: Canon Deluxe Backpack 200EG-water resistant back pack made-holds 1-2 Canon digital SLR cameras with 3-4 lenses, flash and accessories | có |
| 10 | hang: 10; nhan: khác; ten: Canon PowerShot S95 10 MP Digital Camera with 3.8x Wide Angle Optical Image Stabilized Zoom and 3.0-Inch LCD | hang: 10; nhan: khác; ten: Canon PowerShot S95 10 MP Digital Camera with 3.8x Wide Angle Optical Image Stabilized Zoom and 3.0-Inch LCD | có |

**Bước 5, bảng thông tin**

| TT | Mong đợi | Thực tế | Khớp |
|---|---|---|---|
| Loại | ống kính | ống kính | có |
| Mã ASIN | B00V8VMLA2 | B00V8VMLA2 | có |
| Ngàm | Nikon F | Nikon F | có |
| Khổ cảm biến | APS-C | APS-C | có |
| Tiêu cự | 35 mm | 35 mm | có |
| Khẩu độ lớn nhất | f/1.8 | f/1.8 | có |
| Trong bảng tương thích | có | có | có |
| Danh mục | Electronics > Camera & Photo > Lenses > Camera Lenses > SLR Camera Lenses | Electronics > Camera & Photo > Lenses > Camera Lenses > SLR Camera Lenses | có |

**Bước 6, danh sách gợi ý**

| TT | Mong đợi | Thực tế | Khớp |
|---|---|---|---|
| 1 | hang: 1; nhan: phụ kiện; ten: Canon PSC-55 Deluxe Leather Compact Case for SD430, SD500, SD550, SD600, SD630, SD700IS, SD800IS, SD850 IS, SD900,SD950IS & SD870IS 300 HS , 100 HS Canon Digital Cameras models | hang: 1; nhan: phụ kiện; ten: Canon PSC-55 Deluxe Leather Compact Case for SD430, SD500, SD550, SD600, SD630, SD700IS, SD800IS, SD850 IS, SD900,SD950IS & SD870IS 300 HS , 100 HS Canon Digital Cameras models | có |
| 2 | hang: 2; nhan: ống kính; ten: Nikon AF-S DX NIKKOR 35mm f/1.8G Lens with Auto Focus for Nikon DSLR Cameras, 2183, Black; giai_thich: Gợi ý Nikon AF-S DX NIKKOR 35mm f/1.8G Lens with Auto Focus for Nikon DSLR… vì ống này lắp trực tiếp được trên Nikon D3100 DSLR Camera with 18-55mm f/3.5-5.6 Auto Focus-S Nikkor Zo… bạn đã đánh giá (ngàm nikon_f). | hang: 2; nhan: ống kính; ten: Nikon AF-S DX NIKKOR 35mm f/1.8G Lens with Auto Focus for Nikon DSLR Cameras, 2183, Black; giai_thich: Gợi ý Nikon AF-S DX NIKKOR 35mm f/1.8G Lens with Auto Focus for Nikon DSLR… vì ống này lắp trực tiếp được trên Nikon D3100 DSLR Camera with 18-55mm f/3.5-5.6 Auto Focus-S Nikkor Zo… bạn đã đánh giá (ngàm nikon_f). | có |
| 3 | hang: 3; nhan: ống kính; ten: Nikon 55-200mm f/4-5.6G ED IF AF-S DX VR [Vibration Reduction] Nikkor Zoom Lens Bulk packaging (White box, New); giai_thich: Gợi ý Nikon 55-200mm f/4-5.6G ED IF AF-S DX VR [Vibration Reduction] Nikkor… vì ống này lắp trực tiếp được trên Nikon D3100 DSLR Camera with 18-55mm f/3.5-5.6 Auto Focus-S Nikkor Zo… bạn đã đánh giá (ngàm nikon_f), và phù hợp chụp thể thao / chim (tiêu cự 55-200 mm, khẩu độ tối đa f/4-5.6). | hang: 3; nhan: ống kính; ten: Nikon 55-200mm f/4-5.6G ED IF AF-S DX VR [Vibration Reduction] Nikkor Zoom Lens Bulk packaging (White box, New); giai_thich: Gợi ý Nikon 55-200mm f/4-5.6G ED IF AF-S DX VR [Vibration Reduction] Nikkor… vì ống này lắp trực tiếp được trên Nikon D3100 DSLR Camera with 18-55mm f/3.5-5.6 Auto Focus-S Nikkor Zo… bạn đã đánh giá (ngàm nikon_f), và phù hợp chụp thể thao / chim (tiêu cự 55-200 mm, khẩu độ tối đa f/4-5.6). | có |
| 4 | hang: 4; nhan: khác; ten: Canon PowerShot SD800 IS 7.1MP Digital Elph Camera with 3.8x Wide Angle Image-Stabilized Optical Zoom (OLD MODEL) | hang: 4; nhan: khác; ten: Canon PowerShot SD800 IS 7.1MP Digital Elph Camera with 3.8x Wide Angle Image-Stabilized Optical Zoom (OLD MODEL) | có |
| 5 | hang: 5; nhan: thân máy; ten: Canon Rebel XTi DSLR Camera with EF-S 18-55mm f/3.5-5.6 Lens (OLD MODEL) | hang: 5; nhan: thân máy; ten: Canon Rebel XTi DSLR Camera with EF-S 18-55mm f/3.5-5.6 Lens (OLD MODEL) | có |
| 6 | hang: 6; nhan: thân máy; ten: Canon Digital Rebel XSI 12MP Digital SLR Camera (Silver Body Only) | hang: 6; nhan: thân máy; ten: Canon Digital Rebel XSI 12MP Digital SLR Camera (Silver Body Only) | có |
| 7 | hang: 7; nhan: khác; ten: Canon PowerShot SD1100IS 8MP Digital Camera with 3x Optical Image Stabilized Zoom (Blue) (OLD MODEL) | hang: 7; nhan: khác; ten: Canon PowerShot SD1100IS 8MP Digital Camera with 3x Optical Image Stabilized Zoom (Blue) (OLD MODEL) | có |
| 8 | hang: 8; nhan: thân máy; ten: Canon EOS 40D 10.1MP Digital SLR Camera with EF 28-135mm f/3.5-5.6 IS USM Standard Zoom Lens | hang: 8; nhan: thân máy; ten: Canon EOS 40D 10.1MP Digital SLR Camera with EF 28-135mm f/3.5-5.6 IS USM Standard Zoom Lens | có |
| 9 | hang: 9; nhan: phụ kiện; ten: Canon Deluxe Backpack 200EG-water resistant back pack made-holds 1-2 Canon digital SLR cameras with 3-4 lenses, flash and accessories | hang: 9; nhan: phụ kiện; ten: Canon Deluxe Backpack 200EG-water resistant back pack made-holds 1-2 Canon digital SLR cameras with 3-4 lenses, flash and accessories | có |
| 10 | hang: 10; nhan: khác; ten: Canon PowerShot S95 10 MP Digital Camera with 3.8x Wide Angle Optical Image Stabilized Zoom and 3.0-Inch LCD | hang: 10; nhan: khác; ten: Canon PowerShot S95 10 MP Digital Camera with 3.8x Wide Angle Optical Image Stabilized Zoom and 3.0-Inch LCD | có |


Yêu cầu trình duyệt gửi tới Spring Boot: POST /api/login → 200, GET /api/recommend?user_id=409&k=10 → 200, GET /api/recommend?user_id=409&k=10 → 200, GET /api/items/13212 → 200, GET /api/items/13212 → 200.
Lỗi JavaScript trên trang: không có. Thông báo lỗi console (trình duyệt tự ghi khi máy chủ trả mã lỗi HTTP): 1.

## Ảnh màn hình

Bước 1: Mở ứng dụng

![Bước 1](anh/HD1_01.png)

Bước 2: Bấm nút Đăng nhập

![Bước 2](anh/HD1_02.png)

Bước 3: Nhập tên đăng nhập = tv409, mật khẩu = camera2026 và bấm nút Đăng nhập

![Bước 3](anh/HD1_03.png)

Bước 4: Bấm nút Xem sản phẩm được tư vấn

![Bước 4](anh/HD1_04.png)

Bước 5: Bấm nút Xem chi tiết ở sản phẩm hạng 2 (sản phẩm đầu tiên có câu giải thích)

![Bước 5](anh/HD1_05.png)

Bước 6: Bấm nút Quay lại

![Bước 6](anh/HD1_06.png)

## Dữ liệu sau khi kiểm thử

Không bảng nào thay đổi: script in lại các bảng ở mục dữ liệu trước ngay sau khi chạy và so từng dòng, giống hệt (mọi chức năng trong ca chỉ đọc dữ liệu).

## Kết luận: Đạt
