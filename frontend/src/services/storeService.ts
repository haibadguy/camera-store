export type CatalogItem = {
  id: number;
  sku: string;
  asin: string | null;
  brand: string;
  mount: string;
  name: string;
  category: string;
  description: string;
  image_url: string;
  price: number;
  stock: number;
};

export type OrderLine = { product_id: number; quantity: number };

export type Receipt = { order_id: string; total: number; payment_method: "COD_DEMO" };

export type StoreAccount = { id: number; email: string; display_name: string; role: "CUSTOMER" | "ADMIN" };
export type OrderStatus = "PENDING" | "CONFIRMED" | "SHIPPED" | "DELIVERED" | "CANCELLED";
export type OrderSummary = { id: string; status: OrderStatus; total: number; created_at: string };
export type AdminOrder = OrderSummary & { buyer_name: string; delivery_address: string };
export type CatalogDefinition = { name: string; brand: string; category: string; mount: string; description: string;
  price: number; stock: number; active: boolean };
export type AdminProduct = { id: number; sku: string; asin: string | null; version: number; definition: CatalogDefinition };
export type OrderDetail = {
  order: OrderSummary;
  items: { sku: string; name: string; quantity: number; unit_price: number }[];
};

export type StoreRecommendationResult = {
  source: "NO_RESEARCH_PROFILE" | "MODEL" | "MODEL_COMPATIBLE_TOP_K";
  contract_version: string | null;
  seed: number | null;
  requested_k: number;
  returned_k: number;
  bodies: { item_id: number; title: string }[];
  items: { rank: number; product_id: number; sku: string; name: string; price: number; stock: number;
    compatibility_verified: boolean; explanation: string | null }[];
};

export class StoreError extends Error {
  constructor(readonly status: number, message: string) { super(message); }
}

const STORE_API = `${(import.meta.env.VITE_API_URL ?? "http://localhost:8080/api").replace(/\/$/, "")}/store`;

async function request<T>(path: string, init?: RequestInit): Promise<T> {
  const response = await fetch(`${STORE_API}${path}`, { ...init, credentials: "include" });
  const body = await response.json();
  if (!response.ok) {
    throw new StoreError(response.status, body?.error?.message ?? "Cửa hàng chưa xử lý được yêu cầu. Vui lòng thử lại.");
  }
  return body.result as T;
}

export function fetchStoreCatalog(signal?: AbortSignal) {
  return request<CatalogItem[]>("/catalog", { signal });
}

async function write<T>(path: string, payload?: object, method = "POST") {
  const csrf = await request<{ header_name: string; token: string }>("/session/csrf", { signal: AbortSignal.timeout(8_000) });
  return request<T>(path, {
    method,
    headers: { "Content-Type": "application/json", [csrf.header_name]: csrf.token },
    signal: AbortSignal.timeout(12_000),
    body: payload ? JSON.stringify(payload) : undefined,
  });
}

export function currentStoreAccount(signal?: AbortSignal) {
  return request<StoreAccount | null>("/session", { signal });
}

export function registerStoreAccount(email: string, displayName: string, password: string) {
  return write<StoreAccount>("/accounts", { email, display_name: displayName, password });
}

export function signInStoreAccount(email: string, password: string) {
  return write<StoreAccount>("/session", { email, password });
}

export function signOutStoreAccount() { return write<boolean>("/session/logout"); }

export function renameStoreAccount(displayName: string) {
  return write<StoreAccount>("/account", { display_name: displayName }, "PATCH");
}

export function fetchAdminAccounts(signal?: AbortSignal) {
  return request<StoreAccount[]>("/admin/accounts", { signal });
}

export function fetchStoreOrders(signal?: AbortSignal) {
  return request<OrderSummary[]>("/orders", { signal });
}

export function fetchStoreRecommendations(bodyId: string, signal?: AbortSignal) {
  const params = new URLSearchParams({ k: "10" });
  if (bodyId) params.set("body_id", bodyId);
  return request<StoreRecommendationResult>(`/recommendations?${params}`, { signal });
}

export async function recordStoreBehavior(productId: number, type: "VIEW" | "ADD_TO_CART") {
  try {
    await write<boolean>("/behaviors", { event_id: crypto.randomUUID(), product_id: productId, type });
  } catch {
    // Việc ghi nhận hành vi tách khỏi thao tác mua hàng.
  }
}

export function fetchStoreOrder(id: string, signal?: AbortSignal) {
  return request<OrderDetail>(`/orders/${encodeURIComponent(id)}`, { signal });
}

export function fetchAdminOrders(signal?: AbortSignal) {
  return request<AdminOrder[]>("/admin/orders", { signal });
}

export function fetchAdminProducts(signal?: AbortSignal) {
  return request<AdminProduct[]>("/admin/products", { signal });
}

export function createAdminProduct(sku: string, definition: CatalogDefinition) {
  return write<AdminProduct>("/admin/products", { sku, definition });
}

export function updateAdminProduct(product: AdminProduct, definition: CatalogDefinition) {
  return write<AdminProduct>(`/admin/products/${product.id}`, { version: product.version, definition }, "PATCH");
}

export function updateStoreOrderStatus(id: string, status: OrderStatus) {
  return write<{ id: string; status: OrderStatus }>(`/admin/orders/${encodeURIComponent(id)}`, { status }, "PATCH");
}

export function placeStoreOrder(requestId: string, buyerName: string, address: string, items: OrderLine[]) {
  return write<Receipt>("/orders", { request_id: requestId, buyer_name: buyerName, delivery_address: address, items });
}
