import { FormEvent, useEffect, useRef, useState } from "react";
import RecommendationDemo from "./RecommendationDemo";
import StoreAccountPanel from "./StoreAccountPanel";
import StoreAdminOrders from "./StoreAdminOrders";
import StoreAdminAccounts from "./StoreAdminAccounts";
import StoreAdminProducts from "./StoreAdminProducts";
import StorePersonalized from "./StorePersonalized";
import { CatalogItem, currentStoreAccount, fetchStoreCatalog, OrderLine, placeStoreOrder, Receipt, recordStoreBehavior, StoreAccount,
  StoreError } from "./services/storeService";
import "./storefront.css";

type Cart = { items: OrderLine[]; requestId?: string };
type View = "catalog" | "advice" | "cart" | "account" | "admin-orders" | "admin-products" | "admin-accounts" | "personalized";

const paths: Record<View, string> = {
  catalog: "/", advice: "/consultation", cart: "/cart", account: "/account", personalized: "/recommendations",
  "admin-orders": "/admin/orders", "admin-products": "/admin/products", "admin-accounts": "/admin/accounts",
};

function locationView(): View {
  return (Object.keys(paths) as View[]).find((key) => paths[key] === window.location.pathname) ?? "catalog";
}

const cartKey = "camera-store-cart-v1";
const emptyCart: Cart = { items: [] };
const currency = new Intl.NumberFormat("vi-VN", { style: "currency", currency: "VND" });

function readCart(): Cart {
  try {
    const stored: Cart = JSON.parse(localStorage.getItem(cartKey) ?? "null");
    if (Array.isArray(stored?.items) && stored.items.every(({ product_id, quantity }) =>
      Number.isSafeInteger(product_id) && product_id > 0 && Number.isInteger(quantity) && quantity > 0 && quantity <= 10)) {
      return stored;
    }
  } catch {
    // Một giỏ hỏng hoặc trình duyệt chặn bộ nhớ vẫn có thể dùng giỏ trong phiên này.
  }
  return emptyCart;
}

export default function Storefront() {
  const [view, setView] = useState<View>(locationView);
  const [account, setAccount] = useState<StoreAccount | null>(null);
  const [loadingAccount, setLoadingAccount] = useState(true);
  const [returnToCart, setReturnToCart] = useState(false);
  const [catalog, setCatalog] = useState<CatalogItem[]>([]);
  const [catalogLoading, setCatalogLoading] = useState(true);
  const [catalogError, setCatalogError] = useState(false);
  const [catalogVersion, setCatalogVersion] = useState(0);
  const [query, setQuery] = useState("");
  const [category, setCategory] = useState("");
  const [cart, setCart] = useState<Cart>(readCart);
  const [buyerName, setBuyerName] = useState("");
  const [address, setAddress] = useState("");
  const [placing, setPlacing] = useState(false);
  const placingRequest = useRef(false);
  const [orderError, setOrderError] = useState("");
  const [receipt, setReceipt] = useState<Receipt>();

  useEffect(() => {
    const controller = new AbortController();
    currentStoreAccount(controller.signal).then(setAccount).catch(() => undefined).finally(() => {
      if (!controller.signal.aborted) setLoadingAccount(false);
    });
    return () => controller.abort();
  }, []);

  useEffect(() => {
    const restoreView = () => setView(locationView());
    window.addEventListener("popstate", restoreView);
    return () => window.removeEventListener("popstate", restoreView);
  }, []);

  useEffect(() => {
    const controller = new AbortController();
    setCatalogLoading(true);
    setCatalogError(false);
    fetchStoreCatalog(controller.signal).then((items) => {
      setCatalog(items);
      setCatalogLoading(false);
    }).catch(() => {
      if (controller.signal.aborted) return;
      setCatalogError(true);
      setCatalogLoading(false);
    });
    return () => controller.abort();
  }, [catalogVersion]);

  useEffect(() => {
    try { localStorage.setItem(cartKey, JSON.stringify(cart)); } catch { /* Dùng giỏ trong phiên. */ }
  }, [cart]);

  function navigate(next: View) {
    if (paths[next] !== window.location.pathname) window.history.pushState(null, "", paths[next]);
    setView(next);
    window.scrollTo(0, 0);
  }

  function setQuantity(productId: number, quantity: number) {
    setCart((current) => ({ items: [
      ...current.items.filter((line) => line.product_id !== productId),
      ...(quantity > 0 ? [{ product_id: productId, quantity }] : []),
    ] }));
    setOrderError("");
    setReceipt(undefined);
  }

  function addToCart(product: Pick<CatalogItem, "id" | "stock">) {
    const quantity = cart.items.find((line) => line.product_id === product.id)?.quantity ?? 0;
    if (quantity < Math.min(product.stock, 10)) {
      setQuantity(product.id, quantity + 1);
      if (account) void recordStoreBehavior(product.id, "ADD_TO_CART");
    }
    navigate("cart");
  }

  async function submit(event: FormEvent) {
    event.preventDefault();
    if (placingRequest.current || !canCheckout) return;
    placingRequest.current = true;
    setPlacing(true);
    setOrderError("");
    try {
      const requestId = cart.requestId ?? crypto.randomUUID();
      setCart({ ...cart, requestId });
      const response = await placeStoreOrder(requestId, buyerName.trim(), address.trim(), cart.items);
      setReceipt(response);
      setCart(emptyCart);
      setBuyerName("");
      setAddress("");
    } catch (error) {
      if (error instanceof StoreError && error.status === 401) setAccount(null);
      setOrderError(error instanceof TypeError || error instanceof DOMException
        ? "Chưa xác nhận được đơn hàng. Thử gửi lại với cùng thông tin."
        : error instanceof Error ? error.message : "Chưa thể đặt hàng. Vui lòng thử lại.");
    } finally {
      setCatalogVersion((version) => version + 1);
      placingRequest.current = false;
      setPlacing(false);
    }
  }

  const itemCount = cart.items.reduce((sum, line) => sum + line.quantity, 0);
  const cartRows = cart.items.map((line) => ({ line, product: catalog.find((item) => item.id === line.product_id) }));
  const canCheckout = account !== null && cartRows.length > 0 && (Boolean(cart.requestId) || (!catalogError && !catalogLoading
    && cartRows.every(({ line, product }) => product && line.quantity <= product.stock)));
  const estimatedTotal = cartRows.reduce((sum, { line, product }) => sum + (product?.price ?? 0) * line.quantity, 0);
  const matching = catalog.filter((item) => (!category || item.category === category) &&
    `${item.name} ${item.brand} ${item.mount} ${item.sku}`.toLocaleLowerCase("vi").includes(query.trim().toLocaleLowerCase("vi")));

  const shopAction = (asin: string) => {
    if (catalogError || catalogLoading) return null;
    const product = catalog.find((item) => item.asin === asin);
    if (!product) return <p className="store-match">Sản phẩm ngoài danh mục bán hàng demo.</p>;
    return <div className="store-match">
      <span>{currency.format(product.price)} · {product.stock ? `Còn ${product.stock} (demo)` : "Hết hàng"}</span>
      <button className="store-primary" disabled={!product.stock} onClick={() => addToCart(product)}>
        Thêm vào giỏ <span className="store-visually-hidden">{product.name}</span>
      </button>
    </div>;
  };

  function changeAccount(next: StoreAccount | null) {
    setAccount(next);
    if (!next) {
      setReceipt(undefined);
      setBuyerName("");
      setAddress("");
      setOrderError("");
      setCart((current) => ({ items: current.items }));
    }
    if (next && returnToCart) { setReturnToCart(false); navigate("cart"); }
  }

  function renderAccount() {
    return loadingAccount ? <p role="status">Đang kiểm tra phiên đăng nhập…</p>
      : <StoreAccountPanel account={account} onAccountChange={changeAccount} />;
  }

  function renderAdmin() {
    if (loadingAccount) return <p role="status">Đang kiểm tra phiên đăng nhập…</p>;
    if (account?.role !== "ADMIN") return <p role="alert">Trang này dành cho quản trị cửa hàng.</p>;
    if (view === "admin-orders") return <StoreAdminOrders />;
    if (view === "admin-products") return <StoreAdminProducts />;
    return <StoreAdminAccounts />;
  }

  if (view === "advice") return <RecommendationDemo onExit={() => navigate("catalog")} renderShopAction={shopAction} />;

  return <div className="store-app">
    <header className="store-header"><div className="store-frame store-navigation">
      <button className="store-wordmark" onClick={() => navigate("catalog")} disabled={placing}>Camera Store</button>
      <nav aria-label="Điều hướng cửa hàng">
        <button onClick={() => navigate("catalog")} aria-current={view === "catalog" ? "page" : undefined} disabled={placing}>Danh mục</button>
        <button onClick={() => navigate("advice")} disabled={placing}>Tư vấn thiết bị</button>
        {account && <button onClick={() => navigate("personalized")} aria-current={view === "personalized" ? "page" : undefined} disabled={placing}>Gợi ý tài khoản</button>}
        <button onClick={() => { setReturnToCart(false); navigate("account"); }} aria-current={view === "account" ? "page" : undefined} disabled={placing}>Tài khoản</button>
        <button onClick={() => navigate("cart")} aria-current={view === "cart" ? "page" : undefined}>Giỏ hàng ({itemCount})</button>
        {account?.role === "ADMIN" && <button onClick={() => navigate("admin-orders")} aria-current={view === "admin-orders" ? "page" : undefined}>Quản trị đơn</button>}
        {account?.role === "ADMIN" && <button onClick={() => navigate("admin-products")} aria-current={view === "admin-products" ? "page" : undefined}>Quản trị sản phẩm</button>}
        {account?.role === "ADMIN" && <button onClick={() => navigate("admin-accounts")} aria-current={view === "admin-accounts" ? "page" : undefined}>Quản trị tài khoản</button>}
      </nav>
    </div></header>
    <main className="store-frame store-main">
      {view === "catalog" ? <>
        <section className="store-intro">
          <h1>Thiết bị nhiếp ảnh</h1>
          <p>Xem danh mục bán hàng demo hoặc khám phá gợi ý theo hồ sơ đã có trong dữ liệu nghiên cứu.</p>
          <button className="store-primary" onClick={() => navigate("advice")}>Mở tư vấn cá nhân hóa</button>
        </section>
        <section aria-label="Danh mục sản phẩm">
          <div className="store-filters">
            <label>Tìm thiết bị<input type="search" value={query} onChange={(event) => setQuery(event.target.value)} placeholder="Tên sản phẩm, ngàm hoặc SKU" /></label>
            <label>Loại sản phẩm<select value={category} onChange={(event) => setCategory(event.target.value)}><option value="">Tất cả</option>
              {Array.from(new Set(catalog.map((item) => item.category))).map((value) => <option key={value}>{value}</option>)}
            </select></label>
          </div>
          {catalogLoading && <p role="status">Đang tải danh mục…</p>}
          {catalogError && <p role="alert">Chưa tải được danh mục. <button onClick={() => setCatalogVersion((version) => version + 1)}>Thử lại</button></p>}
          {!catalogLoading && !catalogError && matching.length === 0 && <p>Không có sản phẩm phù hợp.</p>}
          <div className="store-grid">{matching.map((item) => <article className="store-card" key={item.id}>
            {item.image_url && <img src={item.image_url} alt={item.name} />}
            <small>{item.category} · {item.brand} · {item.mount}</small>
            <h2>{item.name}</h2><p>{item.description}</p>
            <div className="store-card-actions"><div><strong>{currency.format(item.price)}</strong><small>{item.stock ? `Còn ${item.stock}` : "Hết hàng"}</small></div>
              <button className="store-primary" disabled={!item.stock} onClick={() => addToCart(item)}>Thêm vào giỏ <span className="store-visually-hidden">{item.name}</span></button>
            </div>
          </article>)}</div>
        </section>
      </> : view === "personalized" ? (account ? <StorePersonalized onCatalog={() => navigate("catalog")} onAdd={addToCart} /> : renderAccount())
        : view === "account" ? renderAccount() : view.startsWith("admin-") ? renderAdmin() : <>
        <h1>Giỏ hàng</h1>
        {receipt && <section className="store-panel" role="status"><h2>Đã đặt hàng demo</h2>
          <p>Mã đơn <strong>{receipt.order_id}</strong></p><p>{currency.format(receipt.total)} · Thanh toán khi nhận hàng (demo)</p>
        </section>}
        {!cartRows.length && !receipt && <p>Giỏ hàng chưa có thiết bị.</p>}
        {catalogLoading && cartRows.length > 0 && <p role="status">Đang kiểm tra tồn kho…</p>}
        {catalogError && cartRows.length > 0 && <p role="alert">Chưa kiểm tra được tồn kho. <button onClick={() => setCatalogVersion((version) => version + 1)}>Thử lại</button></p>}
        {cartRows.length > 0 && <div className="store-cart-layout">
          <div className="store-panel">{cartRows.map(({ product, line }) => <div className="store-cart-line" key={line.product_id}>
            <div><h2>{product?.name ?? `Sản phẩm #${line.product_id}`}</h2>
              {product && <p>{currency.format(product.price)} · Còn {product.stock}</p>}
              {!catalogLoading && !catalogError && (!product || line.quantity > product.stock) && <p role="alert">Cập nhật số lượng trước khi đặt hàng.</p>}
            </div>
            <div className="store-quantity">
              <button type="button" aria-label={`Giảm số lượng ${product?.name ?? line.product_id}`} disabled={placing || line.quantity < 2} onClick={() => setQuantity(line.product_id, line.quantity - 1)}>−</button>
              <output aria-label="Số lượng">{line.quantity}</output>
              <button type="button" aria-label={`Tăng số lượng ${product?.name ?? line.product_id}`} disabled={placing || line.quantity >= Math.min(product?.stock ?? 0, 10)} onClick={() => setQuantity(line.product_id, line.quantity + 1)}>+</button>
              <button type="button" disabled={placing} onClick={() => setQuantity(line.product_id, 0)}>Xóa</button>
            </div>
          </div>)}</div>
          {!account ? <section className="store-panel"><h2>Đăng nhập để đặt hàng</h2>
            <button className="store-primary" onClick={() => { setReturnToCart(true); navigate("account"); }}>Đăng nhập hoặc đăng ký</button>
          </section> : <form className="store-panel store-checkout" onSubmit={submit}>
            <h2>Đặt hàng demo</h2><p>Tạm tính <strong>{currency.format(estimatedTotal)}</strong></p>
            <label>Tên người nhận<input required maxLength={120} value={buyerName} onChange={(event) => setBuyerName(event.target.value)} disabled={placing} /></label>
            <label>Địa chỉ giao hàng<textarea required maxLength={300} value={address} onChange={(event) => setAddress(event.target.value)} disabled={placing} /></label>
            <p>Thanh toán khi nhận hàng (demo). Dùng thông tin giả lập.</p>
            {orderError && <p role="alert">{orderError}</p>}
            <button className="store-primary" type="submit" disabled={!canCheckout || placing || !buyerName.trim() || !address.trim()}>{placing ? "Đang đặt hàng…" : "Xác nhận đặt hàng"}</button>
          </form>}
        </div>}
      </>}
    </main>
  </div>;
}
