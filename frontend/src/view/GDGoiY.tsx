import { useCallback, useEffect, useState } from "react";
import BangTuongThich from "../chung/BangTuongThich";
import ThanMayTuongThich from "../chung/ThanMayTuongThich";
import AnhSanPham from "../chung/AnhSanPham";
import HopBaoLoi from "../chung/HopBaoLoi";
import KhungTrang from "../chung/KhungTrang";
import { moManHinh } from "../chung/dieuHuong";
import { nhanThanMay, tenKho, tenNgam, tenNgan } from "../chung/dinhDang";
import { cauBaoLoi } from "../services/api";
import type { KetQuaTuVan, ThanhVien } from "../services/kieu";
import { layKetQuaTuVan } from "../services/tuVanService";
import GDChiTietSanPham from "./GDChiTietSanPham";

/** Số gợi ý mỗi lần tư vấn (UC2: 10 sản phẩm). */
const SO_GOI_Y = 10;

/**
 * Xem sản phẩm được tư vấn (UC2). Thành phần: outThanMay, outSoOngBiAn, outsubDanhSachGoiY. Thuộc tính ẩn: thanhVien.
 * Câu giải thích hiện nguyên văn như Recommendation Service trả về.
 */
export default function GDGoiY({ thanhVien }: { thanhVien: ThanhVien }) {
  const [ketQua, setKetQua] = useState<KetQuaTuVan | null>(null);
  const [loi, setLoi] = useState<string | null>(null);

  const tai = useCallback(() => {
    setLoi(null);
    setKetQua(null);
    layKetQuaTuVan(thanhVien.id, SO_GOI_Y).then(setKetQua, (err) => setLoi(cauBaoLoi(err)));
  }, [thanhVien.id]);

  useEffect(tai, [tai]);

  return (
    <KhungTrang tieuDe="Gợi ý dành cho bạn" thanhVien={thanhVien} muc="tu-van">
      {!ketQua && !loi && <p role="status">Đang lấy kết quả tư vấn...</p>}
      {loi && <HopBaoLoi noiDung={loi} thuLai={tai} />}
      {ketQua && (
        <>
          <ThanMayVaSoOngBiAn ketQua={ketQua} />
          <h2 className="tieu-de-goi-y">{ketQua.items.length} sản phẩm được gợi ý dựa trên lịch sử đánh giá</h2>
          <ol className="danh-sach-goi-y" data-tp="outsubDanhSachGoiY">
            {ketQua.items.map((g) => (
              <li key={g.item_id} className="the goi-y">
                <div className="hang">{String(g.rank).padStart(2, "0")}</div>
                <div className="anh-goi-y">
                  <AnhSanPham id={g.item_id} />
                  <span className="ma-sp"><i className={g.type === "phu_kien" ? "fa fa-briefcase" : g.type === "ong" ? "fa fa-dot-circle-o" : "fa fa-camera"} aria-hidden="true" />Mã {g.item_id}</span>
                </div>
                <div className="goi-y-noi-dung">
                  <span className="nhan">{g.type_label}</span>
                  <h3 title={g.title}>{tenNgan(g.title)}</h3>
                  <ThanMayTuongThich goiY={g} danhSachThan={ketQua.bodies} />
                  {g.explanation && (
                    <div className="giai-thich-goi-y">
                      <strong>Giải thích về độ tương thích</strong>
                      <blockquote className="cau-giai-thich">
                        {g.explanation.text}
                        {!g.explanation.verified && <span className="ghi-chu"> (câu chưa qua bước kiểm)</span>}
                      </blockquote>
                    </div>
                  )}
                </div>
                <button type="button" className="nut-phu"
                  onClick={() => moManHinh(
                    <GDChiTietSanPham thanhVien={thanhVien} sanPham={{ id: g.item_id, ten: g.title }}
                      goiY={g} danhSachThan={ketQua.bodies} />
                  )}>
                  Xem chi tiết <i className="fa fa-angle-right" aria-hidden="true" />
                </button>
              </li>
            ))}
          </ol>
        </>
      )}
    </KhungTrang>
  );
}

/** outThanMay và outSoOngBiAn: các thân dịch vụ dùng cho mặt nạ QĐ 4-9 và số ống kính bị ẩn. */
function ThanMayVaSoOngBiAn({ ketQua }: { ketQua: KetQuaTuVan }) {
  const than = ketQua.bodies;
  const ngoaiBang = than.filter((t) => !t.in_matrix);
  const soAn = ketQua.mask.n_lenses_blocked;
  const soGo = ketQua.mask.n_blocked_in_topk_before_mask;
  return (
    <section className="the than-loc tu-van-loc">
      <h2>Thân máy trong lịch sử đánh giá ({than.length})</h2>
      {than.length === 0 ? (
        <p data-tp="outThanMay">Lịch sử đánh giá của bạn chưa có thân máy nào.</p>
      ) : (
        <ul className="danh-sach-than" data-tp="outThanMay">
          {than.map((t) => (
            <li key={t.item_id}>
              <AnhSanPham id={t.item_id} />
              <strong title={t.title}>{nhanThanMay(t.title)}</strong>
              <span className="thong-so">
                Mã {t.item_id} · Ngàm {tenNgam(t.mount)}
                {tenKho(t.khung) && `, ${tenKho(t.khung)}`}
                {t.in_matrix ? "" : " · chưa có trong bảng tương thích"}
              </span>
            </li>
          ))}
        </ul>
      )}
      <div className="so-ong-bi-an">
        <p data-tp="outSoOngBiAn">
          <i className="fa fa-filter" aria-hidden="true" />
          {soAn > 0 && <>Đã loại <strong>{soAn}</strong> ống kính khỏi danh mục xét gợi ý.</>}
          {soAn === 0 && than.length === 0 && <>Chưa lọc ống kính vì chưa có đánh giá thân máy.</>}
          {soAn === 0 && ngoaiBang.length > 0 && (
            <>
              Chưa lọc ống kính vì {ngoaiBang.map((t) => t.title).join(", ")} chưa có trong bảng tương thích.
            </>
          )}
          {soAn === 0 && than.length > 0 && ngoaiBang.length === 0 && <>Không có ống kính nào phải ẩn.</>}
        </p>
        <p className="ghi-chu">
          {soAn > 0
            ? "Chỉ loại ống kính khi đã xác định tất cả thân máy trên đều không lắp trực tiếp được."
            : "Bộ lọc tương thích chỉ áp dụng cho ống kính."}
        </p>
        <p className="tac-dong-loc">
          {soGo > 0
            ? `${soGo} ống kính trong Top ${ketQua.k} ban đầu đã được thay thế.`
            : `Bộ lọc không làm thay đổi Top ${ketQua.k}.`}
        </p>
      </div>
      {ketQua.mask.blocked_in_topk_before_mask.map((ong) => (
        <OngBiLoai key={ong.item_id} ong={ong} than={than} />
      ))}
    </section>
  );
}

function OngBiLoai({ ong, than }: {
  ong: KetQuaTuVan["mask"]["blocked_in_topk_before_mask"][number];
  than: KetQuaTuVan["bodies"];
}) {
  const [daMo, setDaMo] = useState(false);
  return (
    <details className="ong-bi-loai" onToggle={(e) => { if (e.currentTarget.open) setDaMo(true); }}>
      <summary>Xem lý do loại {ong.title} (mã {ong.item_id})</summary>
      {daMo && <BangTuongThich than={than} maOng={ong.item_id} />}
    </details>
  );
}
