import { useEffect, useState } from "react";
import { cauBaoLoi, LoiApi } from "../services/api";
import type { ThanMayDungDeLoc, TuongThich } from "../services/kieu";
import { kiemTra } from "../services/tuongThichService";
import { NGHIA_MUC, nhanThanMay } from "./dinhDang";
import HopBaoLoi from "./HopBaoLoi";

type Props = { than: ThanMayDungDeLoc[]; maOng: number; trongBang?: boolean };

export default function BangTuongThich({ than, maOng, trongBang = true }: Props) {
  return (
    <table className="bang-cap" data-lens-id={maOng}>
      <caption>Tương thích theo từng thân máy</caption>
      <tbody>
        {than.map((t) => (
          <tr key={t.item_id} data-than={t.item_id}>
            <th scope="row" title={t.title}>{nhanThanMay(t.title)} <small>Mã {t.item_id}</small></th>
            <td>{trongBang && t.in_matrix
              ? <KetQuaCap key={maOng} maThan={t.item_id} maOng={maOng} />
              : <span className="ghi-chu">Chưa có trong bảng tương thích</span>}
            </td>
          </tr>
        ))}
      </tbody>
    </table>
  );
}

// Tra từng cặp khi xem chi tiết hoặc mở lý do loại. Lỗi một cặp không ảnh hưởng các dòng khác.
function KetQuaCap({ maThan, maOng }: { maThan: number; maOng: number }) {
  const [cap, setCap] = useState<TuongThich | null>(null);
  const [loi, setLoi] = useState<Error>();
  const [lan, setLan] = useState(0);
  useEffect(() => {
    let huy = false;
    async function tai() {
      try {
        const kq = await kiemTra(maThan, maOng);
        if (!huy) setCap(kq);
      } catch (err) {
        if (!huy) setLoi(err instanceof Error ? err : new Error());
      }
    }
    queueMicrotask(() => { if (!huy) void tai(); });
    return () => { huy = true; };
  }, [maThan, maOng, lan]);

  if (loi instanceof LoiApi && loi.ma === "PAIR_NOT_IN_MATRIX") {
    return <span className="ghi-chu">Chưa có trong bảng tương thích</span>;
  }
  if (loi) return <HopBaoLoi noiDung={cauBaoLoi(loi)} thuLai={() => { setLoi(undefined); setLan(lan + 1); }} />;
  if (!cap) return <span role="status">Đang kiểm tra…</span>;
  const muc = NGHIA_MUC[cap.muc];
  return (
    <details className="muc-cap" data-muc={cap.muc}>
      <summary>{muc?.nghia ?? "Chưa xác định mức tương thích"}</summary>
      <div className="ghi-chu">Mã mức <code>{cap.muc}</code></div>
      <div className="ghi-chu">Luật áp dụng <code>{cap.ma_luat ?? "mặc định"}</code></div>
    </details>
  );
}
