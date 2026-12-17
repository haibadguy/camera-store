import { nhanThanMay } from "./dinhDang";
import type { GoiY, ThanMayDungDeLoc } from "../services/kieu";

type Props = { goiY: GoiY; danhSachThan: ThanMayDungDeLoc[] };

export default function ThanMayTuongThich({ goiY, danhSachThan }: Props) {
  if (goiY.type !== "ong" || danhSachThan.length === 0) return null;

  // candidate_bodies liệt kê các thân lắp trực tiếp. b_star chỉ là thân dùng trong câu giải thích.
  const maThan = goiY.explanation?.verified ? goiY.explanation.candidate_bodies : undefined;
  const lapDuoc = danhSachThan.filter((t) => t.in_matrix && maThan?.includes(t.item_id));
  if (!lapDuoc.length) {
    return <p className="than-tuong-thich ghi-chu">Chưa xác nhận được thân máy nào lắp trực tiếp với ống kính này.</p>;
  }

  const nhan = danhSachThan.map((t) => nhanThanMay(t.title));
  return (
    <div className="than-tuong-thich">
      <span>Lắp trực tiếp với</span>
      <div className="ten-than-may">
        {lapDuoc.map((t) => {
          const ten = nhanThanMay(t.title);
          const trungTen = nhan.indexOf(ten) !== nhan.lastIndexOf(ten);
          return (
            <span key={t.item_id} data-body-id={t.item_id} title={t.title}>
              <i className="fa fa-check" aria-hidden="true" /> {trungTen ? t.title : ten}
            </span>
          );
        })}
      </div>
    </div>
  );
}
