# Backend Spring Boot (nội dung 10)

Máy chủ nghiệp vụ của demo: **React → Spring Boot (thư mục này) → CSDL H2 nhúng và Recommendation Service (FastAPI,
`ai/service/`)**. Từ 15/12/2026 thiết kế theo chương 3 (quyết định điều phối 15/12): `model` là thực thể thuần (chỉ
thuộc tính và get / set), `dao` là lớp điều khiển (đọc CSDL hoặc gọi Recommendation Service), `controller` nhận yêu cầu
HTTP. API cho giao diện: `docs/api_contract.md` bản 1.4, mục 10. Thiết kế chi tiết (thuộc tính, phương thức, quan hệ,
luồng gọi): `docs/ban_giao_phien_A_1612.md`, sinh từ mã bằng `tools/thiet_ke/liet_ke_thiet_ke.py`.

## 1. Cách chạy

Cần: JDK 21 trở lên (máy nhóm: JDK 24), Maven 3.9; 6 file CSV của CSDL trong `results/csdl/du_lieu_csdl_v1/` (có trong
`demo_data_v3.zip`, xem `README.md` gốc); Recommendation Service cho phần gợi ý. Cách nhanh nhất: `run_demo.ps1` ở thư
mục gốc bật cả ba. Bật tay:

1. Terminal 1, Recommendation Service seed 1 (từ thư mục gốc repo, sẵn sàng sau khoảng 13 s):
   ```powershell
   ai\.venv\Scripts\python.exe ai/service/run_service.py --emb-dir results/service/emb_v3_s1_goi --port 8001
   ```
2. Terminal 2, Spring Boot (`http://localhost:8080`):
   ```powershell
   cd backend
   mvn spring-boot:run
   ```
   Lần đầu Spring dựng tệp CSDL H2 từ CSV (máy nhóm 30,8 s, log `results/csdl/spring_dung_csdl_20261215_lan2.log`;
   bản clone thử 15/12: Flyway 17,9 s, Spring sẵn sàng sau 34,4 s). Lúc khởi động Spring cũng gọi `/health` của dịch
   vụ một lần (`KiemDichVuMoHinh`); dịch vụ chưa chạy thì chỉ ghi cảnh báo, Spring vẫn chạy, `/api/recommend` trả 503 tới
   khi dịch vụ lên, các điểm cuối đọc CSDL vẫn trả 200.
3. Thử (PowerShell):
   ```powershell
   Invoke-RestMethod -Method Post -Uri http://localhost:8080/api/login -ContentType "application/json" -Body '{"ten_dang_nhap":"tv409","mat_khau":"camera2026"}'
   Invoke-RestMethod "http://localhost:8080/api/recommend?user_id=409&k=10"
   ```

Đóng gói: `mvn package` (chạy cả test) → `target/camera-store-backend-0.1.0.jar`; `run_demo.ps1` chạy
`java -Xmx512m -jar target/camera-store-backend-0.1.0.jar --server.address=127.0.0.1 --server.port=8080`. Đã đổi code
backend thì đóng gói lại (`mvn package` hoặc `run_demo.ps1 -Build`); thư mục `target/` cũ có thể còn lớp của bản trước
15/12, nên khi lạ thì `mvn clean package`.

### Cấu hình (`src/main/resources/application.yml`)

| Khóa | Mặc định | Ý nghĩa |
|---|---|---|
| `csdl.thu-muc-du-lieu` | `../results/csdl/du_lieu_csdl_v1` | 6 file CSV và `csdl_manifest.json` (tính từ thư mục `backend/`) |
| `csdl.tep-h2` | `../results/csdl/du_lieu_csdl_v1/h2/camera_store` | tệp H2 (tự dựng lần đầu, các lần sau dùng lại) |
| `model-service.base-url` | `http://127.0.0.1:8001` (biến môi trường `MODEL_SERVICE_URL`) | địa chỉ Recommendation Service |
| `model-service.connect-timeout` / `read-timeout` | `1s` / `3s` | chờ mở kết nối / chờ phản hồi |
| `cors.allowed-origins` | `http://localhost:5173,http://127.0.0.1:5173` (`CORS_ALLOWED_ORIGINS`) | trang Vite được gọi `/api/**` |
| `server.port` | `8080` (`PORT`) | cổng Spring |

Đổi khi chạy: `java -jar ... --model-service.base-url=http://127.0.0.1:8031` hoặc
`mvn spring-boot:run -Dspring-boot.run.arguments=--model-service.base-url=...`.

## 2. CSDL

H2 2.3 nhúng, dạng tệp, mở với `AUTO_SERVER=TRUE` (script in dữ liệu của kiểm thử hộp đen đọc được cùng lúc). Không
cần máy chủ CSDL; `docker-compose.yml` ở thư mục gốc còn khai PostgreSQL, Redis của bản cũ, demo không dùng.

- Thiết kế 6 bảng: `src/main/resources/db/migration/V1__tao_bang.sql` (khóa chính, khóa ngoại, ràng buộc, chỉ mục, chú
  thích từng cột). Thân máy và ống kính gộp trong `tblSanPham` (cột `loai`); `KetQuaTuVan`, `GoiY`, `CauGiaiThich` là dữ
  liệu dẫn xuất, tính lại mỗi lần gọi dịch vụ nên không có bảng.
- Dữ liệu: `V2__nap_du_lieu.sql` nạp 6 CSV bằng `CSVREAD`. CSV do `ai/service/tao_du_lieu_csdl.py` xuất từ đúng dữ liệu
  Recommendation Service đọc; số dòng và sha256 trong `results/csdl/du_lieu_csdl_v1/csdl_manifest.json`:

| Bảng | Số dòng |
|---|---:|
| `tblThanhVien` | 67.661 |
| `tblSanPham` | 27.940 |
| `tblMucDichChup` | 4 |
| `tblPhuHopMucDich` | 1.080 |
| `tblDanhGia` | 595.515 |
| `tblTuongThich` | 554.721 |

- `config/CsdlConfig`: lần đầu kiểm sha256 từng CSV trùng manifest rồi mới cho Flyway nạp; **mỗi lần khởi động** đếm số
  dòng 6 bảng và so với manifest, lệch thì dừng Spring. Muốn dựng lại (CSV đổi, tệp hỏng): tắt Spring, xóa thư mục
  `results/csdl/du_lieu_csdl_v1/h2/`, bật lại.
- Tệp H2 vừa dựng trên bản clone thử 15/12 nặng 1,43 GB (máy nhóm sau nhiều lần mở: 169,6 MB); chừa ít nhất 2 GB trống.

## 3. Điểm cuối

| Điểm cuối | Use case | Controller | Nguồn |
|---|---|---|---|
| `POST /api/login` | UC1 Đăng nhập | `ThanhVienController` | `ThanhVienDAO` → `tblThanhVien` |
| `GET /api/recommend?user_id=&k=&exclude=` | UC2 Xem sản phẩm được tư vấn | `TuVanController` | `KetQuaTuVanDAO` → dịch vụ `/recommend` + `/users/{id}/bodies` |
| `GET /api/users/{id}/reviews` | UC3 Xem lịch sử đánh giá | `DanhGiaController` | `DanhGiaDAO` → `tblDanhGia` |
| `GET /api/products?keyword=&type=` | UC4 Tìm kiếm sản phẩm | `SanPhamController` | `SanPhamDAO` → `tblSanPham` |
| `GET /api/compatibility?body_id=&lens_id=` | UC5 Kiểm tra ống kính lắp được | `TuongThichController` | `TuongThichDAO` → `tblTuongThich` |
| `GET /api/items/{id}` | UC6 Xem chi tiết sản phẩm | `SanPhamController` | `SanPhamDAO` → `tblSanPham` |
| `GET /api/users/{id}/bodies`, `/api/compat`, `/api/health` | (chuyển tiếp) | `ChuyenTiepDichVuController` | dịch vụ, nguyên JSON |

Dạng JSON, mã lỗi, ví dụ thật: `docs/api_contract.md` mục 10. Lỗi luôn dạng `{"error": {"code", "message",
"details"}}` (`common/GlobalExceptionHandler`); lỗi đọc CSDL trả 500 `DATABASE_ERROR`, không lộ câu SQL.

## 4. Cấu trúc mã

```
src/main/java/com/camerastore/
  CameraStoreApplication.java
  model/        ThanhVien, SanPham, ThanMay, OngKinh (ThanMay, OngKinh kế thừa SanPham), MucDichChup, DanhGia,
                TuongThich, KetQuaTuVan, GoiY, CauGiaiThich: thực thể thuần
  dao/          DAO (trừu tượng, giữ DataSource), ThanhVienDAO, SanPhamDAO, DanhGiaDAO, TuongThichDAO (kế thừa DAO,
                chỉ SELECT); KetQuaTuVanDAO (gọi dịch vụ qua KetNoiDichVuMoHinh, không đọc CSDL)
  controller/   ThanhVienController, TuVanController, DanhGiaController, SanPhamController, TuongThichController,
                ChuyenTiepDichVuController
  common/       ApiErrorResponse, ApiException, GlobalExceptionHandler, LoiThamSo (định dạng lỗi chung),
                KetQuaTuVanJson (ghi KetQuaTuVan ra JSON của hợp đồng), NhanHienThi (nhãn loại, mục đích)
  config/       CsdlConfig, CsdlProperties (CSDL H2, Flyway), ModelServiceProperties, KiemDichVuMoHinh (dịch vụ),
                CorsConfig
src/main/resources/
  application.yml
  db/migration/V1__tao_bang.sql, V2__nap_du_lieu.sql
```

## 5. Kiểm

- **Kiểm thử đơn vị** (`mvn test`, 83 ca, log `results/csdl/mvn_test_20261215_8abaaac_lan1.log`; kế hoạch và bảng ca:
  `docs/kiem_thu/`): test DAO chạy Spring đầy đủ trên đúng CSDL H2 của hệ thống, giá trị mong đợi đọc từ CSV nguồn và
  phản hồi thật của dịch vụ (`src/test/java/.../dao/`); test controller dùng Recommendation Service giả lập
  (`DichVuMoHinhGia`, máy chủ HTTP thật trả phản hồi đã lưu trong `src/test/resources/fastapi/`). Vài dòng
  `ERROR ... Lỗi đọc CSDL` trong log là của ca cố ý làm hỏng kết nối CSDL.
- **Kiểm với dịch vụ thật** (`ai/service/check_backend.py --label <nhãn>`, kết quả `results/backend/check_backend_<nhãn>/`):
  bật dịch vụ seed 1 và Spring (jar), gọi qua Spring, so với gọi thẳng dịch vụ và với phản hồi đã lưu
  (`docs/kiem_thu/phan_hoi_dich_vu_v3/`). Lần `csdl_20261215_lan1`: đạt.
- **Đối chiếu CSDL với dịch vụ** (`tools/doi_chieu/`): sản phẩm, cặp đánh giá, thân máy của mọi người; kết quả
  `results/doi_chieu/`.
- **Kiểm thử hộp đen** qua giao diện: `docs/kiem_thu/`, công cụ `tools/kiem_thu/`.
