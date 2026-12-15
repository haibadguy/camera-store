import { useCallback, useEffect, useState } from "react";
import HopBaoLoi from "../chung/HopBaoLoi";
import KhungTrang from "../chung/KhungTrang";
import { quayLai } from "../chung/dieuHuong";
import { NGHIA_MUC, tenKho, tenNgam } from "../chung/dinhDang";
import { LoiApi, cauBaoLoi } from "../services/api";
import type { SanPham, TuongThich } from "../services/kieu";
import { kiemTra } from "../services/tuongThichService";

/**
 * Kết quả kiểm tra ống kính lắp được (UC5). Thành phần: outThanMay, outOngKinh, outMucTuongThich, outLuat,
 * subKiemTraTiep (quay về GDChonOngKinh với cùng thân máy). Thuộc tính ẩn: thanMay, ongKinh.
 */
export default function GDKetQuaTuongThich({ thanMay, ongKinh }: { thanMay: SanPham; ongKinh: SanPham }) {
  const [ketQua, setKetQua] = useState<TuongThich | null>(null);
  const [loi, setLoi] = useState<string | null>(null);

  const tai = useCallback(() => {
    setLoi(null);
    kiemTra(thanMay.id, ongKinh.id).then(setKetQua, (err) => setLoi(cauLoiCap(err)));
  }, [thanMay.id, ongKinh.id]);

  useEffect(tai, [tai]);

  const muc = ketQua ? NGHIA_MUC[ketQua.muc] : null;
  return (
    <KhungTrang tieuDe="Kết quả kiểm tra ống kính lắp được">
      <div className="luoi-hai-cot">
        <section className="the" data-tp="outThanMay">
          <h2>Thân máy</h2>
          <p><strong>{thanMay.ten}</strong></p>
          <p className="thong-so">ngàm {tenNgam(thanMay.ngam)}{tenKho(thanMay.kho_cam_bien) && `, ${tenKho(thanMay.kho_cam_bien)}`}</p>
        </section>
        <section className="the" data-tp="outOngKinh">
          <h2>Ống kính</h2>
          <p><strong>{ongKinh.ten}</strong></p>
          <p className="thong-so">ngàm {tenNgam(ongKinh.ngam)}{tenKho(ongKinh.kho_cam_bien) && `, ${tenKho(ongKinh.kho_cam_bien)}`}</p>
        </section>
      </div>
      {!ketQua && !loi && <p role="status">Đang kiểm tra...</p>}
      {loi && <HopBaoLoi noiDung={loi} />}
      {ketQua && (
        <section className={`the ket-luan ${muc?.lapDuoc === true ? "lap-duoc" : muc?.lapDuoc === false ? "khong-lap-duoc" : ""}`}>
          <h2 data-tp="outMucTuongThich">
            {muc?.tom ?? ketQua.muc}
            <span className="ma">{ketQua.muc}</span>
          </h2>
          <p>{muc?.nghia}</p>
          <p data-tp="outLuat">
            Luật quyết định mức:{" "}
            {ketQua.ma_luat
              ? <code>{ketQua.ma_luat}</code>
              : "không luật nào khớp, nên lấy mức mặc định (khác ngàm, không có ngàm chuyển chính hãng trong bảng luật)"}
          </p>
        </section>
      )}
      <button type="button" className="nut-chinh" data-tp="subKiemTraTiep" onClick={quayLai}>
        Kiểm tra ống kính khác
      </button>
    </KhungTrang>
  );
}

/** Câu báo khi cặp không có trong ma trận M: nói rõ lý do theo chi tiết lỗi của backend. */
function cauLoiCap(err: unknown): string {
  if (!(err instanceof LoiApi) || err.ma !== "PAIR_NOT_IN_MATRIX") return cauBaoLoi(err);
  const ct = err.chiTiet;
  if (ct.lens_uncertain === true) {
    return "Ống kính này \"không chắc\" ngàm (ngàm đọc từ tên chưa chắc chắn) nên không có trong bảng tương thích; "
      + "hệ thống không xếp mức cho cặp này.";
  }
  if (ct.body_in_matrix === false) {
    return "Thân máy này chưa xác định được đúng một ngàm nên không có trong bảng tương thích; hệ thống không xếp mức.";
  }
  if (ct.lens_in_matrix === false) {
    return "Ống kính này chưa xác định được đúng một ngàm nên không có trong bảng tương thích; hệ thống không xếp mức.";
  }
  return err.message;
}
