# Ma trận kiểm chứng Chương 3 v2

Nhánh `rebuild/chapter-3`, baseline `v1.0.0-legacy` (`99bbe99`). Môi trường cục bộ Windows, Java 21, PostgreSQL 17 cô lập, FastAPI 1.3 với LightGCN seed 1 và Edge headless. `store_e2e.mjs` cần DB kiểm thử riêng có seed còn hàng, tài khoản demo và quản trị nếu chạy đủ nhánh kiểm tra. Lệnh kiểm phần hợp đồng legacy dùng `tools/demo_e2e/demo_e2e.mjs --phase up`.

| ID | UC / tình huống | Trạng thái | Minh chứng và giới hạn |
| --- | --- | --- | --- |
| T01 | UC01, thành công, sai mật khẩu, email trùng, đăng xuất | PASS | `store_e2e.mjs` |
| T02 | UC01, UC13–16, khách truy cập admin, CSRF và đơn của tài khoản khác | PASS | `store_e2e.mjs` kiểm 401/403/404, chủ đơn và không có mật khẩu trong API quản trị |
| T03 | UC04–05, lọc, sắp xếp và pagination | NOT RUN | Chưa có sắp xếp và pagination |
| T04 | UC06, UC14, ASIN/SKU và sửa đồng thời | PASS | Gợi ý Nikon đúng SKU, tạo SKU trùng và phiên bản sửa cũ trả 409 |
| T05 | UC11, số lượng | PASS | `quantity=0` trả 422, vượt tồn trả 409 |
| T06 | UC12, tổng tiền phía máy chủ | PASS | Giá chụp từ DB, trường tổng tự gửi không đổi kết quả |
| T07 | UC12, gửi lại và hai đơn tranh tồn | PASS | Cùng UUID chỉ một lần trừ kho. Hai yêu cầu tranh số lượng còn lại trả 200/409 |
| T08 | UC15, trạng thái sai và hủy lặp | PASS | Bước sai trả 409, hủy hai lần chỉ hoàn tồn một lần |
| T09 | UC07, hồ sơ nghiên cứu cũ | PASS | Tài khoản demo 409, API 1.3, pin hash, giữ đúng hạng |
| T10 | UC07, tài khoản mới | PASS | Hiện trạng `NO_RESEARCH_PROFILE`, đưa về danh mục. Chưa đánh giá một mô hình cold-start |
| T11 | UC09, M=1 và M=0 | PASS | Thân 9022, ống 15485 trả M=1, ống 13448 trả M=0, nhánh nghiêm ngặt giữ đúng hai hạng 2 và 4 |
| T12 | UC09, ngoài M | PASS | Ống 105 ngoài M, `m=null`; luồng nghiêm ngặt chỉ chấp nhận M=1 đúng cặp |
| T13 | UC09, danh sách nghiêm ngặt rỗng | PASS | Kiểm API riêng trên DB cô lập, ngừng bán tất cả SKU tương thích rồi kiểm `items=[]` và khôi phục dữ liệu thử |
| T14 | UC10, giải thích thiếu hoặc sai | PARTIAL | Legacy chạy `verified=false`; v2 kiểm nút ASIN trong đường. Còn fixture đường sai dành riêng cho v2 |
| T15 | UC07, FastAPI ngừng | PASS | Tài khoản gắn 409 nhận 503, catalog vẫn trả 200 từ Spring trỏ tới cổng FastAPI đang tắt |
| T16 | UC07, lỗi schema/trùng/không map | PARTIAL | API legacy có test lỗi; v2 giữ đúng hạng và ghép theo ASIN. Chưa chạy fixture trùng/malformed cho lớp nghiệp vụ v2 |
| T17 | UC07, sai artifact | PARTIAL | Launcher đã dừng đúng khi `user_map.json` sai checksum. Chưa chạy fixture `/health` trả hash khác với mapping trong v2 |
| T18 | UC17, hành vi | PASS | Edge mở giải thích và thêm giỏ, PostgreSQL ghi `VIEW` và `ADD_TO_CART` |
| T19 | UC14, ngừng bán/hết hàng | PASS | SKU ngừng bán biến mất ở catalog. Phần gợi ý v2 chỉ dùng SKU đang bán còn tồn |
| T20 | G3, responsive và bàn phím | PARTIAL | Edge 1440×900 và 390×844 qua luồng chính. Tablet, bàn phím, các trang còn thiếu và so mockup chưa được duyệt |
| T21 | G2, chạy schema sạch | PASS | Flyway V1–V7, seed demo, Swagger và giao diện chạy trên DB mới. Môi trường kiểm có sẵn JDK, Node và venv |
| T22 | UC12, rollback | PARTIAL | Đơn nhiều sản phẩm có một dòng vượt tồn được rollback. Chưa bơm lỗi kết nối PostgreSQL giữa giao dịch |
| T23 | G5, thông tin bí mật và log | NOT RUN | Cấu hình riêng qua env. Còn kiểm từ đầu trên cấu hình triển khai mục tiêu |
| T24 | UC18, độ trễ | PASS | 5 lần làm nóng, 30 mẫu tuần tự qua Spring với `body_id=9022&k=10`; p50 90,3 ms, p95 141,3 ms. Đo vòng lặp cục bộ, tải máy không kiểm soát |
| T25 | G4, gợi ý thật → SKU → COD | PASS | Playwright Edge, FastAPI thật và PostgreSQL cô lập |

## Chạy lại

```powershell
# Bật hệ thống trên một DB demo riêng với artifacts chuẩn và cấu hình tài khoản demo/quản trị.
.\run_demo.ps1 -Store -Build
# Từ terminal khác, đặt STORE_E2E_DEMO_* và STORE_E2E_ADMIN_* theo tài khoản của DB kiểm thử.
npm.cmd ci --prefix tools/demo_e2e
node tools/demo_e2e/store_e2e.mjs http://127.0.0.1:5173 http://127.0.0.1:8080/api "$env:TEMP\camera-store-v2-evidence"
```

Bài kiểm mua hàng tạo đơn, trừ tồn và kiểm nhánh hủy. Ảnh trong thư mục đầu ra là ảnh triển khai, dùng để kiểm nghiệm responsive và luồng nghiệp vụ. Bản chỉ mục FE hiện ghi `MISSING` cho các ảnh tham chiếu từ Master Plan.
