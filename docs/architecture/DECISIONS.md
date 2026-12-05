# Quyết định thiết kế Chương 3 v2

## 01. Ranh giới hệ thống

React phục vụ trải nghiệm cửa hàng. Spring Boot là modular monolith, dùng PostgreSQL 17 và sở hữu tài khoản, danh mục, tồn kho, đơn hàng, ánh xạ và hành vi. FastAPI là ranh giới HTTP riêng cho suy luận. `ai/pipeline` có thể nằm chung repo để truy vết, nhưng Spring và React dùng hợp đồng HTTP và không import pipeline. Baseline ở `v1.0.0-legacy`; prototype đang làm được kiểm lại trước khi tái sử dụng.

## 02. Định danh và tương thích

Tài khoản cửa hàng và hồ sơ nghiên cứu là hai định danh. Chỉ hồ sơ được gán rõ theo phiên bản mới có gợi ý cá nhân hóa. API 1.3 xếp hạng theo `user_id`, trả `item_id` và ASIN. Spring ghép ASIN chính xác với SKU khả dụng trong một truy vấn batch. Hồ sơ mới có trạng thái riêng. Mặt nạ QĐ 4-9 và chế độ tương thích nghiêm ngặt là hai luồng. Chế độ nghiêm ngặt chỉ nhận cặp có M = 1, cho phép kết quả rỗng khi dịch vụ hoặc dữ liệu thiếu. Thông tin giải thích của API cần `verified=true`, có giá trị làm bằng chứng tương thích kỹ thuật và mô tả đường liên hệ.

## 03. Tài khoản và đặt hàng

Phiên phía Spring dùng cookie HTTP-only và CSRF cho thao tác ghi. Account, order và admin được kiểm quyền phía máy chủ. Email chuẩn hóa, mật khẩu lưu dạng hash. Đặt COD giữ giá chốt từ DB trong chi tiết đơn và khóa tồn theo thứ tự SKU nội bộ; mã yêu cầu và chủ đơn cùng tham gia xác nhận gửi lại. Migration tiến tới bảo toàn đơn demo trước khi có chủ sở hữu.

## 04. Thiết kế trải nghiệm

Ưu tiên luồng tư vấn ngay từ trang chủ, quyền theo vai trò và hành trình catalog → gợi ý → giỏ → đơn. Tên màn hình và trạng thái tham chiếu từ Master Plan V2. Giao diện đang phát triển bám theo đặc tả chữ. Đánh giá hiển thị thực tế và đối chiếu mockup là hai kết quả được ghi riêng.
