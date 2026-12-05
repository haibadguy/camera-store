# Tiến độ Camera Store v2.0.0

- Ngày cập nhật 05/12/2026. Nhánh `rebuild/chapter-3`, baseline local `v1.0.0-legacy` tại `99bbe99`.
- Stack đã kiểm React 19/Vite, Java 21/Spring Boot 3.4.5, PostgreSQL 17/Flyway, FastAPI hợp đồng 1.3, LightGCN seed 1.
- Checkpoint đã chạy luồng thật qua Phase 4. Công việc còn lại gồm trang chi tiết catalog và thiết bị/sở thích của tài khoản, hoàn thiện các điều kiện giao diện, hardening và nghiệm thu. [Truy vết](requirements/TRACEABILITY.md) và [ma trận kiểm chứng](testing/TEST_MATRIX.md) chỉ rõ phần đã đạt và phần còn mở.

| Phase | Trạng thái | Minh chứng và phần tiếp theo |
| --- | --- | --- |
| 0 — Audit | PASS | [Audit](audit/REPO_AUDIT.md), [module](audit/MODULE_INVENTORY.md), [gap](audit/GAP_ANALYSIS.md). `mvn test` 37/37, `npm.cmd run build` đạt tại baseline. |
| 1 — Thiết kế | IN PROGRESS | [ADR](architecture/DECISIONS.md), [thiết kế hiện trạng](CHAPTER_3_SYSTEM_DESIGN.md), [truy vết](requirements/TRACEABILITY.md), [chỉ mục FE](design/references/README.md). Chờ chốt chi tiết màn hình và luồng thiết bị/sở thích. |
| 2 — Nền tảng | IN PROGRESS | V1–V7 chạy sạch trên PostgreSQL 17. Đã xác minh cookie/CSRF, sở hữu đơn, RBAC, quản trị SKU và đơn, rollback, gửi lại và tranh tồn. Còn quản lý thiết bị/sở thích và các phần catalog nâng cao. |
| 3 — Frontend | IN PROGRESS | Có shell, catalog, tư vấn, giỏ, COD, tài khoản, lịch sử và các trang quản trị. Edge đã kiểm luồng chính ở 1440×900 và 390×844. Visual approval BLOCKED với 0/14 ảnh được cung cấp. |
| 4 — Tích hợp | IN PROGRESS | Tài khoản demo 409 dùng API thật đã pin 1.3/seed 1, ghép ASIN ở Spring, M=1 và giải thích, trạng thái chưa có hồ sơ, hành vi và lỗi model down. Còn fixture lỗi dữ liệu dành riêng tầng v2 và mở rộng thiết bị ngoài hồ sơ mẫu. |
| 5 — Hardening | IN PROGRESS | Đã chạy setup staging với dữ liệu chuẩn, kiểm quyền và đo độ trễ cục bộ. Còn test matrix được ghi rõ, cấu hình triển khai, tài sản, và rà soát trước khi nghỉ đường legacy. |
| 6 — Báo cáo | IN PROGRESS | Có sơ đồ hiện trạng. Cần cập nhật theo code đã nghiệm thu và duyệt release. |

## Nhật ký

- 05/12 — Cập nhật theo [chat V2](https://chatgpt.com/share/6b13c0db-40f0-83ec-a412-da3a89346832). Bộ ZIP đủ sáu Markdown và CRC hợp lệ. Đưa kế hoạch, chỉ mục và hướng dẫn vào repo, hợp nhất `AGENTS.md` và ghi lại checkpoint thật ở file này.
- 05/12 — `mvn package` của prototype đạt 37 test, build frontend chế độ `api` đạt, Swagger trả `200` và có API catalog/đặt hàng. `node tools/demo_e2e/store_e2e.mjs` đạt với staging, FastAPI thật và PostgreSQL 17. File `user_map.json` trong checkout hiện tại lệch artifact chuẩn, vì vậy staging lấy đủ 6 artifacts từ `demo_data_v2.zip`.
- 05/12 — Checkpoint v2 chạy `run_demo.ps1 -Store -Build` từ staging theo baseline và bản vá hiện tại. Edge `store_e2e.mjs` đạt cho tài khoản, sửa tên, hồ sơ 409, lọc tương thích, lịch sử, hành vi, giỏ, đặt COD, RBAC, quản trị danh mục/đơn và hoàn tồn. Flyway báo V1–V7 thành công. PostgreSQL ghi 1 `ADD_TO_CART` và 1 `VIEW` từ lần kiểm trình duyệt. Kiểm riêng khi FastAPI không có phản hồi cho kết quả 503, còn catalog trả 200.
- 05/12 — Checkpoint Git kiểm lại với `mvn clean package`, 37/37 test hợp đồng, frontend build ở chế độ `api` và toàn bộ `store_e2e.mjs`. Khách mở trang nhận trạng thái phiên `null`; các thao tác đặt hàng và quản trị vẫn áp quyền. Đã xem ảnh Edge ở 1440×900 và 390×844. Bài hồi quy tư vấn legacy đạt trên năm hồ sơ, đầu vào sai và giải thích `verified=false`.

## Giới hạn kiểm chứng

Mockup chưa có làm trì hoãn so sánh thiết kế chính thức. Công việc UI dùng đặc tả chữ và ảnh chạy thật. Phần triển khai công khai và duyệt release v2.0.0 cần bằng chứng riêng.
