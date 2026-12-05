# Chương 3. Xây dựng hệ thống tích hợp

## Pipeline ngoại tuyến và trực tuyến

```mermaid
flowchart LR
    subgraph Offline["Chương 2 · Xử lý ngoại tuyến"]
        A["Tương tác và metadata Amazon"] --> B["Lọc lĩnh vực, gộp lặp, k-core và chia theo thời gian"]
        B --> C["Huấn luyện và đánh giá LightGCN"]
        B --> D["Định danh ngàm, ma trận M và đồ thị tri thức"]
        C --> E["Embeddings seed 1, ánh xạ ID và tập lịch sử"]
    end
    subgraph Online["Chương 3 · Tích hợp trực tuyến"]
        F["FastAPI 1.3 · xếp hạng, mặt nạ QĐ 4-9 và giải thích theo đường"]
        G["Spring Boot · API tư vấn và nghiệp vụ"]
        H["React · hồ sơ, gợi ý, danh mục, giỏ và đặt hàng"]
        I[("PostgreSQL · SKU, giá, tồn và đơn hàng")]
        H <--> G
        G <--> F
        G <--> I
    end
    E --> F
    D --> F
```

Đường dẫn pipeline ở `ai/pipeline/01_filter_camera_domain.py`, `02_split_time_aware.py`, các bước `03`–`04`, `05b_lightgcn_train.py` và `09_explain_lightgcn.py`. `ai/service/core.py` dùng artifacts đã chốt. Ở luồng **Gợi ý tài khoản**, Spring lấy ánh xạ tài khoản đã pin version và hash embeddings, gọi FastAPI rồi ghép ASIN với SKU đang bán trong PostgreSQL. Chế độ xem hồ sơ nghiên cứu cũ vẫn có thể trình diễn toàn bộ danh sách xếp hạng. Các yêu cầu `all_history` dùng tập lịch sử đầy đủ theo [hợp đồng 1.3](api_contract.md).

## Use Case đã triển khai

| Use Case | Tác nhân | Luồng chính và ngoại lệ |
| --- | --- | --- |
| Xem danh mục | Khách xem demo | Tải danh mục đã công bố từ DB, lọc theo chuỗi và loại. Trạng thái chờ, lỗi tải và danh mục trống có thông báo. |
| Tạo phiên tài khoản | Khách xem demo | Đăng ký tài khoản khách hoặc đăng nhập bằng phiên Spring. Ghi đơn và đổi trạng thái cần CSRF và quyền tương ứng. |
| Tư vấn cá nhân hóa | Khách chọn hồ sơ nghiên cứu | Nhập hoặc chọn ID nội bộ, gọi Spring, nhận đúng thứ hạng và xem giải thích đã xác minh nếu có. Hồ sơ ngoài tập dữ liệu hoặc dịch vụ dừng trả thông báo riêng. |
| Kiểm tra tương thích | Khách xem chi tiết ống kính | Chọn thân trong hồ sơ, gọi `/api/compat`. Hiển thị mức thuộc M hoặc trạng thái thiếu dữ liệu. |
| Chuyển từ tư vấn đến giỏ | Khách chọn một gợi ý | Ghép ASIN để tìm SKU đang bán, hiện giá và tồn demo. Mục ngoài danh mục vẫn hiện trong kết quả nghiên cứu. |
| Đặt hàng COD | Khách đã đăng nhập | Chọn số lượng, nhập tên và địa chỉ giả lập, xác nhận. Spring kiểm tồn, tính giá và gắn chủ đơn. Yêu cầu lặp cùng chủ đơn, mã và nội dung nhận lại kết quả cũ. |
| Xem và xử lý đơn | Chủ đơn, quản trị | Chủ đơn xem lịch sử và snapshot sản phẩm. Quản trị có quyền xác nhận, chuyển giao, đánh dấu đã giao hoặc hủy theo trạng thái. Hủy hợp lệ hoàn tồn một lần. |
| Quản trị sản phẩm | Quản trị | Tạo SKU, sửa thông tin hoặc ngừng bán. Phiên bản bản ghi bảo vệ thay đổi tồn khi người khác vừa đặt hàng hoặc sửa sản phẩm. |

## Sơ đồ lớp

```mermaid
classDiagram
    class AdvisorController
    class AdvisorService
    class ModelServiceClient
    class StoreCatalogController
    class CheckoutController
    class CheckoutService
    class CheckoutRequest
    class ProductRepository
    class Product
    class StoreAccounts
    class StoreRecommendations
    class CatalogEditor
    AdvisorController --> AdvisorService
    AdvisorService --> ModelServiceClient
    StoreCatalogController --> ProductRepository
    CheckoutController --> CheckoutService
    CheckoutController --> StoreAccounts : chủ đơn
    CheckoutController ..> CheckoutRequest
    CheckoutService --> ProductRepository : khóa sản phẩm
    ProductRepository --> Product
    StoreRecommendations --> AdvisorService
    StoreRecommendations --> ProductRepository : ASIN
    CatalogEditor --> ProductRepository
```

`CheckoutService` dùng `JdbcClient` cho khóa duy nhất của mã yêu cầu và các bản ghi đơn. JPA truy vấn và cập nhật sản phẩm trong cùng giao dịch PostgreSQL. Mã đơn là UUID của yêu cầu, mã này phân xử đồng thời tại ràng buộc khóa chính. Các dòng sản phẩm được khóa theo thứ tự ID.

## Sequence từ gợi ý đến đặt hàng

```mermaid
sequenceDiagram
    actor Khach
    participant R as React
    participant S as Spring Boot
    participant F as FastAPI
    participant P as PostgreSQL
    R->>S: GET /api/store/catalog
    S->>P: Đọc sản phẩm có SKU
    P-->>S: Giá và tồn
    S-->>R: Danh mục bán hàng
    Khach->>R: Đăng nhập tài khoản demo gắn hồ sơ 409
    R->>S: GET /api/store/recommendations
    S->>P: Đọc hồ sơ nghiên cứu theo tài khoản và phiên bản
    S->>F: Gọi hợp đồng 1.3
    F-->>S: Thứ hạng, ASIN, mặt nạ và giải thích
    S->>P: Ghép ASIN với SKU đang bán
    S-->>R: SKU và thứ hạng mô hình
    R->>R: Thêm SKU vào giỏ
    Khach->>R: Xác nhận COD demo
    R->>S: POST /api/store/orders, UUID và số lượng
    S->>P: Mở giao dịch, giữ mã đơn và khóa dòng sản phẩm
    alt Còn hàng
        S->>P: Lưu snapshot giá, tính tổng và giảm tồn
        S-->>R: Mã đơn và tổng do máy chủ tính
    else Tồn kho đã thay đổi
        S->>P: Rollback
        S-->>R: 409 OUT_OF_STOCK
    end
```

## Cơ sở dữ liệu

```mermaid
erDiagram
    PRODUCTS ||--o{ STORE_ORDER_ITEMS : "được chụp lại"
    STORE_ORDERS ||--|{ STORE_ORDER_ITEMS : "có"
    STORE_ACCOUNTS o|--o{ STORE_ORDERS : "sở hữu"
    STORE_ACCOUNTS ||--o{ STORE_RESEARCH_PROFILES : "được gán"
    STORE_ACCOUNTS ||--o{ USER_BEHAVIORS : "thực hiện"
    PRODUCTS ||--o{ USER_BEHAVIORS : "được tương tác"
    STORE_ACCOUNTS {
        bigint id PK
        varchar email UK
        varchar password_hash
        varchar role
    }
    STORE_RESEARCH_PROFILES {
        bigint account_id PK,FK
        varchar contract_version PK
        char embeddings_sha256 PK
        int model_user_id
    }
    USER_BEHAVIORS {
        uuid event_id PK
        bigint user_id FK
        bigint product_id FK
        varchar event_type
        timestamptz occurred_at
    }
    PRODUCTS {
        bigint id PK
        varchar sku UK
        varchar asin UK
        decimal price
        int stock
        boolean active
        bigint version
    }
    STORE_ORDERS {
        uuid id PK
        bigint account_id FK
        varchar status
        varchar buyer_name
        varchar delivery_address
        decimal total
        timestamptz created_at
    }
    STORE_ORDER_ITEMS {
        uuid order_id PK,FK
        bigint product_id PK,FK
        varchar sku
        varchar name
        int quantity
        decimal unit_price
    }
```

V2 thêm SKU/ASIN cho danh mục demo, V3 lưu snapshot tên, SKU và giá theo từng dòng đơn. V4 thêm chủ đơn, quyền và trạng thái. V5 pin ánh xạ theo hợp đồng và embeddings. V6 ghi sự kiện có người dùng, sản phẩm và giờ máy chủ. V7 thêm trạng thái đang bán và phiên bản sản phẩm. Giỏ nằm trong trình duyệt, còn số lượng đặt và tổng tiền được xác thực tại Spring. Sự kiện `VIEW` trong luồng gợi ý v2 ghi nhận khi mở giải thích. Hệ thống chạy demo cục bộ với COD và hồ sơ nghiên cứu ẩn danh.

## Mẫu xuyên suốt để trình bày

Hồ sơ cũ 409 có 3 tương tác train, 1 val và 1 test theo `ai/data/processed/`. Thân Nikon D3100 (`item_id=9022`) nằm trong train. Với seed 1 và `all_history`, gợi ý hạng 2 là ống Nikon 55–200 mm (`item_id=15485`, ASIN `B01DZP4UAM`). API tương thích trả `m=1` với thân này. ASIN ghép sang SKU `NIKON-DX-55-200-VR`, cho phép đưa đúng biến thể vào giỏ và đặt COD. Trên cùng thân, ống `13448` trả `m=0` và ống `105` nằm ngoài M. Giải thích được xác minh theo đường và gắn với cặp thân–ống. Độ chính xác, Recall và NDCG của mô hình vẫn lấy theo mốc thực nghiệm Chương 2.
