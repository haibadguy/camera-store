# Script lấy số cho quyển (15–16/12/2026)

Bản chép thư mục `E:\DATN\baocao\do_an\script_1512\` (b1, b2, c2, d, log) ngày 16/12/2026, giữ nguyên cấu trúc. Mọi
script **chỉ đọc**: không ghi gì vào repo ngoài log (và hai tệp Excel của c1, ảnh của c3 ở đường dẫn truyền vào).

## Đã đổi gì so với bản gốc

- Đường dẫn tới repo nộp (`E:\DATN\camera-store-nop`) đổi thành gốc repo tính từ vị trí script
  (`Path(__file__).resolve().parents[4]`). Kiểm bằng `diff`: 17 script khác bản gốc đúng ở các dòng gán đường dẫn đó.
- `c2/c1_record_d1_d2.py`: hai tệp Excel trước ghi vào thư mục quyển (`baocao\do_an\hinh\ve_tay`), nay ghi vào thư mục
  chứa log (dòng `OUT_DIR`).
- Đường dẫn đọc nằm ngoài repo giữ nguyên (chỉ đọc, có trên máy nhóm): `E:\DATN\camera-store` (dữ liệu thô, kết quả cũ),
  `E:\DATN\baocao\do_an` (chương 2, notebook tải từ Kaggle, log `script_1512\log`), `E:\DATN\kaggle_pkg` (output
  notebook bản 9, 10, 12; dataset), `E:\DATN\camera-store-kaggle`, `E:\DATN\camera-store-test`, `E:\DATN\phan_tich`.
  Vì vậy các script chạy được trên máy nhóm, không chạy được trên bản clone chỉ có repo.
- `log/d7_kiem_cong_khai_20261216_lan1.log` (dòng 167) và bản chạy lại `..._repo_lan1.log`: địa chỉ email của ba tác giả
  commit được thay bằng `<email đã che>`. Bản gốc ngoài repo giữ nguyên.

## Script, số và chương

| Script | Số dùng ở | Log dùng cho quyển |
|---|---|---|
| `b1/b1_lay_so.py` | Chương 3, mục 3.1–3.2: số sản phẩm theo loại, 67.661 thành viên, 595.515 đánh giá, tv409 (10 gợi ý, lịch sử, chi tiết 13212, D3100), mô phỏng tìm kiếm (mục [5]) | `b1_lay_so_20261216_lan3.log` (lan1, lan2 rỗng: lỗi in tiếng Việt ra console) |
| `b1/b1_tim_khong_ra.py` | 3.2.1: "d3101" → 0, "nikon 36mm" ống → 0, "d3100" mọi loại → 304, hiện 100 | `b1_tim_khong_ra_20261216_lan1.log` |
| `b2/b2_lay_so.py` | Mục 3.3–3.6: số dòng 6 bảng, Bảng 3.17, 3.19, 3.20, 3.35–3.37, 23.163 câu, 2.062 / 344 / 506 / 2.663 | `b2_lay_so_20261216_lan3.log` (lan2 hỏng ở mục 9) |
| `b2/b2_cay_thu_muc.py` | Cây thư mục ở mục 3.4 | `b2_cay_thu_muc_20261216_lan1.log` |
| `b2/b2_phu_luc_so.py` | Phụ lục A (thời gian sẵn sàng, bộ nhớ dịch vụ 1.012 MiB, gói `demo_data_v3.zip`) | `b2_phu_luc_so_20261216_lan2.log` |
| (không có script) | Chép 11 ảnh `docs/anh_quyen_1612/` sang thư mục hình của quyển, kèm sha256 | `b2_chep_anh_20261216_lan1.log` |
| `c2/c1_record_d1_d2.py` | Hình 2.1: vài dòng thật của D1, D2 (hai tệp Excel; mã người dùng Amazon đã che) | `c1_record_d1_d2_20261216_lan1.log` |
| `c2/c2_dem_do_thi.py` | Mục 2.3.3: số đỉnh, cạnh của G và H; cạnh không có trọng số | `c2_dem_do_thi_20261216_lan1.log` |
| `c2/c3_do_thi_con_409.py` | Hình 2.3: đồ thị con quanh người 409 (17 đỉnh, 20 cạnh) | `c3_do_thi_con_409_20261216_lan1.log` |
| `c2/c4_so_m6_m8_409.py` | Mục 2.4: số của người 409 ở M6, M7, M8 | `c4_so_m6_m8_409_20261216_lan4.log` |
| `c2/c9_doc_kiem_history.py` | M11 (chương 2) và mục 3.6: chế độ `all_history`, 0 lỗi sự kiện | `c9_doc_kiem_history_20261216_lan2.log` |
| `d/d1_doc_notebook.py` | Đọc notebook Kaggle bản 10, 12; stdout từng ô (cột nguồn của Bảng 2.20) | `d1_doc_notebook_20261216_lan1.log` và 5 tệp `d1_*.txt` |
| `d/d2_truy_vet_so.py` | Truy mọi số của chương 2 tới nguồn (`c2_truy_vet_so_1612.md`) | `d2_truy_vet_so_20261216_lan5.log` |
| `d/d3_goi_va_so_le.py` | Gói mô hình bản 9, 10, 11 trùng 28/29 tệp; 787/1.033; Bảng 2.5, 2.8 | `d3_goi_va_so_le_20261216_lan2.log` |
| `d/d4_so_v10_v11.py` | Số khác giữa bản 10 và 12 (2,8 × 10⁻⁷; 7,7 × 10⁻⁹; 64,8 phút) | `d4_so_v10_v11_20261216_lan1.log` |
| `d/d5_doi_chieu_chat.py` | Đối chiếu từng bảng chương 2 với đúng tệp nguồn | `d5_doi_chieu_chat_20261216_lan2.log` |
| `d/d6_kiem_le.py`, `d6b_bang_2_31.py`, `d6c_giay_epoch.py` | Số lẻ (NDCG val Kaggle, giây mỗi epoch SimGCL, KGIN); dò Bảng 2.31; giây mỗi epoch lần dò tham số | `d6_*_20261216_lan1.log` |
| `d/d7_kiem_cong_khai.py` | Kiểm notebook, output, dataset trước khi để Public | `d7_kiem_cong_khai_20261216_lan1.log` (đã che email) |
| `d/d8_giay_epoch_5seed.py` | Bảng 2.38, 2.39: giây mỗi epoch qua 5 seed | `d8_giay_epoch_5seed_20261216_lan1.log` |
| `d/d9_a3_rgat.py` | Mục 2.4.2: RGAT tự cài lệch `RGATConv` 1,907 × 10⁻⁶ (CPU) | `d9_a3_rgat_20261216_lan2.log` (lan1 vẫn chạy cuda, không dùng) |
| `d/d10_dem_phu_kien.py` | Mục 2.7.2: 77,1% = 8.027 / 10.406 | `d10_dem_phu_kien_20261216_lan1.log` |
| `d/d11_bang_2_31.py` | Bảng 2.31 (tái lập 18 số từ mảng xếp hạng đã lưu) | `d11_bang_2_31_20261216_lan1.log` |
| `d/d12_doc_lai_goc.py` | Đọc lại từ tệp gốc Bảng 2.6; 0,957 / 2,40 / 1,13; Bảng 2.35 (LightGCN); Bảng 2.32 | `d12_doc_lai_goc_20261216_lan1.log` |

Các lần chạy cũ khác (lan1, lan2 của d2, d5, c4, c9...) giữ nguyên làm vết.

## Cách chạy

Từ gốc repo, trong Git Bash hoặc cmd (dấu `>` của Windows PowerShell 5.1 ghi UTF-16), venv `ai/.venv` tạo từ
`ai/requirements-lock.txt`:

```
ai\.venv\Scripts\python.exe -I -X utf8 ai\survey\bao_cao_1512\b1\b1_lay_so.py <log mới>
ai\.venv\Scripts\python.exe -I -X utf8 ai\survey\bao_cao_1512\b2\b2_lay_so.py > <log mới>
ai\.venv\Scripts\python.exe -I -X utf8 -B ai\survey\bao_cao_1512\c2\c3_do_thi_con_409.py <log mới> <png mới>
ai\.venv\Scripts\python.exe -I -X utf8 ai\survey\bao_cao_1512\d\d8_giay_epoch_5seed.py <thư mục log> <nhãn>
ai\.venv\Scripts\python.exe -I -X utf8 ai\survey\bao_cao_1512\d\d7_kiem_cong_khai.py <thư mục log> <nhãn> <thư mục tạm>
```

- b1, c2 (c1, c2, c4, c9): một tham số là log mới; c1 từ chối chạy nếu log hoặc hai tệp Excel cạnh log đã có.
- b2: in ra stdout, chuyển hướng vào log mới.
- d: `<thư mục log> <nhãn>`, log tên `<script>_<nhãn>.log`; d7 thêm thư mục tạm để clone git bundle.
- Log của d7 có email tác giả commit: che trước khi đưa vào git.

## Chạy lại trong repo (16/12/2026, nhãn `20261216_repo_lan1`)

Chạy cả 24 script một lần ở commit `25b6caf` (trước khi thêm thư mục này), venv trùng `ai/requirements-lock.txt`;
lâu nhất c1 (140 s, đọc 22,6 GB dữ liệu thô đã giải nén), không script nào cần GPU nên không bỏ script nào. Không lệch số
nào. So với log dùng cho quyển:

| Kết quả | Script |
|---|---|
| Trùng từng dòng | b1_lay_so, b1_tim_khong_ra, b2_cay_thu_muc, b2_phu_luc_so, c2, c4, c9, d3, d6, d6b, d6c, d7 (sau khi che email), d8, d9, d10, d11, d12; 5 tệp `d1_*.txt` trùng từng byte |
| Chỉ khác dòng không phải số | b2_lay_so: dòng 2 là sha256 của chính script (đã đổi dòng đường dẫn). c1: giờ chạy, số giây đọc, đường dẫn và sha256 hai tệp Excel; mở hai tệp ra thì mọi phần bên trong trùng từng byte với bản ở thư mục quyển (sha256 khác vì zip ghi ngày giờ tạo). c3 (`repo_lan2`): chỉ khác dòng đường dẫn ảnh, sha256 ảnh trùng; lần `repo_lan1` ghi ảnh vào thư mục tạm của máy nên không đưa vào repo. d1: 6 dòng cảnh báo đổi thứ tự (script so hai tập dòng bằng `set`), sắp lại thì trùng |
| Khác vì chương 2 đã sửa sau lần chạy gốc | d2, d4, d5 đọc `chuong_2_v5.md` hiện tại (sau lần chạy gốc, chương được thêm Bảng 2.20 ở mục 2.6.5, rồi sửa 2.4.2, 2.4.4, Bảng 2.18, 2.31, 2.38, 2.39 và thêm tài liệu [44]), nên phần đánh dấu "số có trong chương" khác. Chạy một bản tạm của chính script, chỉ trỏ tệp chương về bản lúc chạy gốc: d2, d4 với `_luu_tru\chuong_2_v5_truoc_D.md`, d5 với `_luu_tru\chuong_2_v5_truoc_D2.md`: d4, d5 trùng từng dòng, d2 chỉ khác dòng 1 (tên tệp chương) |

## Tìm kiếm qua API thật (16/12/2026)

Số "không ra" ở 3.2.1 và số 304 lấy từ mô phỏng trên CSV, nên kiểm lại trên hệ thống thật: `a2/a2_api_tim_kiem.py` gọi
`GET /api/products` của Spring Boot (jar đóng gói từ commit `25b6caf`, CSDL H2; log khởi động
`log/a2_spring_20261216_lan1.log`, đóng gói `log/a2_mvn_package_20261216_lan1.log`) và so với mô phỏng chép từ
`b1_lay_so.py` mục [5]. Log: `log/a2_api_tim_kiem_20261216_lan1.log`. Đạt cả 4:

| Truy vấn | API | Mô phỏng (log cũ) |
|---|---|---|
| `keyword=d3101&type=than` | 0 dòng | 0 |
| `keyword=nikon 36mm&type=ong` | 0 dòng | 0 |
| `keyword=d3100` (mọi loại) | 100 dòng, trùng id và thứ tự 100 dòng đầu của mô phỏng | 304, hiện 100 |
| `keyword=nikon 35mm 1.8g&type=ong` | 2560, 2981, 12283, 13212, 13322, 13438 | 6 id đó |
