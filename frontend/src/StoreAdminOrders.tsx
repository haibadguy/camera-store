import { useEffect, useState } from "react";
import { AdminOrder, fetchAdminOrders, OrderStatus, updateStoreOrderStatus } from "./services/storeService";

export const orderStatusLabel: Record<OrderStatus, string> = {
  PENDING: "Chờ xác nhận", CONFIRMED: "Đã xác nhận", SHIPPED: "Đang giao", DELIVERED: "Đã giao", CANCELLED: "Đã hủy",
};
const transitions: Record<OrderStatus, OrderStatus[]> = {
  PENDING: ["CONFIRMED", "CANCELLED"], CONFIRMED: ["SHIPPED", "CANCELLED"], SHIPPED: ["DELIVERED"],
  DELIVERED: [], CANCELLED: [],
};
const actions: Partial<Record<OrderStatus, string>> = {
  CONFIRMED: "Xác nhận đơn", SHIPPED: "Chuyển giao hàng", DELIVERED: "Đánh dấu đã giao", CANCELLED: "Hủy đơn",
};
const money = new Intl.NumberFormat("vi-VN", { style: "currency", currency: "VND" });

export default function StoreAdminOrders() {
  const [orders, setOrders] = useState<AdminOrder[]>();
  const [filter, setFilter] = useState<OrderStatus | "">("");
  const [error, setError] = useState("");
  const [pending, setPending] = useState<string>();

  useEffect(() => {
    const controller = new AbortController();
    fetchAdminOrders(controller.signal).then(setOrders).catch((failure: Error) => {
      if (!controller.signal.aborted) setError(failure instanceof TypeError ? "Chưa kết nối được với cửa hàng." : failure.message);
    });
    return () => controller.abort();
  }, []);

  async function update(id: string, status: OrderStatus) {
    setPending(id);
    setError("");
    try {
      const result = await updateStoreOrderStatus(id, status);
      setOrders((current) => current?.map((order) => order.id === result.id ? { ...order, status: result.status } : order));
    } catch (failure) {
      setError(failure instanceof Error && !(failure instanceof TypeError) ? failure.message : "Chưa kết nối được với cửa hàng.");
    } finally {
      setPending(undefined);
    }
  }

  const visible = orders?.filter((order) => !filter || order.status === filter);
  return <>
    <h1>Quản trị đơn hàng</h1>
    <label className="store-admin-filter">Trạng thái<select value={filter} onChange={(event) => setFilter(event.target.value as OrderStatus | "")}>
      <option value="">Tất cả</option>{Object.entries(orderStatusLabel).map(([status, label]) => <option key={status} value={status}>{label}</option>)}
    </select></label>
    {error && <p role="alert">{error}</p>}
    {!orders && !error && <p role="status">Đang tải đơn hàng…</p>}
    {visible?.length === 0 && <p>Chưa có đơn hàng trong trạng thái này.</p>}
    <div className="store-history">{visible?.map((order) => <article className="store-panel store-admin-order" key={order.id}>
      <h2>{order.buyer_name}</h2><p>{order.id}</p><p>{order.delivery_address}</p>
      <p>{orderStatusLabel[order.status]} · {money.format(order.total)}</p>
      <div className="store-admin-actions">{transitions[order.status].map((status) => <button key={status} className="store-secondary" disabled={pending !== undefined} onClick={() => void update(order.id, status)}>{actions[status]}</button>)}</div>
    </article>)}</div>
  </>;
}
