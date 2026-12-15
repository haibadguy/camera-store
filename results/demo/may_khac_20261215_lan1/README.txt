Lần thử như máy mới, 15/12/2026: bản clone MỚI TINH nhánh nam/csdl-1512 (commit 4f03788, cây sạch) từ repo cục bộ
(nhánh chưa push) ở E:\DATN\thử máy khác 3\ĐATN\camera-store (dấu tiếng Việt, dấu cách, chữ Đ), chưa có venv, jar,
node_modules, tệp H2.
- cai_dat_20261215.log: clone; py -3.12 -m venv; pip install -r ai/requirements-lock.txt (mạng ngắt 10 lần, pip tự thử
  lại được; mã thoát 0).
- chuan_bi_20261215.log: sha256 của E:\DATN\demo_data_v3.zip trùng demo_data_v3_sha256.txt; pip check không lỗi; CHỈ
  giải nén demo_data_v3.zip vào thư mục clone (12 file, đều là file bị .gitignore, cộng sha256.txt ở gốc); npm ci trong
  tools/demo_e2e (playwright-core, chỉ cho công cụ kiểm, demo không cần).
- check_run_demo.py --label mayclone3_20261215_lan1 (check_run_demo_console.txt, thư mục
  check_run_demo_mayclone3_20261215_lan1/): 8/8 ĐẠT. run_demo.ps1 tự npm ci (3 s) + mvn -DskipTests package (7 s); FastAPI
  sẵn sàng 12,7 s; Spring 34,4 s, gồm dựng CSDL H2 từ 6 CSV lần đầu với heap tối đa 512 MB (Flyway V1 + V2 17,856 s,
  spring.log dòng 38); Vite 0,5 s; báo sẵn sàng sau 61,6 s kể từ lúc gõ lệnh. Qua Spring: /api/health, /api/recommend 409
  (10 mục, 814 ống bị chặn), /api/users/409/bodies, POST /api/login tv409, /api/compatibility 9022-13212
  (compatible_with) đều 200. Edge: đăng nhập tv409, danh sách gợi ý hiện; 0 phản hồi HTTP >= 400 của trang và API; một lỗi
  console 404 là http://127.0.0.1:5173/favicon.ico (trang không có favicon). Nhấn Enter: tắt sạch, 3 cổng trống.
- Chữ tiếng Việt trong run_demo_stdout / check_run_demo_console bị vỡ (PowerShell in ra bảng mã của console); log riêng
  của từng dịch vụ trong run_demo_logs/ không bị.
- Tệp H2 sau lần dựng đầu: results/csdl/du_lieu_csdl_v1/h2/camera_store.mv.db 1.433.047.040 byte (máy nhóm, cùng lúc:
  169.598.976 byte). Chưa kiểm vì sao khác.
Bản clone thử còn để nguyên ở E:\DATN\thử máy khác 3 (chưa xóa).
