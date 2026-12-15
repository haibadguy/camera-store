# Phản hồi thật của Recommendation Service (Gói mô hình v3 seed 1) dùng để đối chiếu

Trước 15/12/2026 thư mục này là `frontend/src/mock/`, dữ liệu của chế độ "dữ liệu mẫu" trên giao diện. Giao diện mới
(`frontend/src/view`) chỉ lấy dữ liệu thật qua Spring Boot nên bỏ chế độ đó; các file được giữ lại ở đây vì
`ai/service/check_backend.py` (bước 2) vẫn so phản hồi qua Spring với chúng.

- `recommend_409.json`, `recommend_47.json`: `/recommend?user_id=<u>&k=10` (exclude mặc định `all_history`).
- `users_409_bodies.json`, `users_47_bodies.json`: `/users/<u>/bodies`.
- `items/<id>.json`: `/items/<id>` của các sản phẩm xuất hiện trong hai danh sách trên.

Sinh bởi `ai/service/export_mock.py` (commit `1ff0967`). Script đó vẫn ghi vào `frontend/src/mock/`; nếu chạy lại
thì chép kết quả sang đây.
