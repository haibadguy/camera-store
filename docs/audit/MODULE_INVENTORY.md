# Kiểm kê module tại `v1.0.0-legacy`

| Module | Đường dẫn và hành vi tại baseline | Bằng chứng, phụ thuộc | Quyết định | Khối lượng, rủi ro | Mục tiêu |
| --- | --- | --- | --- | --- | --- |
| Offline/research | `ai/pipeline/`, `ai/config/`, dữ liệu và artifacts | FastAPI nạp seed 1; checksum chuẩn trong `run_demo.ps1` | KEEP | Thấp, tránh trộn phiên bản | G4, G6 |
| Client mô hình | `backend/.../modules/advisor/`, HTTP passthrough với timeout và kiểu DTO | 37 test Spring, API thật, hợp đồng 1.3 | KEEP transport, REFACTOR tích hợp nghiệp vụ | Vừa, cần giữ ngữ nghĩa QĐ 4-9 và thứ hạng | UC07–10, G4 |
| Catalog | `modules/catalog/`, `SeedData.java`, `V1`, danh mục đơn giản | PostgreSQL 17, ID nội bộ và giá cũ | REFACTOR | Vừa, SKU cụ thể và giá VND, migration tiến tới | UC04–06, UC14 |
| Tư vấn cũ của catalog | `modules/recommendations/`, lọc giá và nhóm sản phẩm | Phụ thuộc kho cũ, khác chức năng LightGCN | REMOVE sau khi xác minh phụ thuộc và có đường thay thế | Thấp, kiểm tra mọi client | G5 |
| UI storefront | `frontend/src/App.tsx`, mảng sản phẩm tĩnh và wizard | Build đạt, nguồn dữ liệu mẫu | REWRITE cho runtime v2 | Cao, 14 màn hình và nghiệm thu | G3 |
| UI tư vấn | `RecommendationDemo.tsx`, `services/recommendationService.ts` | Edge E2E, dữ liệu mẫu và live có chọn chế độ | REFACTOR, giữ logic hiển thị/đọc hợp đồng đã kiểm | Vừa, lỗi trạng thái và phân biệt nghiên cứu/bán hàng | UC07–10 |
| Account, RBAC, admin | Không có module tương ứng tại baseline | Spring MVC và DB là các điểm mở rộng | IMPLEMENT | Cao, xác thực và sở hữu tài nguyên | UC01–03, UC13–16 |
| Giỏ và đặt hàng | UI chỉ có bộ đếm giỏ | Prototype Chương 3 có V2/V3 và E2E thật | PORT sau khi siết quy tắc sở hữu | Vừa, khóa kho và gửi lại | UC11–13 |
| Script demo và test | `run_demo.ps1`, `tools/demo_e2e`, `ai/service/check_*` | Checksum và launcher, test Edge | KEEP và mở rộng | Vừa, dữ liệu chuẩn và setup sạch | G2, G5, G6 |
