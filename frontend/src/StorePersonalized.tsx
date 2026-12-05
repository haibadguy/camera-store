import { useEffect, useState } from "react";
import { formatCameraName, formatExplanation } from "./RecommendationDemo";
import { fetchStoreRecommendations, recordStoreBehavior, StoreRecommendationResult } from "./services/storeService";

const money = new Intl.NumberFormat("vi-VN", { style: "currency", currency: "VND" });

export default function StorePersonalized({ onCatalog, onAdd }: {
  onCatalog: () => void;
  onAdd: (product: { id: number; stock: number }) => void;
}) {
  const [body, setBody] = useState("");
  const [version, setVersion] = useState(0);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(false);
  const [data, setData] = useState<StoreRecommendationResult>();

  useEffect(() => {
    const controller = new AbortController();
    setLoading(true);
    setError(false);
    fetchStoreRecommendations(body, controller.signal).then((result) => {
      setData(result);
      setLoading(false);
    }).catch(() => {
      if (controller.signal.aborted) return;
      setError(true);
      setLoading(false);
    });
    return () => controller.abort();
  }, [body, version]);

  return <>
    <h1>Gợi ý của tài khoản</h1>
    {data?.bodies.length ? <label className="store-admin-filter">Kiểm tra theo thân máy<select value={body} onChange={(event) => setBody(event.target.value)}>
      <option value="">Tất cả gợi ý cá nhân hóa</option>
      {data.bodies.map((item) => <option key={item.item_id} value={item.item_id}>{formatCameraName(item.title)}</option>)}
    </select></label> : null}
    {loading && <p role="status">Đang tải gợi ý…</p>}
    {error && <section className="store-panel" role="alert"><p>Chưa tải được gợi ý từ dịch vụ mô hình.</p>
      <button className="store-secondary" onClick={() => setVersion((current) => current + 1)}>Thử lại</button>
      <button className="store-secondary" onClick={onCatalog}>Duyệt danh mục</button>
    </section>}
    {!loading && !error && data?.source === "NO_RESEARCH_PROFILE" && <section className="store-panel">
      <p>Tài khoản này chưa có hồ sơ nghiên cứu liên kết. Bạn có thể tìm thiết bị trong danh mục.</p>
      <button className="store-primary" onClick={onCatalog}>Duyệt danh mục</button>
    </section>}
    {!loading && !error && data && data.source !== "NO_RESEARCH_PROFILE" && <section className="store-personalized-results" aria-label="Gợi ý khả dụng để đặt hàng">
      <p>Hiển thị {data.items.length} trong {data.returned_k} gợi ý từ hồ sơ nghiên cứu. Danh sách giữ thứ hạng của mô hình.</p>
      {data.items.length === 0 && <p>{body ? "Chưa có ống kính khả dụng được xác nhận tương thích trong các gợi ý này." : "Chưa có sản phẩm khả dụng trong các gợi ý này."}</p>}
      <div className="store-grid">{data.items.map((item) => <article key={item.sku} className="store-card">
        <small>Hạng {item.rank} · {item.sku}</small><h2>{item.name}</h2>
        <div>
          {item.compatibility_verified && <p>Đã xác nhận lắp được trên thân đã chọn.</p>}
          {item.explanation && <details onToggle={(event) => { if (event.currentTarget.open) void recordStoreBehavior(item.product_id, "VIEW"); }}>
            <summary>Liên quan tới máy trong hồ sơ</summary><p>{formatExplanation(item.explanation)}</p>
          </details>}
        </div>
        <div className="store-card-actions"><strong>{money.format(item.price)}</strong>
          <button className="store-primary" onClick={() => onAdd({ id: item.product_id, stock: item.stock })}>
            Thêm vào giỏ <span className="store-visually-hidden">{item.name}</span>
          </button>
        </div>
      </article>)}</div>
    </section>}
  </>;
}
