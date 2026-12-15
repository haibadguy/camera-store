# Phản hồi thật của Recommendation Service (Gói mô hình v3 seed 1) dùng để đối chiếu

Trước 15/12/2026 thư mục này là `frontend/src/mock/`, dữ liệu của chế độ "dữ liệu mẫu" trên giao diện. Giao diện mới
(`frontend/src/view`) chỉ lấy dữ liệu thật qua Spring Boot nên bỏ chế độ đó; các file được giữ lại ở đây vì
`ai/service/check_backend.py` (bước 2) vẫn so phản hồi qua Spring với chúng.

- `recommend_409.json`, `recommend_47.json`: `/recommend?user_id=<u>&k=10` (exclude mặc định `all_history`).
- `users_409_bodies.json`, `users_47_bodies.json`: `/users/<u>/bodies`.
- `items/<id>.json`: `/items/<id>` của các sản phẩm xuất hiện trong hai danh sách trên.

Sinh bởi `ai/service/export_mock.py` (commit `1ff0967`). Từ 15/12/2026 script ghi thẳng vào thư mục này; file đã có thì
so với phản hồi mới thay vì ghi đè. Lần chạy lại 15/12/2026 (commit `4a3ae47`, log
`results/service/mock_fe_v3_docs_20261215_lan1/`): 27/27 file trùng từng byte với phản hồi của dịch vụ, không có file
thừa.
