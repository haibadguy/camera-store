import { FormEvent, useEffect, useState } from "react";
import { orderStatusLabel } from "./StoreAdminOrders";
import { fetchStoreOrder, fetchStoreOrders, OrderDetail, OrderSummary, registerStoreAccount, renameStoreAccount, signInStoreAccount,
  signOutStoreAccount, StoreAccount } from "./services/storeService";

const money = new Intl.NumberFormat("vi-VN", { style: "currency", currency: "VND" });

const userError = (error: unknown) => error instanceof Error && !(error instanceof TypeError)
  ? error.message : "Chưa kết nối được với cửa hàng. Vui lòng thử lại.";

export default function StoreAccountPanel({ account, onAccountChange }: {
  account: StoreAccount | null;
  onAccountChange: (account: StoreAccount | null) => void;
}) {
  const [registering, setRegistering] = useState(false);
  const [email, setEmail] = useState("");
  const [displayName, setDisplayName] = useState("");
  const [password, setPassword] = useState("");
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(false);
  const [updatedName, setUpdatedName] = useState<string>();
  const [saved, setSaved] = useState(false);

  async function submit(event: FormEvent) {
    event.preventDefault();
    setLoading(true);
    setError("");
    try {
      if (registering) {
        await registerStoreAccount(email.trim(), displayName.trim(), password);
        setRegistering(false);
      }
      onAccountChange(await signInStoreAccount(email.trim(), password));
      setPassword("");
    } catch (failure) {
      setError(userError(failure));
    } finally {
      setLoading(false);
    }
  }

  async function logout() {
    setLoading(true);
    setError("");
    try {
      await signOutStoreAccount();
      setUpdatedName(undefined);
      setSaved(false);
      onAccountChange(null);
    } catch (failure) {
      setError(userError(failure));
    } finally {
      setLoading(false);
    }
  }

  async function rename(event: FormEvent) {
    event.preventDefault();
    if (!updatedName?.trim()) return;
    setLoading(true);
    setSaved(false);
    setError("");
    try {
      onAccountChange(await renameStoreAccount(updatedName.trim()));
      setUpdatedName(undefined);
      setSaved(true);
    } catch (failure) {
      setError(userError(failure));
    } finally {
      setLoading(false);
    }
  }

  if (account) return <>
    <h1>Tài khoản</h1>
    <section className="store-panel store-account-panel">
      <h2>{account.display_name}</h2><p>{account.email}</p>
      <form className="store-profile-form" onSubmit={rename}>
        <label>Tên hiển thị<input required maxLength={120} value={updatedName ?? account.display_name} onChange={(event) => { setUpdatedName(event.target.value); setSaved(false); }} /></label>
        <button className="store-secondary" type="submit" disabled={loading || !updatedName?.trim() || updatedName.trim() === account.display_name}>Lưu tên</button>
      </form>
      {saved && <p role="status">Đã cập nhật hồ sơ.</p>}
      <button className="store-primary" onClick={() => void logout()} disabled={loading}>Đăng xuất</button>
      {error && <p role="alert">{error}</p>}
    </section>
    <OrderHistory key={account.id} />
  </>;

  const title = registering ? "Đăng ký" : "Đăng nhập";
  return <>
    <h1>{title}</h1>
    <form className="store-panel store-account-panel" onSubmit={submit}>
      {registering && <label>Tên hiển thị<input autoComplete="name" value={displayName} onChange={(event) => setDisplayName(event.target.value)} required maxLength={120} /></label>}
      <label>Email<input type="email" autoComplete="username" required maxLength={254} value={email} onChange={(event) => setEmail(event.target.value)} /></label>
      <label>Mật khẩu<input type="password" autoComplete={registering ? "new-password" : "current-password"} required minLength={registering ? 10 : undefined} maxLength={72} value={password} onChange={(event) => setPassword(event.target.value)} /></label>
      {error && <p role="alert">{error}</p>}
      <button className="store-primary" type="submit" disabled={loading}>{loading ? "Đang xử lý…" : title}</button>
      <button className="store-secondary" type="button" disabled={loading} onClick={() => { setRegistering(!registering); setError(""); setPassword(""); }}>
        {registering ? "Đã có tài khoản? Đăng nhập" : "Tạo tài khoản"}
      </button>
    </form>
  </>;
}

function OrderHistory() {
  const [orders, setOrders] = useState<OrderSummary[]>();
  const [selected, setSelected] = useState<string>();
  const [detail, setDetail] = useState<OrderDetail>();
  const [error, setError] = useState("");

  useEffect(() => {
    const controller = new AbortController();
    fetchStoreOrders(controller.signal).then(setOrders).catch((failure) => {
      if (!controller.signal.aborted) setError(userError(failure));
    });
    return () => controller.abort();
  }, []);

  useEffect(() => {
    if (!selected) return;
    const controller = new AbortController();
    setDetail(undefined);
    setError("");
    fetchStoreOrder(selected, controller.signal).then(setDetail).catch((failure) => {
      if (!controller.signal.aborted) setError(userError(failure));
    });
    return () => controller.abort();
  }, [selected]);

  return <section className="store-panel store-history">
    <h2>Đơn hàng của bạn</h2>
    {error && <p role="alert">{error}</p>}
    {!orders && !error && <p role="status">Đang tải đơn hàng…</p>}
    {orders?.length === 0 && <p>Bạn chưa có đơn hàng.</p>}
    {orders?.map((order) => <article className="store-order" key={order.id}>
      <p><strong>{order.id}</strong></p>
      <p>{orderStatusLabel[order.status]} · {money.format(order.total)}</p>
      <button className="store-secondary" onClick={() => setSelected(selected === order.id ? undefined : order.id)} aria-expanded={selected === order.id}>
        {selected === order.id ? "Ẩn chi tiết" : "Xem chi tiết"} <span className="store-visually-hidden">đơn {order.id}</span>
      </button>
      {selected === order.id && detail?.order.id === order.id && <ul>{detail.items.map((line) => <li key={line.sku}>{line.name} × {line.quantity} · {money.format(line.unit_price)}</li>)}</ul>}
    </article>)}
  </section>;
}
