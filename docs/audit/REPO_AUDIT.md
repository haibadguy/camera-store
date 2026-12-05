# Audit Camera Store v2

Ngày 05/12/2026, `rebuild/chapter-3` được tạo từ `99bbe99`, cũng là `main` và tag local `v1.0.0-legacy`. Chuyển các thay đổi đã bắt đầu cho Chương 3 cùng working tree sang nhánh mới. Những tài liệu, hình và kết quả nghiên cứu ngoài Git đã có sẵn được giữ tại chỗ.

## Kết quả gốc và kiểm tra môi trường

- Code `99bbe99` dùng React 19/Vite 6, Java 21/Spring Boot 3.4.5, JPA/Flyway/PostgreSQL và dịch vụ FastAPI ngoài tiến trình Spring. `mvn test` đạt 37/37 với fixtures hợp đồng. `npm.cmd run build` đạt. Migration gốc có `V1__create_products.sql`.
- API thật dùng hợp đồng FastAPI 1.3, LightGCN với seed 1. Truy vấn hồ sơ 409 trả cùng thứ tự 10 ASIN khi gọi trực tiếp FastAPI và khi qua Spring. Gợi ý hạng 2 có giải thích đã xác minh. Đọc [hợp đồng mô hình](../api_contract.md) để hiểu các trường và điều kiện mặt nạ.
- Profile Spring mặc định tắt DB; `db` bật danh mục. UI gốc có catalog mock, bộ đếm giỏ và luồng tư vấn riêng. Các trạng thái tài khoản, mua hàng lưu DB và quản trị chưa có trong baseline. Có script Edge Playwright dưới `tools/demo_e2e`, chưa có workflow CI thực thi trên Git ở baseline.
- Bản workspace có `user_map.json` khác nội dung so với artifact chuẩn. `run_demo.ps1` dừng ở xác minh checksum như thiết kế. Đã chạy được bản staging từ `git archive` kết hợp `demo_data_v2.zip`, đủ sáu checksum và PostgreSQL 17 cô lập. File dữ liệu hiện tại trong workspace được giữ nguyên.
- Compose chứa thông tin cấu hình phát triển mặc định. Release gate vẫn phải kiểm tra môi trường, quyền, cấu hình triển khai, giấy phép tài sản và log. Đã ghi thiếu 14 mockup trong [chỉ mục FE](../design/references/README.md). Ảnh chạy thật của prototype ở thư mục tạm là minh chứng kiểm thử giao diện.

Xem [kiểm kê module](MODULE_INVENTORY.md), [khoảng cách tới v2](GAP_ANALYSIS.md) và [quyết định kiến trúc](../architecture/DECISIONS.md).
