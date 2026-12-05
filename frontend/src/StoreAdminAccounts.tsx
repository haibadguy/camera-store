import { useEffect, useState } from "react";
import { fetchAdminAccounts, StoreAccount } from "./services/storeService";

export default function StoreAdminAccounts() {
  const [accounts, setAccounts] = useState<StoreAccount[]>();
  const [error, setError] = useState(false);

  useEffect(() => {
    const controller = new AbortController();
    fetchAdminAccounts(controller.signal).then(setAccounts).catch(() => { if (!controller.signal.aborted) setError(true); });
    return () => controller.abort();
  }, []);

  return <>
    <h1>Tài khoản cửa hàng</h1>
    {error && <p role="alert">Chưa tải được tài khoản. Vui lòng kiểm tra phiên quản trị.</p>}
    {!error && !accounts && <p role="status">Đang tải tài khoản…</p>}
    {accounts?.length === 0 && <p>Chưa có tài khoản.</p>}
    {accounts && <section className="store-panel">{accounts.map((account) => <article className="store-order" key={account.id}>
      <h2>{account.display_name}</h2><p>{account.email}</p><p>{account.role === "ADMIN" ? "Quản trị" : "Khách hàng"}</p>
    </article>)}</section>}
  </>;
}
