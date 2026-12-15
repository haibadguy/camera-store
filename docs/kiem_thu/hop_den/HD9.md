# HD9. Thành viên tv47 (hai thân máy) xem lịch sử đánh giá

- Module: MD3. Use case: UC1 Đăng nhập, UC3 Xem lịch sử đánh giá, UC6 Xem chi tiết sản phẩm.
- Lần chạy: `results/kiem_thu/hop_den_20261215_lan2` (commit `69907c2`, msedge 159.0.4402.55). Kết quả mong đợi định trước lúc 2026-12-15 22:58:39 (`mong_doi.json`), trình duyệt chạy lúc 2026-12-15 22:58:40.
- Mục đích: như HD8 với người có hai thân máy.

## Dữ liệu trước khi kiểm thử

In từ CSDL H2 bằng `tools/kiem_thu/InDuLieuCsdl.java` ngay trước khi chạy.

**tblThanhVien**

| id | tenDangNhap | matKhau (20 ký tự đầu) |
|---|---|---|
| 47 | tv47 | $2a$10$Rl.Hi6U4jhZmf… |

**tblDanhGia (kèm tên, loại, ngàm của sản phẩm)**

| id | idThanhVien | idSanPham | ten | loai | ngam | soSao | thoiDiem |
|---|---|---|---|---|---|---|---|
| 425 | 47 | 13215 | Nikon 70-200mm f/2.8G ED VR II AF-S Nikkor Zoom Lens For Nikon Digital SLR Cameras (New, White box) | ong | nikon_f | 5 | 2016-01-28T00:57Z |
| 426 | 47 | 3680 | Nikon AF-S FX NIKKOR 200-400mm f/4G ED Vibration Reduction II Zoom Lens with Auto Focus for Nikon DSLR Cameras | ong | nikon_f | 5 | 2016-01-28T01:03:49Z |
| 427 | 47 | 12369 | Nikon D4S 16.2 MP CMOS FX Digital SLR with Full 1080p HD Video (Body Only) | than | nikon_f | 5 | 2016-01-28T01:05:42Z |
| 428 | 47 | 4922 | SIRUI P-326 6 Section Carbon Fiber Monopod | phu_kien | khong_co | 5 | 2016-01-28T01:07:17Z |
| 429 | 47 | 6296 | Tiffen 52UVP 52mm UV Protection Filter,black | phu_kien | khong_co | 5 | 2016-01-28T01:11:32Z |
| 430 | 47 | 1348 | Manfrotto 234RC Monopod Head Quick Release - Replaces 3229 | phu_kien | khong_co | 5 | 2016-01-28T01:14:40Z |
| 431 | 47 | 7952 | Wasabi Power Battery for Nikon EN-EL18, EN-EL18a, EN-EL18b, EN-EL18c and Nikon D4, D4S, D5, D6, D850 (with adapters/Grips) | phu_kien | khong_co | 5 | 2016-01-28T01:16:30Z |
| 432 | 47 | 22840 | B + W 43mm UV Protection Filter (010) for Camera Lens – Standard Mount (F-PRO), E Coating, 2 Layers Resistant Coating, Photography Filter, 43 mm, Clear Protector | phu_kien | khong_co | 5 | 2016-01-28T01:21:19Z |
| 433 | 47 | 14934 | Nikon D500 DX-Format Digital SLR (Body Only), Base | than | nikon_f | 5 | 2017-03-09T01:02:05Z |
| 434 | 47 | 13465 | Nikon EN-EL15 Rechargeable Li-Ion Battery for Select DSLR Cameras (Retail Packaging) | phu_kien | khong_co | 1 | 2017-05-14T14:22:52Z |

**tblSanPham: thân máy trong lịch sử**

| id | asin | ten | loai | ngam | khoCamBien | laMayPhim | ngamKhongChac | tieuCuNhoNhat | tieuCuLonNhat | khauDoTaiTieuCuNhoNhat | khauDoTaiTieuCuLonNhat | danhMuc | trongMaTran | soOngM1 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 12369 | B00PHRVRXU | Nikon D4S 16.2 MP CMOS FX Digital SLR with Full 1080p HD Video (Body Only) | than | nikon_f | ff | FALSE | FALSE | NULL | NULL | NULL | NULL | Electronics > Camera & Photo > Digital Cameras > DSLR Cameras | TRUE | 219 |
| 14934 | B01A7Q0J3Y | Nikon D500 DX-Format Digital SLR (Body Only), Base | than | nikon_f | apsc | FALSE | FALSE | NULL | NULL | NULL | NULL | Electronics > Camera & Photo > Digital Cameras > DSLR Cameras | TRUE | 219 |

**tblTuongThich: số ô theo mức của mỗi thân**

| idThanMay | muc | soO |
|---|---|---|
| 12369 | compatible_with | 153 |
| 12369 | crops_sensor | 66 |
| 12369 | incompatible | 814 |
| 14934 | compatible_with | 219 |
| 14934 | incompatible | 814 |

## Kịch bản và kết quả

| Bước | Thao tác | Kết quả mong đợi | Kết quả thực tế | Đạt |
|---|---|---|---|---|
| 1 | Mở ứng dụng | Màn hình: “Trang chủ”; Các nút: “Tìm kiếm sản phẩm”, “Kiểm tra ống kính lắp được”, “Đăng nhập”; Thanh trên ghi: không có | Màn hình: “Trang chủ”; Các nút: “Tìm kiếm sản phẩm”, “Kiểm tra ống kính lắp được”, “Đăng nhập”; Thanh trên ghi: không có | Đạt |
| 2 | Bấm nút Đăng nhập | Màn hình: “Đăng nhập”; Các ô nhập: “Tên đăng nhập”, “Mật khẩu”; Các nút: “← Quay lại”, “Đăng nhập” | Màn hình: “Đăng nhập”; Các ô nhập: “Tên đăng nhập”, “Mật khẩu”; Các nút: “← Quay lại”, “Đăng nhập” | Đạt |
| 3 | Nhập tên đăng nhập = tv47, mật khẩu = camera2026 và bấm nút Đăng nhập | Màn hình: “Trang chính thành viên”; Lời chào ghi tên: “tv47”; Thanh trên ghi: “Thành viên: tv47”; Các nút: “Xem sản phẩm được tư vấn”, “Xem lịch sử đánh giá”, “Tìm kiếm sản phẩm”, “Kiểm tra ống kính lắp được”, “Đăng xuất” | Màn hình: “Trang chính thành viên”; Lời chào ghi tên: “tv47”; Thanh trên ghi: “Thành viên: tv47”; Các nút: “Xem sản phẩm được tư vấn”, “Xem lịch sử đánh giá”, “Tìm kiếm sản phẩm”, “Kiểm tra ống kính lắp được”, “Đăng xuất” | Đạt |
| 4 | Bấm nút Xem lịch sử đánh giá | Màn hình: “Lịch sử đánh giá”; Thân máy: 2 mục; Dòng số sản phẩm đã đánh giá: “10 sản phẩm đã đánh giá”; Bảng đánh giá: 10 mục | Màn hình: “Lịch sử đánh giá”; Thân máy: 2 mục; Dòng số sản phẩm đã đánh giá: “10 sản phẩm đã đánh giá”; Bảng đánh giá: 10 mục | Đạt |
| 5 | Bấm tên sản phẩm Nikon D4S 16.2 MP CMOS FX Digital SLR with Full 1080p HD Video (Body Only) | Màn hình: “Chi tiết sản phẩm”; Tên sản phẩm: “Nikon D4S 16.2 MP CMOS FX Digital SLR with Full 1080p HD Video (Body Only)”; Bảng thông tin: 7 dòng; Câu giải thích: không có | Màn hình: “Chi tiết sản phẩm”; Tên sản phẩm: “Nikon D4S 16.2 MP CMOS FX Digital SLR with Full 1080p HD Video (Body Only)”; Bảng thông tin: 7 dòng; Câu giải thích: không có | Đạt |
| 6 | Bấm nút Quay lại | Màn hình: “Lịch sử đánh giá”; Thân máy: 2 mục; Dòng số sản phẩm đã đánh giá: “10 sản phẩm đã đánh giá”; Bảng đánh giá: 10 mục | Màn hình: “Lịch sử đánh giá”; Thân máy: 2 mục; Dòng số sản phẩm đã đánh giá: “10 sản phẩm đã đánh giá”; Bảng đánh giá: 10 mục | Đạt |

### So từng mục

**Bước 4, thân máy**

| TT | Mong đợi | Thực tế | Khớp |
|---|---|---|---|
| 1 | ten: Nikon D4S 16.2 MP CMOS FX Digital SLR with Full 1080p HD Video (Body Only); thong_so: ngàm Nikon F | ten: Nikon D4S 16.2 MP CMOS FX Digital SLR with Full 1080p HD Video (Body Only); thong_so: ngàm Nikon F | có |
| 2 | ten: Nikon D500 DX-Format Digital SLR (Body Only), Base; thong_so: ngàm Nikon F | ten: Nikon D500 DX-Format Digital SLR (Body Only), Base; thong_so: ngàm Nikon F | có |

**Bước 4, bảng đánh giá**

| TT | Mong đợi | Thực tế | Khớp |
|---|---|---|---|
| 1 | 1 · Nikon 70-200mm f/2.8G ED VR II AF-S Nikkor Zoom Lens For Nikon Digital SLR Cameras (New, White box) · ống kính · ★★★★★ · 28/01/2016 | 1 · Nikon 70-200mm f/2.8G ED VR II AF-S Nikkor Zoom Lens For Nikon Digital SLR Cameras (New, White box) · ống kính · ★★★★★ · 28/01/2016 | có |
| 2 | 2 · Nikon AF-S FX NIKKOR 200-400mm f/4G ED Vibration Reduction II Zoom Lens with Auto Focus for Nikon DSLR Cameras · ống kính · ★★★★★ · 28/01/2016 | 2 · Nikon AF-S FX NIKKOR 200-400mm f/4G ED Vibration Reduction II Zoom Lens with Auto Focus for Nikon DSLR Cameras · ống kính · ★★★★★ · 28/01/2016 | có |
| 3 | 3 · Nikon D4S 16.2 MP CMOS FX Digital SLR with Full 1080p HD Video (Body Only) · thân máy · ★★★★★ · 28/01/2016 | 3 · Nikon D4S 16.2 MP CMOS FX Digital SLR with Full 1080p HD Video (Body Only) · thân máy · ★★★★★ · 28/01/2016 | có |
| 4 | 4 · SIRUI P-326 6 Section Carbon Fiber Monopod · phụ kiện · ★★★★★ · 28/01/2016 | 4 · SIRUI P-326 6 Section Carbon Fiber Monopod · phụ kiện · ★★★★★ · 28/01/2016 | có |
| 5 | 5 · Tiffen 52UVP 52mm UV Protection Filter,black · phụ kiện · ★★★★★ · 28/01/2016 | 5 · Tiffen 52UVP 52mm UV Protection Filter,black · phụ kiện · ★★★★★ · 28/01/2016 | có |
| 6 | 6 · Manfrotto 234RC Monopod Head Quick Release - Replaces 3229 · phụ kiện · ★★★★★ · 28/01/2016 | 6 · Manfrotto 234RC Monopod Head Quick Release - Replaces 3229 · phụ kiện · ★★★★★ · 28/01/2016 | có |
| 7 | 7 · Wasabi Power Battery for Nikon EN-EL18, EN-EL18a, EN-EL18b, EN-EL18c and Nikon D4, D4S, D5, D6, D850 (with adapters/Grips) · phụ kiện · ★★★★★ · 28/01/2016 | 7 · Wasabi Power Battery for Nikon EN-EL18, EN-EL18a, EN-EL18b, EN-EL18c and Nikon D4, D4S, D5, D6, D850 (with adapters/Grips) · phụ kiện · ★★★★★ · 28/01/2016 | có |
| 8 | 8 · B + W 43mm UV Protection Filter (010) for Camera Lens – Standard Mount (F-PRO), E Coating, 2 Layers Resistant Coating, Photography Filter, 43 mm, Clear Protector · phụ kiện · ★★★★★ · 28/01/2016 | 8 · B + W 43mm UV Protection Filter (010) for Camera Lens – Standard Mount (F-PRO), E Coating, 2 Layers Resistant Coating, Photography Filter, 43 mm, Clear Protector · phụ kiện · ★★★★★ · 28/01/2016 | có |
| 9 | 9 · Nikon D500 DX-Format Digital SLR (Body Only), Base · thân máy · ★★★★★ · 09/03/2017 | 9 · Nikon D500 DX-Format Digital SLR (Body Only), Base · thân máy · ★★★★★ · 09/03/2017 | có |
| 10 | 10 · Nikon EN-EL15 Rechargeable Li-Ion Battery for Select DSLR Cameras (Retail Packaging) · phụ kiện · ★☆☆☆☆ · 14/05/2017 | 10 · Nikon EN-EL15 Rechargeable Li-Ion Battery for Select DSLR Cameras (Retail Packaging) · phụ kiện · ★☆☆☆☆ · 14/05/2017 | có |

**Bước 5, bảng thông tin**

| TT | Mong đợi | Thực tế | Khớp |
|---|---|---|---|
| Loại | thân máy | thân máy | có |
| Mã ASIN | B00PHRVRXU | B00PHRVRXU | có |
| Ngàm | Nikon F | Nikon F | có |
| Khổ cảm biến | Full-frame | Full-frame | có |
| Trong bảng tương thích | có | có | có |
| Số ống kính lắp trực tiếp được | 219 | 219 | có |
| Danh mục | Electronics > Camera & Photo > Digital Cameras > DSLR Cameras | Electronics > Camera & Photo > Digital Cameras > DSLR Cameras | có |

**Bước 6, thân máy**

| TT | Mong đợi | Thực tế | Khớp |
|---|---|---|---|
| 1 | ten: Nikon D4S 16.2 MP CMOS FX Digital SLR with Full 1080p HD Video (Body Only); thong_so: ngàm Nikon F | ten: Nikon D4S 16.2 MP CMOS FX Digital SLR with Full 1080p HD Video (Body Only); thong_so: ngàm Nikon F | có |
| 2 | ten: Nikon D500 DX-Format Digital SLR (Body Only), Base; thong_so: ngàm Nikon F | ten: Nikon D500 DX-Format Digital SLR (Body Only), Base; thong_so: ngàm Nikon F | có |

**Bước 6, bảng đánh giá**

| TT | Mong đợi | Thực tế | Khớp |
|---|---|---|---|
| 1 | 1 · Nikon 70-200mm f/2.8G ED VR II AF-S Nikkor Zoom Lens For Nikon Digital SLR Cameras (New, White box) · ống kính · ★★★★★ · 28/01/2016 | 1 · Nikon 70-200mm f/2.8G ED VR II AF-S Nikkor Zoom Lens For Nikon Digital SLR Cameras (New, White box) · ống kính · ★★★★★ · 28/01/2016 | có |
| 2 | 2 · Nikon AF-S FX NIKKOR 200-400mm f/4G ED Vibration Reduction II Zoom Lens with Auto Focus for Nikon DSLR Cameras · ống kính · ★★★★★ · 28/01/2016 | 2 · Nikon AF-S FX NIKKOR 200-400mm f/4G ED Vibration Reduction II Zoom Lens with Auto Focus for Nikon DSLR Cameras · ống kính · ★★★★★ · 28/01/2016 | có |
| 3 | 3 · Nikon D4S 16.2 MP CMOS FX Digital SLR with Full 1080p HD Video (Body Only) · thân máy · ★★★★★ · 28/01/2016 | 3 · Nikon D4S 16.2 MP CMOS FX Digital SLR with Full 1080p HD Video (Body Only) · thân máy · ★★★★★ · 28/01/2016 | có |
| 4 | 4 · SIRUI P-326 6 Section Carbon Fiber Monopod · phụ kiện · ★★★★★ · 28/01/2016 | 4 · SIRUI P-326 6 Section Carbon Fiber Monopod · phụ kiện · ★★★★★ · 28/01/2016 | có |
| 5 | 5 · Tiffen 52UVP 52mm UV Protection Filter,black · phụ kiện · ★★★★★ · 28/01/2016 | 5 · Tiffen 52UVP 52mm UV Protection Filter,black · phụ kiện · ★★★★★ · 28/01/2016 | có |
| 6 | 6 · Manfrotto 234RC Monopod Head Quick Release - Replaces 3229 · phụ kiện · ★★★★★ · 28/01/2016 | 6 · Manfrotto 234RC Monopod Head Quick Release - Replaces 3229 · phụ kiện · ★★★★★ · 28/01/2016 | có |
| 7 | 7 · Wasabi Power Battery for Nikon EN-EL18, EN-EL18a, EN-EL18b, EN-EL18c and Nikon D4, D4S, D5, D6, D850 (with adapters/Grips) · phụ kiện · ★★★★★ · 28/01/2016 | 7 · Wasabi Power Battery for Nikon EN-EL18, EN-EL18a, EN-EL18b, EN-EL18c and Nikon D4, D4S, D5, D6, D850 (with adapters/Grips) · phụ kiện · ★★★★★ · 28/01/2016 | có |
| 8 | 8 · B + W 43mm UV Protection Filter (010) for Camera Lens – Standard Mount (F-PRO), E Coating, 2 Layers Resistant Coating, Photography Filter, 43 mm, Clear Protector · phụ kiện · ★★★★★ · 28/01/2016 | 8 · B + W 43mm UV Protection Filter (010) for Camera Lens – Standard Mount (F-PRO), E Coating, 2 Layers Resistant Coating, Photography Filter, 43 mm, Clear Protector · phụ kiện · ★★★★★ · 28/01/2016 | có |
| 9 | 9 · Nikon D500 DX-Format Digital SLR (Body Only), Base · thân máy · ★★★★★ · 09/03/2017 | 9 · Nikon D500 DX-Format Digital SLR (Body Only), Base · thân máy · ★★★★★ · 09/03/2017 | có |
| 10 | 10 · Nikon EN-EL15 Rechargeable Li-Ion Battery for Select DSLR Cameras (Retail Packaging) · phụ kiện · ★☆☆☆☆ · 14/05/2017 | 10 · Nikon EN-EL15 Rechargeable Li-Ion Battery for Select DSLR Cameras (Retail Packaging) · phụ kiện · ★☆☆☆☆ · 14/05/2017 | có |


Yêu cầu trình duyệt gửi tới Spring Boot: POST /api/login → 200, GET /api/users/47/reviews → 200, GET /api/users/47/reviews → 200, GET /api/items/12369 → 200, GET /api/items/12369 → 200.
Lỗi JavaScript trên trang: không có.

## Ảnh màn hình

Bước 1: Mở ứng dụng

![Bước 1](anh/HD9_01.png)

Bước 2: Bấm nút Đăng nhập

![Bước 2](anh/HD9_02.png)

Bước 3: Nhập tên đăng nhập = tv47, mật khẩu = camera2026 và bấm nút Đăng nhập

![Bước 3](anh/HD9_03.png)

Bước 4: Bấm nút Xem lịch sử đánh giá

![Bước 4](anh/HD9_04.png)

Bước 5: Bấm tên sản phẩm Nikon D4S 16.2 MP CMOS FX Digital SLR with Full 1080p HD Video (Body Only)

![Bước 5](anh/HD9_05.png)

Bước 6: Bấm nút Quay lại

![Bước 6](anh/HD9_06.png)

## Dữ liệu sau khi kiểm thử

Không bảng nào thay đổi: script in lại các bảng ở mục dữ liệu trước ngay sau khi chạy và so từng dòng, giống hệt (mọi chức năng trong ca chỉ đọc dữ liệu).

## Kết luận: Đạt
