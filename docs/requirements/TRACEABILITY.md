# Yêu cầu và truy vết Camera Store v2

Tên UC theo [Master Plan V2](../CHAPTER_3_MASTER_PLAN.md). API runtime xem ở [Swagger UI](http://localhost:8080/swagger-ui.html). Các địa chỉ FE dưới đây là đường dẫn hiện có; màn hình chưa tách riêng dùng cùng trang với luồng chính.

| UC | Yêu cầu và điểm vào | Kiểm tra / khoảng cách |
| --- | --- | --- |
| UC01 | `/account`, API tài khoản và phiên | T01, T02 |
| UC02 | `/account`, `PATCH /api/store/account` theo phiên hiện tại | Sửa tên hiển thị và kiểm tra người dùng đăng nhập |
| UC03 | Thân nghiên cứu trong `/recommendations` đến từ hồ sơ đã liên kết | Còn quản lý thiết bị và sở thích do khách khai báo |
| UC04 | `/`, catalog PostgreSQL | T03, T21. Pagination chưa có |
| UC05 | `/`, lọc chuỗi và loại | Còn sắp xếp và pagination |
| UC06 | `/consultation`, chi tiết sản phẩm nghiên cứu và ASIN | Còn trang chi tiết catalog độc lập và hình đúng SKU |
| UC07 | `/recommendations`, `GET /api/store/recommendations` | T09, T10, T15, T16 |
| UC08–09 | `/recommendations`, `body_id` xác nhận M = 1 trong top 10 | T11–13. Đầu vào theo các thân trong hồ sơ nghiên cứu |
| UC10 | `/recommendations` và `/consultation`, giải thích theo đường | T14. Trình bày bằng chữ, đồ thị riêng chưa có |
| UC11–12 | `/cart`, giỏ và checkout COD. `POST /api/store/orders` | T05–08, T22, T25 |
| UC13 | `/account`, lịch sử và API chi tiết theo chủ đơn | T02, T25 |
| UC14 | `/admin/products`, tạo, sửa và ngừng bán theo SKU | T02, T04, T19. Danh mục và hãng là thuộc tính của SKU |
| UC15 | `/admin/orders`, chuyển trạng thái theo vai trò | T02, T08 |
| UC16 | `/admin/accounts`, danh sách tài khoản và vai trò | T02. Giao diện dành cho tra cứu tài khoản |
| UC17 | `/api/store/behaviors`, `VIEW` ở giải thích và `ADD_TO_CART` | T18 |
| UC18 | `/api/health`, chỉ số độ trễ thử cục bộ | T24. Dashboard tùy chọn chưa có |
