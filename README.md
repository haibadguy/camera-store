# Camera Store — đồ án tốt nghiệp

**Đề tài:** Hệ thống tư vấn cá nhân hóa lựa chọn thiết bị nhiếp ảnh trong thương mại điện tử bằng mô hình gợi ý lai có ràng buộc và giải thích được. GVHD: TS. Đỗ Thị Liên. Nhóm: Nam, Hải, Quyền.

Dữ liệu: Amazon Reviews 2023, nhóm Electronics. Trạng thái dự án, quyết định và hạn chế: **`docs/STATUS.md`** (nguồn sự thật). Lịch sử sửa so với bản của Hải: `docs/CHANGELOG.md`.

## Kiến trúc demo

React (`frontend/`, 10 lớp giao diện `GD…`) → Spring Boot (`backend/`: controller, dao, model; CSDL H2 nhúng 6 bảng) → Recommendation Service FastAPI (`ai/service/`, nội dung 10). Quyết định giữ Spring Boot: `docs/STATUS.md`, nhật ký 09/10/2026. Từ 15/12/2026 Spring đọc CSDL cho đăng nhập, tìm kiếm sản phẩm, lịch sử đánh giá, kiểm tra ống kính lắp được, và gọi Recommendation Service theo `docs/api_contract.md` 1.4 cho danh sách gợi ý (cách chạy và các lớp: `backend/README.md`). Giao diện luôn gọi Spring, không còn chế độ dữ liệu mẫu. Chạy cả ba bằng một lệnh: mục "Chạy demo trên máy khác".

## Thư mục chính

| Thư mục | Nội dung |
|---|---|
| `backend/` | Spring Boot: `controller/`, `dao/`, `model/`; Flyway tạo và nạp CSDL H2 (`src/main/resources/db/migration/`) |
| `frontend/` | React 19 + Vite 6 (TypeScript): `src/view/` 10 lớp giao diện `GD…`, `src/services/` gọi API của Spring |
| `ai/pipeline/` | Code nội dung 1–5 (script `01`…`05`, `common_05.py`, `eval_05.py`, ...) |
| `ai/config/` | Luật và cấu hình: `mount_rules.toml`, `usecase_rules.toml`, `n5_final.toml` |
| `ai/data/raw/` | Dữ liệu gốc (không sửa, không lên git) |
| `ai/data/processed/` | Đầu ra script 01–02 (k-core, train/val/test) |
| `ai/data/kg/` | Đầu ra script 03–04 (ma trận tương thích M, đồ thị tri thức `kg_hetero.pt`) |
| `ai/survey/` | Script khảo sát, kiểm chứng, đo cho báo cáo; log ở `ai/data/survey/` |
| `results/n5/` | Kết quả nội dung 5 (val, test cuối) |
| `results/csdl/` | 6 file CSV của CSDL (`ai/service/tao_du_lieu_csdl.py` tạo, không lên git), `csdl_manifest.json`, log dựng CSDL và `mvn test` |
| `tools/` | Kiểm thử hộp đen (`kiem_thu/`), đối chiếu CSDL với dịch vụ (`doi_chieu/`), trình duyệt tự động (`demo_e2e/`), đóng gói dữ liệu demo (`dong_goi/`) |
| `docs/` | `STATUS.md`, `CHANGELOG.md`, thiết kế, kế hoạch đánh giá `docs/reviews/` |

## Môi trường

Windows 11, Python 3.12, GPU CUDA 12.6. Luôn dùng venv `ai/.venv`; môi trường chuẩn để tái lập kết quả là `ai/requirements-lock.txt` (`ai/requirements.txt` chỉ ghi phiên bản tối thiểu).

```powershell
py -3.12 -m venv ai\.venv
ai\.venv\Scripts\python.exe -m pip install -r ai/requirements-lock.txt
```

## Thứ tự chạy (từ thư mục gốc repo)

Đặt `Electronics.jsonl.gz` và `meta_Electronics.jsonl.gz` vào `ai/data/raw/`.

```powershell
# 1. Lọc nhóm camera, gộp tương tác lặp, k-core (k = 5)  -> ai/data/processed/
ai\.venv\Scripts\python.exe ai/pipeline/01_filter_camera_domain.py
# 2. Chia train/val/test theo thời gian                   -> ai/data/processed/
ai\.venv\Scripts\python.exe ai/pipeline/02_split_time_aware.py
# 3. Ngàm, khung, ma trận tương thích M (thêm --overwrite nếu ai/data/kg đã có file)  -> ai/data/kg/
ai\.venv\Scripts\python.exe ai/pipeline/03_mount_compat.py --out-dir ai/data/kg
# 4. Đồ thị tri thức + 8 kiểm tra (--run-label đặt tên log, không ghi đè log cũ)       -> ai/data/kg/
ai\.venv\Scripts\python.exe ai/pipeline/04_build_knowledge_graph.py --run-label <nhãn>
# 5a. Dò siêu tham số trên val (LightGCN, R-GCN; chạy tiếp được nếu bị ngắt)           -> results/n5/val_sweep_<nhãn>/
ai\.venv\Scripts\python.exe ai/pipeline/05_val_sweep.py --label <nhãn>
# 5b. Cấu hình chốt: ai/config/n5_final.toml (đã chốt 09/10/2026, không sửa sau khi chấm test)
# 5c. Chấm test đúng một lần, Popularity, MountAware, LightGCN, R-GCN (3 seed cho hai mô hình huấn luyện) (thử --split val trước; --out phải là thư mục mới)
ai\.venv\Scripts\python.exe ai/pipeline/05_test_final.py --split val  --out results/n5/<nhãn mới>
ai\.venv\Scripts\python.exe ai/pipeline/05_test_final.py --split test --out results/n5/<nhãn mới>
```

Huấn luyện từng mô hình riêng: `05b_lightgcn_train.py --l2 <λ> --seed <s> --run-dir <thư mục>`, `05c_rgcn_train.py --lr <lr> --seed <s> --run-dir <thư mục>`, `05a_popularity.py --split val --out <thư mục>`.

## Kết quả nằm ở đâu

- Số test cuối nội dung 5: `results/n5/test_final_20261009/summary_test_20261009_125536.{json,md}`; bảng đọc nhanh ở `docs/STATUS.md` mục 3.
- Đồ thị và ma trận M: `ai/data/kg/` (`kg_stats.json`, `mount_compat_stats.json`, log kiểm tra `kg_validation_log_*.txt`).
- Dữ liệu sau lọc: `ai/data/processed/` (`filtering_stats.json`, `train.txt`, `val.txt`, `test.txt`).
- Log mỗi lần chạy ghi ra file tên mới kèm ngày/nhãn, không ghi đè.
- Script lấy số cho chương 2, chương 3 và Phụ lục A của quyển, kèm log: `ai/survey/bao_cao_1512/` (README trong thư mục).

## Notebook và dữ liệu huấn luyện

- Notebook chạy lại toàn bộ pipeline, từ dữ liệu thô Amazon Reviews 2023 tới Gói mô hình (quyển dẫn **phiên bản 12**,
  mục 2.6.5): https://www.kaggle.com/code/namtran143/camera-store-pipeline. Mã của notebook trong repo:
  `kaggle/pipeline_v4/camera_store_pipeline_v11.py` (phiên bản 12 trên Kaggle chạy đúng mã này); tệp `.ipynb` không
  đưa vào git, sinh lại bằng `kaggle/pipeline_v4/py_sang_ipynb.py`.
- Dataset đầu vào của notebook (git bundle của mã nguồn, checkpoint seed 1, bảng kết quả 5 seed, tệp tham chiếu để kiểm
  M1–M4; đóng gói bằng `kaggle/pipeline_v4/dong_goi_dataset.py`):
  https://www.kaggle.com/datasets/namtran143/camera-store-pipeline-data. Dữ liệu thô notebook tự tải từ trang của
  McAuley Lab, không nằm trong dataset.

## Chạy backend và frontend (khung demo)

Cần: Git, Node.js (LTS), JDK 21 trở lên, Maven (hoặc tích hợp trong IDE); không cần Docker. Cần 12 file dữ liệu ngoài git (6 file của dịch vụ mô hình, 6 file CSV của CSDL): giải nén `demo_data_v3.zip`, xem mục "Chạy demo trên máy khác" bước 2. Chỉ làm bước 1–2 một lần đầu.

1. Clone: `git clone https://github.com/haibadguy/camera-store.git`, rồi `cd camera-store`.
2. Cài thư viện frontend:
   ```powershell
   cd frontend
   npm install
   cd ..
   ```
3. Terminal 0, dịch vụ mô hình FastAPI seed 1 (`http://127.0.0.1:8001`, cần `ai/.venv`, xem `ai/README.md`):
   ```powershell
   ai\.venv\Scripts\python.exe ai/service/run_service.py --emb-dir results/service/emb_v3_s1_goi --port 8001
   ```
4. Terminal 1, backend Spring Boot (`http://localhost:8080`, chi tiết `backend/README.md`). Lần đầu Spring dựng tệp
   CSDL H2 `results/csdl/du_lieu_csdl_v1/h2/camera_store.mv.db` từ 6 file CSV (máy nhóm: 30,8 s, log
   `results/csdl/spring_dung_csdl_20261215_lan2.log`), các lần sau dùng lại tệp đó:
   ```powershell
   cd backend
   mvn spring-boot:run
   ```
5. Terminal 2, frontend React + Vite (`http://localhost:5173`), rồi bấm "Đăng nhập", nhập `tv409`, mật khẩu `camera2026`:
   ```powershell
   cd frontend
   npm run dev
   ```

Cơ sở dữ liệu của demo: H2 2.3 nhúng trong Spring (tệp trên đĩa), không cần máy chủ CSDL. `docker-compose.yml` còn khai PostgreSQL, Redis của bản cũ; demo không dùng. Tài liệu cũ về kiến trúc, kế hoạch, setup: `docs/setup.md`, `docs/plan.md`, `docs/architecture.md` (một phần đã lỗi thời, xem `docs/STATUS.md`).

## Chạy demo trên máy khác

Demo = FastAPI (Recommendation Service, seed 1) → Spring Boot (CSDL H2) → React (Vite), bật cả ba bằng `run_demo.ps1`
(Windows, PowerShell). Lần thử như máy mới gần nhất: 15/12/2026, clone mới tinh nhánh `nam/csdl-1512` (commit `4f03788`) ở
`E:\DATN\thử máy khác 3\ĐATN\camera-store`, venv tạo từ file lock, chỉ giải nén `demo_data_v3.zip`: `check_run_demo`
8/8 đạt, sẵn sàng sau 61,6 s kể từ lúc gõ lệnh (gồm `npm ci`, `mvn package`, Spring dựng CSDL H2 lần đầu 34,4 s với heap
512 MB); log `results/demo/may_khac_20261215_lan1/`. Lần trước, 05/11/2026 (bản chưa có CSDL):
clone mới tinh ở `E:\DATN\thử máy khác 2\ĐATN\camera-store`, chỉ giải nén `demo_data_v2.zip`, `check_run_demo` 7/7
(`results/demo/may_khac_20261105_lan2/`); bản trước đó hỏng trên máy Quyền vì zip thiếu `user_map.json` và vì `java.exe`
không mở được jar khi đường dẫn có chữ như `Đ`, `ử` (đã sửa: truyền jar tương đối). Lần đầu cần mạng (pip, `npm ci`,
Maven); sau khi đã có `backend/target/*.jar` thì chạy demo không cần mạng.

**1. Cài phần mềm**

| Cần | Phiên bản | Ghi chú |
|---|---|---|
| Python | **3.12** (đúng 3.12; `run_demo.ps1` dừng nếu venv khác 3.12) | tải ở python.org, có kèm `py` |
| JDK | 21 trở lên (máy Nam: 24) | `java -version` |
| Maven | 3.9 | `mvn -v` |
| Node.js | LTS (máy Nam: 24.11) | `node --version` |

Tạo venv từ file lock (lần đầu; torch bản CUDA 12.6 khá nặng, vẫn chạy được trên máy không có GPU vì dịch vụ chạy CPU):

```powershell
py -3.12 -m venv ai\.venv
ai\.venv\Scripts\python.exe -m pip install -r ai/requirements-lock.txt
```

**2. Lấy 12 file dữ liệu không có trong git**: `demo_data_v3.zip` (38,8 MiB; 101,6 MiB khi giải
nén; sha256 của zip `c0c3724421c62b08fc498a469e30bbcf96a39dff6d825094b8a8d50126f5245e`; trong zip có `sha256.txt`). Giải nén **vào thư mục `camera-store`** (trong zip
đã có đường dẫn `ai/...`, `results/...`). Gói tạo bằng `tools/dong_goi/tao_demo_data_v3.py` (lần `20261215_lan1`, log và
`manifest.json` ở `results/demo/demo_data_v3_20261215_lan1/`): script so sha256 từng file với `csdl_manifest.json` và
`meta.json` trước khi nén, nén xong đọc lại so lần nữa. `demo_data_v2.zip` cũ thiếu 6 file CSV của CSDL nên Spring không
chạy được với nó.

- 6 file đầu: dữ liệu Recommendation Service đọc khi chạy (đo bằng `ai/service/list_runtime_files.py` lần `20261105_lan1`);
- 6 file CSV: dữ liệu của 6 bảng CSDL, do `ai/service/tao_du_lieu_csdl.py` xuất từ đúng dữ liệu dịch vụ đọc (số dòng và
  sha256 ghi trong `results/csdl/du_lieu_csdl_v1/csdl_manifest.json`, có trong git). Lần chạy đầu, Spring nạp CSV vào tệp
  H2 `results/csdl/du_lieu_csdl_v1/h2/` (Flyway V2 kiểm sha256 và số dòng từng file, sai thì dừng).

React không cần file dữ liệu nào ngoài git (`backend/target/*.jar`, `frontend/node_modules/` do `run_demo.ps1` tự dựng).

| File | Kích thước (byte) | sha256 |
|---|---:|---|
| `ai/data/processed/item_map.json` | 659.453 | `c7ccd84b3fbcc5cf7cab85171fdf187dea8deccf3d36aaceb4877f06cfdaa63c` |
| `ai/data/processed/user_map.json` | 2.830.719 | `c5525a90c775572aa9837a1a3c9c3aba896f7d63de5f2fc6da1ea4ec596e61e4` |
| `ai/data/processed/train.txt` | 3.015.661 | `ebd29b03a4866cfca243edc1ee31539f16be19b756bfbd4c388e3f20ca06a5c5` |
| `ai/data/processed/val.txt` | 846.700 | `e8a47d06bd6e6977fe7eebc485cbf07eb75e7e9bdb651da955e8fd7f85a3a900` |
| `ai/data/processed/test.txt` | 850.792 | `410fc46cea72cdc5115a3e0413036456d1d1d59b8bcb7c63da6edd026e4da8ea` |
| `results/service/emb_v3_s1_goi/embeddings.npz` | 24.474.350 | `cbee286d28505f5117503cbbb28be2c767c36f3cc7f38ff3986f85ee13686c4b` |
| `results/csdl/du_lieu_csdl_v1/tblThanhVien.csv` | 5.458.350 | `dbdcf87cbdd9465e9c4ccd663de665e912b7d2fd931040b67ed98baba18a3827` |
| `results/csdl/du_lieu_csdl_v1/tblSanPham.csv` | 7.429.893 | `4f986a76af140d6d9086e6a9b8a65dd6398b3f9f7c3ed9d559109d69b8c00548` |
| `results/csdl/du_lieu_csdl_v1/tblMucDichChup.csv` | 137 | `1113f0f26b16067d17234a0271e68846c1eccb568fbbe5b446dedb103b338a61` |
| `results/csdl/du_lieu_csdl_v1/tblPhuHopMucDich.csv` | 18.894 | `f1278630423f9f5080413b06b58dce4626de4d7d89f5e0f9ad49481c69061894` |
| `results/csdl/du_lieu_csdl_v1/tblDanhGia.csv` | 35.870.129 | `5db84e1926afd8304e66962edf634fbbdd13ef551630ce3db2a3b0bd62aa4857` |
| `results/csdl/du_lieu_csdl_v1/tblTuongThich.csv` | 25.033.310 | `b78c88d925967fd0ae24093b716e7fbdadfa784cb55b51f91e2c0f909e82ea4a` |

`embeddings.npz` là vector LightGCN seed 1 lấy từ Gói mô hình (E8) của notebook tổng: checkpoint đợt chính v3
(`results/v3/s1_20261106/lightgcn_l2-1e-03_s1`, best.pt `6b76b795…`). Từ 11/12/2026 thay vector n5 (`emb_s1_20261021`,
`fbda48a1…`), nên `demo_data_v2.zip` cũ thiếu file này. `meta.json`, `manifest.json` (của gói) và `goi_noi_dung.json`
cùng thư mục có trong git; lúc khởi động dịch vụ kiểm 20 file dữ liệu khác nó đọc trùng nội dung bản trong gói
(`ai/service/kiem_goi.py`). Kiểm sau khi chép: `Get-FileHash <file> -Algorithm SHA256`; `run_demo.ps1` tự kiểm cả 12 file, liệt kê
**mọi** file thiếu / sai sha256 rồi dừng. Nếu không có gói zip: chạy lại bước 1–4 của "Thứ tự chạy" (cần dữ liệu gốc
Amazon) để có `ai/data/processed/`, `ai/data/kg/`; vector lấy từ Gói mô hình của notebook tổng (xem `ai/README.md`); CSV
của CSDL tạo bằng `ai/service/tao_du_lieu_csdl.py` (lệnh trong chú thích đầu file).

**3. Chạy**

```powershell
powershell -ExecutionPolicy Bypass -File .\run_demo.ps1
```

Script kiểm máy (Python 3.12, JDK ≥ 21, sha256 của 12 file, cổng đang bị chiếm hoặc nằm trong khoảng Windows giữ riêng),
`npm ci` nếu chưa có `frontend/node_modules`, đóng gói Spring **chỉ khi chưa có jar** (hoặc khi thêm `-Build`, cần sau
khi đổi code backend), rồi bật FastAPI (cổng 8001, ~15–20 s), Spring (8080, heap tối đa 512 MB, chỉ nghe 127.0.0.1; lần
đầu dựng CSDL H2 từ CSV, script chờ tối đa 300 s; tệp H2 vừa dựng trên bản clone thử nặng 1,43 GB, nên chừa ít nhất
2 GB trống), Vite (5173). Mở `http://127.0.0.1:5173`:
- Thành viên: bấm **"Đăng nhập"**, nhập `tv409`, mật khẩu `camera2026` (mọi thành viên `tv0` … `tv67660` dùng chung mật
  khẩu demo này), rồi **"Xem sản phẩm được tư vấn"**. Người thử thêm: `tv47`, `tv178` (nhiều hệ máy, có ống bị ẩn nằm
  trong 10 gợi ý đầu), `tv1476` (có thân ngoài bảng tương thích), `tv0` (chưa có thân máy).
- Khách (không đăng nhập): **"Tìm kiếm sản phẩm"**, **"Kiểm tra ống kính lắp được"** (vd thân `d3100`, ống
  `nikon 35mm 1.8g`).

Bấm thử một lượt trước khi trình bày. Nhấn Enter trong cửa sổ PowerShell để tắt cả ba. Log mỗi lần chạy:
`results/demo/run_demo_logs/<ngày_giờ>/`. Nếu một dịch vụ thoát lúc bật, script in mã thoát và 15 dòng cuối log lỗi của dịch vụ đó.
Tùy chọn: `-Build`, `-SpringHeap 768m`, `-FastApiPort` / `-SpringPort` / `-VitePort`.

Kiểm tự động (trình duyệt Edge có sẵn của Windows, Playwright; lần đầu `npm install` trong `tools/demo_e2e/`):
- cả chuỗi qua giao diện: `ai\.venv\Scripts\python.exe ai/service/check_demo.py --label <nhãn>` →
  `results/demo/check_demo_<nhãn>/` (ảnh màn hình, `summary.json`);
- chính `run_demo.ps1`: `ai\.venv\Scripts\python.exe ai/service/check_run_demo.py --label <nhãn>` →
  `results/demo/check_run_demo_<nhãn>/`;
- kiểm thử hộp đen và đối chiếu CSDL: `docs/kiem_thu/`, `tools/doi_chieu/`.
