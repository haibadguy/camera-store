import { useCallback, useEffect, useRef, useState } from "react";
import BangTuongThich from "../chung/BangTuongThich";
import ThanMayTuongThich from "../chung/ThanMayTuongThich";
import AnhSanPham from "../chung/AnhSanPham";
import HopBaoLoi from "../chung/HopBaoLoi";
import KhungTrang from "../chung/KhungTrang";
import { khoangSo, tenKho, tenNgam } from "../chung/dinhDang";
import { cauBaoLoi } from "../services/api";
import type { ChiTietSanPham, GoiY, SanPham, ThanMayDungDeLoc, ThanhVien } from "../services/kieu";
import { layChiTiet } from "../services/sanPhamService";

type Props = {
  /** null khi Khách xem. */
  thanhVien: ThanhVien | null;
  sanPham: Pick<SanPham, "id" | "ten">;
  /** Gợi ý chứa sản phẩm, khi mở từ GDGoiY; null khi mở từ tìm kiếm hay lịch sử. */
  goiY: GoiY | null;
  danhSachThan?: ThanMayDungDeLoc[];
};

/**
 * Xem chi tiết sản phẩm (UC6). Thành phần: outSanPham, outCauGiaiThich, subQuayLai (nút Quay lại của khung trang).
 * Thuộc tính ẩn: thanhVien, sanPham, goiY.
 */
export default function GDChiTietSanPham({ thanhVien, sanPham, goiY, danhSachThan }: Props) {
  const anhLon = useRef<HTMLDialogElement>(null);
  const [chiTiet, setChiTiet] = useState<ChiTietSanPham | null>(null);
  const [loi, setLoi] = useState<string | null>(null);

  const tai = useCallback(() => {
    setLoi(null);
    layChiTiet(sanPham.id).then(setChiTiet, (err) => setLoi(cauBaoLoi(err)));
  }, [sanPham.id]);

  useEffect(tai, [tai]);

  return (
    <KhungTrang tieuDe="Chi tiết sản phẩm" thanhVien={thanhVien}>
      <section className="chi-tiet" data-tp="outSanPham">
        <button type="button" className="anh-chi-tiet" aria-label="Phóng to ảnh sản phẩm"
          onClick={() => anhLon.current?.showModal()}>
          <AnhSanPham id={sanPham.id} />
          <i className="fa fa-search-plus" aria-hidden="true" />
        </button>
        <div className="product-details">
          <span className="ma-sp">Mã sản phẩm {sanPham.id}</span>
          <h2>{sanPham.ten || "(sản phẩm không có tên)"}</h2>
          {goiY && danhSachThan && <ThanMayTuongThich goiY={goiY} danhSachThan={danhSachThan} />}
          {goiY?.explanation && (
            <section className="giai-thich" data-tp="outCauGiaiThich">
              <h2>Câu giải thích (gợi ý hạng {goiY.rank})</h2>
              <blockquote className="cau-giai-thich">{goiY.explanation.text}</blockquote>
              {!goiY.explanation.verified && <p className="ghi-chu">Câu chưa qua bước kiểm.</p>}
            </section>
          )}
          {!chiTiet && !loi && <p role="status">Đang lấy thông tin sản phẩm...</p>}
          {loi && <HopBaoLoi noiDung={loi} thuLai={tai} />}
          {chiTiet && (
            <>
              {goiY?.type === "ong" && danhSachThan && danhSachThan.length > 0 && (
                <BangTuongThich than={danhSachThan} maOng={sanPham.id} trongBang={chiTiet.in_matrix} />
              )}
              <h3 className="tieu-de-thong-so">Thông số sản phẩm</h3>
              <BangThongTin c={chiTiet} />
            </>
          )}
        </div>
      </section>
      <dialog ref={anhLon} className="anh-lon" aria-label={sanPham.ten}
        onClick={(e) => { if (e.target === e.currentTarget) anhLon.current?.close(); }}>
        <button aria-label="Đóng ảnh" onClick={() => anhLon.current?.close()}>
          <i className="fa fa-times" aria-hidden="true" />
        </button>
        <AnhSanPham id={sanPham.id} />
      </dialog>
    </KhungTrang>
  );
}

function BangThongTin({ c }: { c: ChiTietSanPham }) {
  const dong: Array<[string, string]> = [["Loại", c.type_label], ["Mã ASIN", c.asin]];
  if (c.type === "than" || c.type === "ong") {
    dong.push(["Ngàm", tenNgam(c.mount) + (c.mount_uncertain ? " (không chắc chắn)" : "")]);
    const kho = tenKho(c.khung);
    if (kho) dong.push(["Khổ cảm biến", kho]);
  }
  if (c.type === "than" && c.may_phim) dong.push(["Máy phim", "có"]);
  if (c.focal_mm) dong.push(["Tiêu cự", khoangSo(c.focal_mm.min, c.focal_mm.max, " mm")]);
  if (c.max_aperture_f) {
    dong.push(["Khẩu độ lớn nhất", khoangSo(c.max_aperture_f.at_min_focal, c.max_aperture_f.at_max_focal, "", "f/")]);
  }
  if (c.usecases_label.length > 0) dong.push(["Phù hợp để chụp", c.usecases_label.join(", ")]);
  if (c.type === "than" || c.type === "ong") {
    dong.push(["Trong bảng tương thích", c.in_matrix ? "có" : "không"]);
  }
  if (c.type === "than" && c.n_lenses_m1 !== undefined) {
    dong.push(["Số ống kính lắp trực tiếp được", String(c.n_lenses_m1)]);
  }
  if (c.categories) dong.push(["Danh mục", c.categories]);
  return (
    <dl className="bang-thong-tin">
      {dong.map(([ten, giaTri]) => (
        <div key={ten}>
          <dt>{ten}</dt>
          <dd>{giaTri}</dd>
        </div>
      ))}
    </dl>
  );
}
