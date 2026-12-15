# HD2. Đăng nhập sai mật khẩu

- Module: MD1. Use case: UC1 Đăng nhập.
- Lần chạy: `results/kiem_thu/hop_den_20261215_lan2` (commit `69907c2`, msedge 159.0.4402.55). Kết quả mong đợi định trước lúc 2026-12-15 22:58:39 (`mong_doi.json`), trình duyệt chạy lúc 2026-12-15 22:58:40.
- Mục đích: đúng tên đăng nhập nhưng sai mật khẩu thì báo lỗi, không vào trang thành viên.

## Dữ liệu trước khi kiểm thử

In từ CSDL H2 bằng `tools/kiem_thu/InDuLieuCsdl.java` ngay trước khi chạy.

**tblThanhVien**

| id | tenDangNhap | matKhau (20 ký tự đầu) |
|---|---|---|
| 409 | tv409 | $2a$10$Rl.Hi6U4jhZmf… |

## Kịch bản và kết quả

| Bước | Thao tác | Kết quả mong đợi | Kết quả thực tế | Đạt |
|---|---|---|---|---|
| 1 | Mở ứng dụng | Màn hình: “Trang chủ”; Các nút: “Tìm kiếm sản phẩm”, “Kiểm tra ống kính lắp được”, “Đăng nhập”; Thanh trên ghi: không có | Màn hình: “Trang chủ”; Các nút: “Tìm kiếm sản phẩm”, “Kiểm tra ống kính lắp được”, “Đăng nhập”; Thanh trên ghi: không có | Đạt |
| 2 | Bấm nút Đăng nhập | Màn hình: “Đăng nhập”; Các ô nhập: “Tên đăng nhập”, “Mật khẩu”; Các nút: “← Quay lại”, “Đăng nhập” | Màn hình: “Đăng nhập”; Các ô nhập: “Tên đăng nhập”, “Mật khẩu”; Các nút: “← Quay lại”, “Đăng nhập” | Đạt |
| 3 | Nhập tên đăng nhập = tv409, mật khẩu = matkhausai và bấm nút Đăng nhập | Màn hình: “Đăng nhập”; Hộp báo lỗi: “Tên đăng nhập hoặc mật khẩu không đúng.”; Thanh trên ghi: không có | Màn hình: “Đăng nhập”; Hộp báo lỗi: “Tên đăng nhập hoặc mật khẩu không đúng.”; Thanh trên ghi: không có | Đạt |

Yêu cầu trình duyệt gửi tới Spring Boot: POST /api/login → 401.
Lỗi JavaScript trên trang: không có. Thông báo lỗi console (trình duyệt tự ghi khi máy chủ trả mã lỗi HTTP): 1.

## Ảnh màn hình

Bước 1: Mở ứng dụng

![Bước 1](anh/HD2_01.png)

Bước 2: Bấm nút Đăng nhập

![Bước 2](anh/HD2_02.png)

Bước 3: Nhập tên đăng nhập = tv409, mật khẩu = matkhausai và bấm nút Đăng nhập

![Bước 3](anh/HD2_03.png)

## Dữ liệu sau khi kiểm thử

Không bảng nào thay đổi: script in lại các bảng ở mục dữ liệu trước ngay sau khi chạy và so từng dòng, giống hệt (mọi chức năng trong ca chỉ đọc dữ liệu).

## Kết luận: Đạt
