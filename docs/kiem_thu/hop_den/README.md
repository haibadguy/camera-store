# Kiểm thử hộp đen

Sinh bởi `tools/kiem_thu/hop_den.py` (lần chạy `results/kiem_thu/hop_den_20261215_lan2`, commit `69907c2`, msedge 159.0.4402.55). Không sửa tay: sửa script hoặc giao diện rồi chạy lại.

Mỗi ca ghi: dữ liệu trước khi kiểm (in từ CSDL), bảng bước | kết quả mong đợi | kết quả thực tế, ảnh màn hình từng bước, dữ liệu sau khi kiểm. Kết quả mong đợi định trước từ dữ liệu (CSDL; danh sách gợi ý lấy từ phản hồi gọi thẳng Recommendation Service) và ghi ra tệp trước khi lái trình duyệt. Trình duyệt thật (Edge, Playwright) bấm và gõ như người dùng; script đọc lại chữ trên màn hình để so.

| No. | Module | Ca kiểm thử | Use case | Kết quả |
|---|---|---|---|---|
| 1 | MD1 | [HD1](HD1.md) Thành viên tv409 đăng nhập đúng, xem 10 sản phẩm được tư vấn và chi tiết một gợi ý | UC1 Đăng nhập, UC2 Xem sản phẩm được tư vấn, UC6 Xem chi tiết sản phẩm | Đạt |
| 2 | MD1 | [HD2](HD2.md) Đăng nhập sai mật khẩu | UC1 Đăng nhập | Đạt |
| 3 | MD1 | [HD3](HD3.md) Thành viên tv1476 có thân máy chưa có trong bảng tương thích | UC1 Đăng nhập, UC2 Xem sản phẩm được tư vấn | Đạt |
| 4 | MD1 | [HD4](HD4.md) Recommendation Service tắt | UC1 Đăng nhập, UC2 Xem sản phẩm được tư vấn, UC3 Xem lịch sử đánh giá | Đạt |
| 5 | MD2 | [HD5](HD5.md) Nikon D3100 với ống Nikon AF-S DX 35mm f/1.8G | UC5 Kiểm tra ống kính lắp được với thân máy (gồm Chọn thân máy, Chọn ống kính) | Đạt |
| 6 | MD2 | [HD6](HD6.md) Nikon D3100 với ống Canon EF 24-70mm f/4L | UC5 Kiểm tra ống kính lắp được với thân máy (gồm Chọn thân máy, Chọn ống kính) | Đạt |
| 7 | MD2 | [HD7](HD7.md) Nikon D3100 với ống Sigma 14mm f/2.8 có ngàm "không chắc" | UC5 Kiểm tra ống kính lắp được với thân máy (gồm Chọn thân máy, Chọn ống kính) | Đạt |
| 8 | MD3 | [HD8](HD8.md) Thành viên tv409 xem lịch sử đánh giá | UC1 Đăng nhập, UC3 Xem lịch sử đánh giá, UC6 Xem chi tiết sản phẩm | Đạt |
| 9 | MD3 | [HD9](HD9.md) Thành viên tv47 (hai thân máy) xem lịch sử đánh giá | UC1 Đăng nhập, UC3 Xem lịch sử đánh giá, UC6 Xem chi tiết sản phẩm | Đạt |

Số dòng 6 bảng trước và sau cả lần chạy: tblThanhVien 67661, tblSanPham 27940, tblMucDichChup 4, tblPhuHopMucDich 1080, tblDanhGia 595515, tblTuongThich 554721; không đổi.
