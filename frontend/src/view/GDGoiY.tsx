import { useCallback, useEffect, useState } from "react";
import HopBaoLoi from "../chung/HopBaoLoi";
import KhungTrang from "../chung/KhungTrang";
import { moManHinh } from "../chung/dieuHuong";
import { tenKho, tenNgam } from "../chung/dinhDang";
import { cauBaoLoi } from "../services/api";
import type { GoiY, KetQuaTuVan, SanPham, ThanhVien } from "../services/kieu";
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
    <KhungTrang tieuDe="Sản phẩm được tư vấn" tenDangNhap={thanhVien.ten_dang_nhap}>
      {!ketQua && !loi && <p role="status">Đang lấy kết quả tư vấn...</p>}
      {loi && <HopBaoLoi noiDung={loi} thuLai={tai} />}
      {ketQua && (
        <>
          <ThanMayVaSoOngBiAn ketQua={ketQua} />
          <h2>{ketQua.items.length} sản phẩm được tư vấn</h2>
          <ol className="danh-sach-goi-y" data-tp="outsubDanhSachGoiY">
            {ketQua.items.map((g) => (
              <li key={g.item_id} className="the goi-y">
                <div className="hang">{g.rank}</div>
                <div className="goi-y-noi-dung">
                  <span className="nhan">{g.type_label}</span>
                  <h3>{g.title}</h3>
                  {g.explanation && (
                    <blockquote className="cau-giai-thich">
                      {g.explanation.text}
                      {!g.explanation.verified && <span className="ghi-chu"> (câu chưa qua bước kiểm)</span>}
                    </blockquote>
                  )}
                  <button type="button" className="nut-phu"
                    onClick={() => moManHinh(<GDChiTietSanPham thanhVien={thanhVien} sanPham={sanPhamCuaGoiY(g)} goiY={g} />)}>
                    Xem chi tiết
                  </button>
                </div>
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
    <section className="the">
      <h2>Thân máy của bạn</h2>
      {than.length === 0 ? (
        <p data-tp="outThanMay">Lịch sử đánh giá của bạn chưa có thân máy nào.</p>
      ) : (
        <ul className="danh-sach-than" data-tp="outThanMay">
          {than.map((t) => (
            <li key={t.item_id}>
              <strong>{t.title}</strong>
              <span className="thong-so">
                ngàm {tenNgam(t.mount)}
                {tenKho(t.khung) && `, ${tenKho(t.khung)}`}
                {t.in_matrix ? "" : " · chưa có trong bảng tương thích"}
              </span>
            </li>
          ))}
        </ul>
      )}
      <p className="so-ong-bi-an" data-tp="outSoOngBiAn">
        {soAn > 0 && <>Đã ẩn <strong>{soAn}</strong> ống kính không lắp được trên máy của bạn.</>}
        {soAn === 0 && than.length === 0 && <>Chưa ẩn ống kính nào vì bạn chưa có thân máy.</>}
        {soAn === 0 && ngoaiBang.length > 0 && (
          <>
            Chưa ẩn ống kính nào: máy {ngoaiBang.map((t) => t.title).join(", ")} chưa có trong bảng tương thích nên hệ
            thống không chắc ống kính nào không lắp được.
          </>
        )}
        {soAn === 0 && than.length > 0 && ngoaiBang.length === 0 && <>Không có ống kính nào phải ẩn.</>}
      </p>
      {soGo > 0 && (
        <p className="ghi-chu">
          {soGo} ống kính bị ẩn vốn nằm trong {ketQua.k} gợi ý đầu và đã được thay bằng sản phẩm khác.
        </p>
      )}
    </section>
  );
}

/** Sản phẩm của một gợi ý, dạng thực thể SanPham (chi tiết đầy đủ do GDChiTietSanPham lấy lại từ CSDL). */
function sanPhamCuaGoiY(g: GoiY): SanPham {
  return {
    id: g.item_id, asin: g.asin, ten: g.title, loai: g.type, ngam: null, kho_cam_bien: null, nguon_ngam: null,
    danh_muc: "", trong_ma_tran: false,
  };
}
