import { FormEvent, useEffect, useState } from "react";
import { AdminProduct, CatalogDefinition, createAdminProduct, fetchAdminProducts, updateAdminProduct } from "./services/storeService";

const fresh: CatalogDefinition = { name: "", brand: "", category: "", mount: "", description: "", price: 0, stock: 0, active: true };
const fields = [
  ["name", "Tên sản phẩm", 160], ["brand", "Thương hiệu", 80], ["category", "Danh mục", 80], ["mount", "Ngàm", 80],
] as const;

export default function StoreAdminProducts() {
  const [products, setProducts] = useState<AdminProduct[]>([]);
  const [loaded, setLoaded] = useState(false);
  const [query, setQuery] = useState("");
  const [record, setRecord] = useState<AdminProduct>();
  const [sku, setSku] = useState("");
  const [definition, setDefinition] = useState<CatalogDefinition>(fresh);
  const [making, setMaking] = useState(false);
  const [saving, setSaving] = useState(false);
  const [error, setError] = useState("");
  const [message, setMessage] = useState("");

  useEffect(() => {
    const controller = new AbortController();
    fetchAdminProducts(controller.signal).then((items) => {
      setProducts(items);
      setLoaded(true);
    }).catch(() => { if (!controller.signal.aborted) setError("Chưa tải được danh mục quản trị."); });
    return () => controller.abort();
  }, []);

  function edit(product?: AdminProduct) {
    setMaking(true);
    setRecord(product);
    setSku(product?.sku ?? "");
    setDefinition(product?.definition ?? fresh);
    setError("");
    setMessage("");
  }

  async function save(event: FormEvent) {
    event.preventDefault();
    setSaving(true);
    setError("");
    setMessage("");
    try {
      const result = record ? await updateAdminProduct(record, definition) : await createAdminProduct(sku, definition);
      setProducts((current) => record ? current.map((item) => item.id === result.id ? result : item) : [...current, result]);
      setRecord(result);
      setDefinition(result.definition);
      setMessage("Đã lưu sản phẩm.");
    } catch (failure) {
      setError(failure instanceof Error && !(failure instanceof TypeError) ? failure.message : "Chưa lưu được sản phẩm.");
    } finally {
      setSaving(false);
    }
  }

  const visible = products.filter((item) => `${item.sku} ${item.definition.name} ${item.definition.brand} ${item.definition.category}`
    .toLocaleLowerCase("vi").includes(query.trim().toLocaleLowerCase("vi")));
  return <>
    <h1>Quản trị sản phẩm</h1>
    <div className="store-cart-layout">
      <section className="store-panel">
        <button className="store-primary" disabled={saving} onClick={() => edit()}>Thêm sản phẩm</button>
        <label>Tìm trong danh mục<input type="search" value={query} onChange={(event) => setQuery(event.target.value)} /></label>
        {!loaded && !error && <p role="status">Đang tải sản phẩm…</p>}
        {loaded && visible.length === 0 && <p>Không có sản phẩm phù hợp.</p>}
        {visible.map((item) => <article className="store-order" key={item.sku}>
          <h2>{item.definition.name}</h2><p>{item.sku} · {item.definition.active ? "Đang bán" : "Ngừng bán"}</p>
          <button className="store-secondary" disabled={saving} onClick={() => edit(item)}>Sửa {item.sku}</button>
        </article>)}
      </section>
      {making && <form className="store-panel" onSubmit={save}>
        <h2>{record ? "Sửa sản phẩm" : "Sản phẩm mới"}</h2>
        <label>SKU<input required pattern="[A-Z0-9][A-Z0-9\-]{0,39}" disabled={Boolean(record) || saving} value={sku} onChange={(event) => setSku(event.target.value.toUpperCase())} /></label>
        {record?.asin && <p>ASIN nghiên cứu {record.asin}</p>}
        {fields.map(([key, label, length]) => <label key={key}>{label}<input required disabled={saving} maxLength={length} value={definition[key]} onChange={(event) => setDefinition({ ...definition, [key]: event.target.value })} /></label>)}
        <label>Mô tả<textarea required disabled={saving} maxLength={2000} value={definition.description} onChange={(event) => setDefinition({ ...definition, description: event.target.value })} /></label>
        <label>Giá VND<input type="number" min={0} max={9999999999} required disabled={saving} value={definition.price} onChange={(event) => setDefinition({ ...definition, price: event.target.valueAsNumber })} /></label>
        <label>Tồn kho<input type="number" min={0} required disabled={saving} value={definition.stock} onChange={(event) => setDefinition({ ...definition, stock: event.target.valueAsNumber })} /></label>
        <label className="store-inline-check"><input type="checkbox" disabled={saving} checked={definition.active} onChange={(event) => setDefinition({ ...definition, active: event.target.checked })} /> Đang bán</label>
        <button className="store-primary" type="submit" disabled={saving}>{saving ? "Đang lưu…" : "Lưu sản phẩm"}</button>
        {message && <p role="status">{message}</p>}
      </form>}
    </div>
    {error && <p role="alert">{error}</p>}
  </>;
}
