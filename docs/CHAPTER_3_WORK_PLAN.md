# Chương 3. Xây dựng hệ thống tích hợp

Ghi chú kế hoạch ban đầu trên nhánh `codex/chapter-3-system`, mốc audit `99bbe99`. Kế hoạch hiện hành nằm trong [Master Plan V2](CHAPTER_3_MASTER_PLAN.md) và [PROGRESS.md](PROGRESS.md) trên `rebuild/chapter-3`.

## Mục tiêu và thứ tự ưu tiên

1. Chứng minh pipeline xuyên suốt từ dữ liệu thô, tiền xử lý, đồ thị, thực nghiệm và artifacts Chương 2 đến FastAPI, Spring và React. Dùng hồ sơ nghiên cứu cũ, ưu tiên minh họa dữ liệu thưa bằng một hồ sơ có số tương tác được kiểm chứng. Giữ nguyên mốc đánh giá và ngữ nghĩa của mô hình đã chốt.
2. Nối kết quả tư vấn thật với danh mục, giỏ và đặt hàng cơ bản. Trên giao diện, ghi rõ nguồn hồ sơ nghiên cứu, dữ liệu bán hàng demo và giới hạn của giải thích. Dùng ASIN đối chiếu chính xác biến thể. Chỉ gọi một ống kính là lắp được khi có bằng chứng từ hợp đồng 1.3. Mặt nạ QĐ 4-9 loại các ống chắc chắn không lắp được theo tập thân máy, nên kết quả còn lại có thể gồm mục chưa biết tương thích.
3. Hoàn tất chức năng nghiệp vụ cần cho demo và hồ sơ phân tích thiết kế. Cold-start là phần mở rộng sau khi đã làm chủ luồng người dùng cũ/dữ liệu thưa. Khi chưa có phương pháp phù hợp, hiển thị rõ giới hạn và cho phép duyệt danh mục.

## Kế hoạch và tiêu chí hoàn thành

| Bước | Việc thực hiện | Bằng chứng cần có | Trạng thái |
| --- | --- | --- | --- |
| 0 | Audit API, DB, giao diện, artifacts và mốc Git. Giữ repo, tái sử dụng React, Spring Boot, PostgreSQL và FastAPI. | Kết quả build/test và một truy vấn trực tiếp qua Spring đối chiếu FastAPI. | Đạt |
| 1 | Đưa danh mục PostgreSQL lên giao diện, gắn SKU khả dụng vào gợi ý bằng ASIN. Ưu tiên luồng hồ sơ 409, giữ thứ tự và giải thích đã xác minh. | Flyway chạy trên PostgreSQL 17, FastAPI seed 1 thật, trình duyệt mở gợi ý có hàng và thêm đúng SKU vào giỏ. | Đang làm |
| 2 | Hoàn thiện giỏ, đặt hàng COD demo, tồn kho và trạng thái lỗi. Mở rộng tài khoản, quyền và quản trị ở mức cần cho demo theo code hiện có. | Mở lại giỏ, đặt đơn có giá phía máy chủ, kiểm tra gửi lại và tranh chấp tồn kho. Kiểm tra quyền khi có tài khoản và quản trị. | Đang làm |
| 3 | Hoàn thiện minh họa người dùng ít tương tác và tương thích. Xác minh hồ sơ thưa từ artifact, đối chiếu hành vi ống khác ngàm và dữ liệu chưa biết, đo lỗi và độ trễ hiện tại. | Ghi hồ sơ, đầu vào/đầu ra, phiên bản mô hình, tình huống phù hợp/không phù hợp và phép đo lặp được. | Chờ bước 1 |
| 4 | Hoàn thiện nghiệm thu và quyển báo cáo với Use Case, sơ đồ lớp, Sequence, ERD và pipeline offline/online. Chụp màn hình thật, viết kịch bản demo và đồng bộ với Chương 2. | Script hoặc lệnh chạy demo, ảnh desktop/mobile, kết quả kiểm thử và sơ đồ đối chiếu từ code. | Chờ bước 2–3 |
| 5 | Đánh giá có mở rộng cold-start hay không sau luồng lõi. | Phương pháp và nhãn nguồn riêng nếu triển khai, cùng bằng chứng đánh giá. | Sau luồng lõi |

## Mốc audit 05/12/2026

- `mvn test` đạt 37/37 với các fixture hợp đồng FastAPI. `npm.cmd run build` đạt.
- FastAPI thật báo hợp đồng 1.3, seed 1. `/recommend?user_id=409&k=10` và `/api/recommend?user_id=409&k=10` trả cùng thứ tự 10 ASIN. Gợi ý hạng 2 có giải thích đã xác minh. Hồ sơ này dùng để kiểm luồng tích hợp, chưa được xác nhận thuộc nhóm dữ liệu thưa.
- Profile `db` có bảng `products` và API danh mục cũ. Giao diện cửa hàng đang lấy danh mục từ mảng tĩnh và giỏ dùng bộ đếm. Chưa có đơn hàng, tài khoản hay quản trị ở mốc audit. API tư vấn 1.3 và chế độ trình diễn độc lập là các điểm vào cần duy trì.
- Mức giá và tồn kho từ catalog PostgreSQL sẽ là dữ liệu bán hàng demo, tách khỏi dữ liệu lịch sử nghiên cứu. Giữ định dạng cũ của API tư vấn. Endpoint nghiệp vụ mới dùng `ApiResponse<T>`.
