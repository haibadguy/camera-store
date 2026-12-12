import { useMemo, useState } from "react";
import "./styles.css";
import RecommendationDemo from "./RecommendationDemo";

// Ảnh sản phẩm minh họa lưu trong frontend/public/img/ (tải từ Unsplash ngày 12/12/2026) để trang chạy không cần mạng.
const localImage = (file: string) => `${import.meta.env.BASE_URL}img/${file}`;

// Ảnh không có hoặc tải lỗi: hiện ô xám ghi tên sản phẩm thay cho ảnh vỡ.
const ProductImage = ({ src, name }: { src: string; name: string }) => {
  const [failed, setFailed] = useState(false);
  if (!src || failed) {
    return (
      <div className="product-image-fallback" role="img" aria-label={name}>
        <span>{name}</span>
      </div>
    );
  }
  return <img src={src} alt={name} onError={() => setFailed(true)} />;
};

// SVG Icons for professional E-Commerce UI (No emojis!)
const SearchIcon = () => (
  <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
    <circle cx="11" cy="11" r="8"></circle>
    <line x1="21" y1="21" x2="16.65" y2="16.65"></line>
  </svg>
);

const ShoppingBagIcon = () => (
  <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
    <path d="M6 2L3 6v14a2 2 0 0 0 2 2h14a2 2 0 0 0 2-2V6l-3-4z"></path>
    <line x1="3" y1="6" x2="21" y2="6"></line>
    <path d="M16 10a4 4 0 0 1-8 0"></path>
  </svg>
);

const FilterIcon = () => (
  <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
    <polygon points="22 3 2 3 10 12.46 10 19 14 21 14 12.46 22 3"></polygon>
  </svg>
);

const CloseIcon = () => (
  <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
    <line x1="18" y1="6" x2="6" y2="18"></line>
    <line x1="6" y1="6" x2="18" y2="18"></line>
  </svg>
);

type CameraSpec = {
  sensor: string;
  resolution: string;
  mount: string;
  video: string;
  weight: string;
};

type Product = {
  id: number;
  name: string;
  brand: string;
  category: string;
  price: number;
  image: string;
  description: string;
  specs: CameraSpec;
  useCases: string[];
};

const PRODUCTS_DATA: Product[] = [
  {
    id: 1,
    name: "Sony Alpha A7 IV Body",
    brand: "Sony",
    category: "Mirrorless",
    price: 54990000,
    image: localImage("unsplash-1516035069371-29a1b244cc32.jpg"),
    description: "Máy ảnh Full-frame hybrid trang bị cảm biến Exmor R 33.0 MP, quay phim 4K 60p 10-bit và hệ thống lấy nét Real-time Eye AF.",
    specs: { sensor: "Full-frame", resolution: "33.0 MP", mount: "Sony E", video: "4K 60p", weight: "658g" },
    useCases: ["portrait", "event", "vlog"]
  },
  {
    id: 2,
    name: "Canon EOS R6 Mark II Body",
    brand: "Canon",
    category: "Mirrorless",
    price: 58990000,
    image: "", // link ảnh gốc (unsplash photo-1606986628253) trả 404 ngày 12/12/2026: hiện ảnh dự phòng
    description: "Tốc độ chụp liên tiếp 40 hình/giây, hệ thống chống rung IBIS 8 stop và lấy nét Dual Pixel CMOS AF II mượt mà.",
    specs: { sensor: "Full-frame", resolution: "24.2 MP", mount: "Canon RF", video: "4K 60p", weight: "670g" },
    useCases: ["sports", "portrait", "event"]
  },
  {
    id: 3,
    name: "Fujifilm X-T5 Body (Black / Silver)",
    brand: "Fujifilm",
    category: "Mirrorless",
    price: 42990000,
    image: localImage("unsplash-1502920917128-1aa500764cbd.jpg"),
    description: "Cảm biến APS-C X-Trans 5 HR 40.2 MP, giả lập màu phim Film Simulation độc quyền và thiết kế cơ học hoài cổ.",
    specs: { sensor: "APS-C", resolution: "40.2 MP", mount: "Fujifilm X", video: "6.2K 30p", weight: "557g" },
    useCases: ["travel", "street", "portrait"]
  },
  {
    id: 4,
    name: "Sony ZV-E10 II Kit 16-50mm",
    brand: "Sony",
    category: "Vlog Camera",
    price: 22990000,
    image: localImage("unsplash-1526170375885-4d8ecf77b99f.jpg"),
    description: "Máy ảnh thiết kế chuyên dụng cho quay Vlog, màn hình xoay lật 180 độ, micro định hướng 3 khoang lọc gió.",
    specs: { sensor: "APS-C", resolution: "26.0 MP", mount: "Sony E", video: "4K 60p", weight: "377g" },
    useCases: ["vlog", "travel"]
  },
  {
    id: 5,
    name: "Nikon Z6 III Body",
    brand: "Nikon",
    category: "Mirrorless",
    price: 64990000,
    image: localImage("unsplash-1617005082133-548c4dd27f35.jpg"),
    description: "Cảm biến Partially-stacked CMOS 24.5 MP, quay phim 6K N-RAW và kính ngắm EVF độ sáng 4000 nits.",
    specs: { sensor: "Full-frame", resolution: "24.5 MP", mount: "Nikon Z", video: "6K 60p RAW", weight: "760g" },
    useCases: ["sports", "vlog", "event"]
  },
  {
    id: 6,
    name: "Ống kính Sony FE 85mm f/1.4 GM II",
    brand: "Sony",
    category: "Ống kính",
    price: 47990000,
    image: localImage("unsplash-1617005082133-548c4dd27f35.jpg"),
    description: "Ống kính tiêu cự 85mm chuyên chụp chân dung, khẩu độ lớn f/1.4 tạo hiệu ứng bokeh mượt mà.",
    specs: { sensor: "Ống kính Prime", resolution: "N/A", mount: "Sony E", video: "AF êm ái", weight: "642g" },
    useCases: ["portrait", "event"]
  }
];

const formatVND = (amount: number) => {
  return new Intl.NumberFormat("vi-VN").format(amount) + " ₫";
};

export default function App() {
  const [activeView, setActiveView] = useState<"catalog" | "recommendation">("catalog");
  const [searchQuery, setSearchQuery] = useState("");
  const [selectedBrand, setSelectedBrand] = useState("All");
  const [selectedCategory, setSelectedCategory] = useState("All");
  const [maxPrice, setMaxPrice] = useState<number>(70000000);
  const [selectedMount, setSelectedMount] = useState("All");
  const [selectedUseCase, setSelectedUseCase] = useState("All");
  const [sortBy, setSortBy] = useState<"featured" | "price-asc" | "price-desc">("featured");

  const [cartCount, setCartCount] = useState(0);
  const [detailProduct, setDetailProduct] = useState<Product | null>(null);

  const filteredProducts = useMemo(() => {
    let result = PRODUCTS_DATA.filter((p) => {
      const matchSearch = searchQuery === "" || `${p.name} ${p.brand} ${p.category}`.toLowerCase().includes(searchQuery.toLowerCase());
      const matchBrand = selectedBrand === "All" || p.brand === selectedBrand;
      const matchCategory = selectedCategory === "All" || p.category === selectedCategory;
      const matchPrice = p.price <= maxPrice;
      const matchMount = selectedMount === "All" || p.specs.mount.toLowerCase().includes(selectedMount.toLowerCase());
      const matchUseCase = selectedUseCase === "All" || p.useCases.includes(selectedUseCase);
      return matchSearch && matchBrand && matchCategory && matchPrice && matchMount && matchUseCase;
    });

    if (sortBy === "price-asc") result.sort((a, b) => a.price - b.price);
    if (sortBy === "price-desc") result.sort((a, b) => b.price - a.price);

    return result;
  }, [searchQuery, selectedBrand, selectedCategory, maxPrice, selectedMount, selectedUseCase, sortBy]);

  const resetFilters = () => {
    setSearchQuery("");
    setSelectedBrand("All");
    setSelectedCategory("All");
    setMaxPrice(70000000);
    setSelectedMount("All");
    setSelectedUseCase("All");
    setSortBy("featured");
  };

  if (activeView === "recommendation") {
    return <RecommendationDemo onExit={() => setActiveView("catalog")} />;
  }

  return (
    <div className="store-container">
      {/* 1. TOP UTILITY BAR */}
      <div className="top-utility-bar">
        <div className="site-wrapper top-utility-content">
          <div className="utility-info">
            <strong>Dữ liệu minh họa</strong>
          </div>
        </div>
      </div>

      {/* 2. MAIN STORE HEADER */}
      <header className="site-header">
        <div className="site-wrapper header-content">
          {/* Logo */}
          <div className="site-logo" onClick={resetFilters}>
            <span className="logo-main">CAMERA STORE</span>
            <span className="logo-sub">Hệ thống máy ảnh & thiết bị nhiếp ảnh</span>
          </div>

          {/* Search Bar */}
          <div className="header-search-wrap">
            <div className="search-input-box">
              <SearchIcon />
              <input
                type="text"
                placeholder="Tìm kiếm máy ảnh, ống kính, thiết bị..."
                value={searchQuery}
                onChange={(e) => setSearchQuery(e.target.value)}
              />
              {searchQuery && (
                <button className="clear-btn" onClick={() => setSearchQuery("")}>
                  <CloseIcon />
                </button>
              )}
            </div>
          </div>

          {/* Header Actions */}
          <div className="header-right-actions">
            <div className="shopping-cart-widget">
              <div className="cart-icon-container">
                <ShoppingBagIcon />
                {cartCount > 0 && <span className="cart-badge-count">{cartCount}</span>}
              </div>
              <div className="cart-text">
                <span className="cart-label">Giỏ hàng minh họa</span>
                <span className="cart-sub">{cartCount} sản phẩm</span>
              </div>
            </div>
          </div>
        </div>
      </header>

      {/* 3. CATEGORY NAVIGATION BAR */}
      <nav className="site-nav">
        <div className="site-wrapper nav-content">
          <button className={selectedCategory === "All" ? "nav-item active" : "nav-item"} onClick={() => setSelectedCategory("All")}>
            Tất cả sản phẩm
          </button>
          <button className={selectedCategory === "Mirrorless" ? "nav-item active" : "nav-item"} onClick={() => setSelectedCategory("Mirrorless")}>
            Máy ảnh Mirrorless
          </button>
          <button className={selectedCategory === "Ống kính" ? "nav-item active" : "nav-item"} onClick={() => setSelectedCategory("Ống kính")}>
            Ống kính (Lens)
          </button>
          <button className={selectedCategory === "Vlog Camera" ? "nav-item active" : "nav-item"} onClick={() => setSelectedCategory("Vlog Camera")}>
            Máy ảnh Compact & Vlog
          </button>
          <button className="nav-item api-demo-link" onClick={() => setActiveView("recommendation")}>
            Tư vấn thiết bị
          </button>
        </div>
      </nav>

      {/* 4. PROMO HERO BANNER */}
      <section className="promo-banner-section">
        <div className="site-wrapper promo-container">
          <div className="promo-text-wrap">
            <span className="promo-tag">KHÁM PHÁ THIẾT BỊ NHIẾP ẢNH</span>
            <h1>Khám phá máy ảnh và ống kính</h1>
            <p>
              Danh mục, hình ảnh và giá trên trang chủ chỉ dùng để minh họa giao diện.
              Chọn hồ sơ trong phần Tư vấn thiết bị để xem gợi ý và thông tin tương thích.
            </p>
            <div className="promo-actions">
              <button className="primary-action-btn" onClick={() => setActiveView("recommendation")}>
                Xem tư vấn theo hồ sơ
              </button>
              <button className="secondary-action-btn" onClick={() => setSelectedCategory("Mirrorless")}>
                Xem máy ảnh Mirrorless
              </button>
            </div>
          </div>
        </div>
      </section>

      {/* 5. MAIN CATALOG LAYOUT */}
      <main className="site-wrapper main-layout">
        {/* SIDEBAR FILTER */}
        <aside className="sidebar-filter-panel">
          <div className="filter-panel-header">
            <div className="panel-title">
              <FilterIcon />
              <span>Bộ lọc tìm kiếm</span>
            </div>
            {(selectedBrand !== "All" || selectedUseCase !== "All" || selectedMount !== "All" || maxPrice < 70000000) && (
              <button className="reset-filter-btn" onClick={resetFilters}>Xóa lọc</button>
            )}
          </div>

          {/* Filter Group: Nhu cầu */}
          <div className="filter-block">
            <h4 className="filter-heading">Nhu cầu sử dụng</h4>
            <div className="filter-options-list">
              {[
                { id: "All", name: "Tất cả nhu cầu" },
                { id: "portrait", name: "Chụp chân dung & xóa phông" },
                { id: "travel", name: "Du lịch & phượt gọn nhẹ" },
                { id: "vlog", name: "Quay Vlogging & Content" },
                { id: "sports", name: "Chụp thể thao & chuyển động" }
              ].map((item) => (
                <label key={item.id} className="radio-option">
                  <input
                    type="radio"
                    name="usecase-radio"
                    checked={selectedUseCase === item.id}
                    onChange={() => setSelectedUseCase(item.id)}
                  />
                  <span>{item.name}</span>
                </label>
              ))}
            </div>
          </div>

          {/* Filter Group: Ngân sách */}
          <div className="filter-block">
            <h4 className="filter-heading">Ngân sách tối đa</h4>
            <div className="price-range-container">
              <div className="price-current-value">{formatVND(maxPrice)}</div>
              <input
                type="range"
                min={20000000}
                max={70000000}
                step={5000000}
                value={maxPrice}
                onChange={(e) => setMaxPrice(Number(e.target.value))}
              />
              <div className="range-bounds">
                <span>20 triệu</span>
                <span>70 triệu+</span>
              </div>
            </div>
          </div>

          {/* Filter Group: Hãng sản xuất */}
          <div className="filter-block">
            <h4 className="filter-heading">Thương hiệu</h4>
            <div className="chip-options-grid">
              {["All", "Sony", "Canon", "Fujifilm", "Nikon"].map((brand) => (
                <button
                  key={brand}
                  className={selectedBrand === brand ? "chip-btn active" : "chip-btn"}
                  onClick={() => setSelectedBrand(brand)}
                >
                  {brand === "All" ? "Tất cả" : brand}
                </button>
              ))}
            </div>
          </div>

          {/* Filter Group: Ngàm Lens */}
          <div className="filter-block">
            <h4 className="filter-heading">Ngàm Lens tương thích</h4>
            <select
              className="select-field"
              value={selectedMount}
              onChange={(e) => setSelectedMount(e.target.value)}
            >
              <option value="All">Tất cả ngàm lens</option>
              <option value="Sony E">Sony E-mount</option>
              <option value="Canon RF">Canon RF-mount</option>
              <option value="Fujifilm X">Fujifilm X-mount</option>
              <option value="Nikon Z">Nikon Z-mount</option>
            </select>
          </div>
        </aside>

        {/* PRODUCT LIST CONTENT */}
        <section className="catalog-products-section">
          {/* Toolbar */}
          <div className="catalog-toolbar">
            <div className="toolbar-left">
              <h2>Danh sách thiết bị nhiếp ảnh</h2>
              <span className="results-count">Hiển thị {filteredProducts.length} sản phẩm</span>
            </div>

            <div className="toolbar-right">
              <label>Sắp xếp:</label>
              <select
                className="select-field sort-select"
                value={sortBy}
                onChange={(e) => setSortBy(e.target.value as any)}
              >
                <option value="featured">Sản phẩm nổi bật</option>
                <option value="price-asc">Giá: Thấp đến Cao</option>
                <option value="price-desc">Giá: Cao đến Thấp</option>
              </select>
            </div>
          </div>

          {/* Active filter tags */}
          {(selectedBrand !== "All" || selectedUseCase !== "All" || selectedMount !== "All" || maxPrice < 70000000) && (
            <div className="active-filter-tags">
              <span className="tag-label">Bộ lọc đang áp dụng:</span>
              {selectedBrand !== "All" && <span className="filter-tag">Hãng: {selectedBrand}</span>}
              {selectedUseCase !== "All" && <span className="filter-tag">Nhu cầu: {selectedUseCase}</span>}
              {selectedMount !== "All" && <span className="filter-tag">Ngàm: {selectedMount}</span>}
              {maxPrice < 70000000 && <span className="filter-tag">Dưới: {formatVND(maxPrice)}</span>}
              <button className="clear-tags-btn" onClick={resetFilters}>Xóa tất cả</button>
            </div>
          )}

          {/* Products Grid */}
          {filteredProducts.length === 0 ? (
            <div className="no-products-card">
              <h3>Không tìm thấy sản phẩm phù hợp</h3>
              <p>Rất tiếc, không có máy ảnh nào khớp với các tiêu chí lọc hiện tại của bạn.</p>
              <button className="secondary-action-btn dark" onClick={resetFilters}>Xóa bộ lọc tìm kiếm</button>
            </div>
          ) : (
            <div className="products-grid">
              {filteredProducts.map((product) => (
                <article key={product.id} className="product-card">
                  {/* Image wrap */}
                  <div className="product-image-container" onClick={() => setDetailProduct(product)}>
                    <ProductImage key={product.image} src={product.image} name={product.name} />
                  </div>

                  {/* Card Info */}
                  <div className="product-card-body">
                    <div className="product-brand-meta">{product.brand} • {product.category}</div>
                    <h3 className="product-title" onClick={() => setDetailProduct(product)}>
                      {product.name}
                    </h3>

                    {/* Technical Specs Tags */}
                    <div className="specs-pills-row">
                      <span className="spec-pill">{product.specs.sensor}</span>
                      <span className="spec-pill">{product.specs.resolution}</span>
                      <span className="spec-pill">Ngàm {product.specs.mount}</span>
                    </div>

                    {/* Giá minh họa */}
                    <div className="price-stock-row">
                      <div className="price-container">
                        <span className="main-price">{formatVND(product.price)}</span>
                      </div>
                    </div>

                    {/* Action buttons */}
                    <div className="card-buttons-row">
                      <button className="add-cart-btn" onClick={() => setCartCount(cartCount + 1)}>
                        Thêm vào giỏ
                      </button>
                      <button className="view-detail-btn" onClick={() => setDetailProduct(product)}>
                        Chi tiết
                      </button>
                    </div>
                  </div>
                </article>
              ))}
            </div>
          )}
        </section>
      </main>

      {/* 7. PRODUCT DETAIL SPECS DIALOG */}
      {detailProduct && (
        <div className="dialog-overlay" onClick={() => setDetailProduct(null)}>
          <div className="detail-dialog-box" onClick={(e) => e.stopPropagation()}>
            <button className="dialog-close-btn" onClick={() => setDetailProduct(null)}>
              <CloseIcon />
            </button>

            <div className="detail-dialog-layout">
              <div className="detail-media-wrap">
                <ProductImage key={detailProduct.image} src={detailProduct.image} name={detailProduct.name} />
              </div>

              <div className="detail-specs-wrap">
                <div className="product-brand-meta">{detailProduct.brand} • {detailProduct.category}</div>
                <h2>{detailProduct.name}</h2>
                <div className="detail-price">{formatVND(detailProduct.price)}</div>

                <p className="detail-description">{detailProduct.description}</p>

                <h4>Thông số kỹ thuật chi tiết:</h4>
                <table className="specs-table">
                  <tbody>
                    <tr><td>Cảm biến (Sensor)</td><td><strong>{detailProduct.specs.sensor}</strong></td></tr>
                    <tr><td>Độ phân giải</td><td><strong>{detailProduct.specs.resolution}</strong></td></tr>
                    <tr><td>Ngàm Lens tương thích</td><td><strong>{detailProduct.specs.mount}</strong></td></tr>
                    <tr><td>Quay video</td><td><strong>{detailProduct.specs.video}</strong></td></tr>
                    <tr><td>Trọng lượng body</td><td><strong>{detailProduct.specs.weight}</strong></td></tr>
                  </tbody>
                </table>

                <button className="add-cart-large-btn" onClick={() => { setCartCount(cartCount + 1); setDetailProduct(null); }}>
                  Thêm vào giỏ hàng
                </button>
              </div>
            </div>
          </div>
        </div>
      )}

      {/* 8. FOOTER */}
      <footer className="site-footer">
        <div className="site-wrapper footer-content">
          <div className="footer-column">
            <h4>CAMERA STORE</h4>
            <p>Giao diện minh họa danh mục máy ảnh và ống kính trong đồ án tư vấn thiết bị nhiếp ảnh.</p>
          </div>
          <div className="footer-column">
            <h4>Sản Phẩm Nổi Bật</h4>
            <ul>
              <li>Máy ảnh Full-frame Sony Alpha</li>
              <li>Máy ảnh Canon EOS R Series</li>
              <li>Máy ảnh Fujifilm X Series</li>
              <li>Máy ảnh Nikon Z Series</li>
            </ul>
          </div>
          <div className="footer-column">
            <h4>Về bản minh họa</h4>
            <ul>
              <li>Sản phẩm và giá trên trang chủ là dữ liệu minh họa.</li>
              <li>Phần tư vấn sử dụng các hồ sơ có sẵn.</li>
              <li>Không thực hiện giao dịch mua bán.</li>
            </ul>
          </div>
        </div>
        <div className="footer-copyright">
          <div className="site-wrapper">
            <p>© 2026 Camera Store Project. Designed with E-Commerce Best Practices.</p>
          </div>
        </div>
      </footer>
    </div>
  );
}
