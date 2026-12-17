import { useCallback, useEffect, useState } from "react";
import AnhSanPham from "../chung/AnhSanPham";
import HopBaoLoi from "../chung/HopBaoLoi";
import KhungTrang from "../chung/KhungTrang";
import { quayLai } from "../chung/dieuHuong";
import { NGHIA_MUC, tenKho, tenNgam } from "../chung/dinhDang";
import { LoiApi, cauBaoLoi } from "../services/api";
import type { ThanhVien, SanPham, TuongThich } from "../services/kieu";
import { kiemTra } from "../services/tuongThichService";

/**
 * Kết quả kiểm tra ống kính lắp được (UC5). Thành phần: outThanMay, outOngKinh, outMucTuongThich, outLuat,
 * subKiemTraTiep (quay về GDChonOngKinh với cùng thân máy). Thuộc tính ẩn: thanMay, ongKinh.
 */
export default function GDKetQuaTuongThich({ thanMay, ongKinh, thanhVien }: {
  thanMay: SanPham; ongKinh: SanPham; thanhVien: ThanhVien | null;
}) {
  const [ketQua, setKetQua] = useState<TuongThich | null>(null);
  const [loi, setLoi] = useState<string | null>(null);

  const tai = useCallback(() => {
    setLoi(null);
    kiemTra(thanMay.id, ongKinh.id).then(setKetQua, (err) => setLoi(cauLoiCap(err)));
  }, [thanMay.id, ongKinh.id]);

  useEffect(tai, [tai]);

  const muc = ketQua ? NGHIA_MUC[ketQua.muc] : null;
  const luat = ketQua && moTaLuat(ketQua);
  return (
    <KhungTrang thanhVien={thanhVien} muc="kiem-tra" tieuDe="Kết quả kiểm tra ống kính lắp được">
      <div className="luoi-hai-cot">
        <section className="thiet-bi" data-tp="outThanMay">
          <AnhSanPham id={thanMay.id} />
          <h2>Thân máy <span>Mã {thanMay.id}</span></h2>
          <p><strong>{thanMay.ten}</strong></p>
          <p className="thong-so">ngàm {tenNgam(thanMay.ngam)}{tenKho(thanMay.kho_cam_bien) && `, ${tenKho(thanMay.kho_cam_bien)}`}</p>
        </section>
        <section className="thiet-bi" data-tp="outOngKinh">
          <AnhSanPham id={ongKinh.id} />
          <h2>Ống kính <span>Mã {ongKinh.id}</span></h2>
          <p><strong>{ongKinh.ten}</strong></p>
          <p className="thong-so">ngàm {tenNgam(ongKinh.ngam)}{tenKho(ongKinh.kho_cam_bien) && `, ${tenKho(ongKinh.kho_cam_bien)}`}</p>
        </section>
      </div>
      {!ketQua && !loi && <p role="status">Đang kiểm tra...</p>}
      {loi && <HopBaoLoi noiDung={loi} thuLai={tai} />}
      {ketQua && (
        <section className={`the ket-luan ${muc?.lapDuoc === true ? "lap-duoc" : muc?.lapDuoc === false ? "khong-lap-duoc" : ""}`}>
          <h2 data-tp="outMucTuongThich">
            <i className={muc?.lapDuoc === true ? "fa fa-check-circle" : muc?.lapDuoc === false
              ? "fa fa-times-circle" : "fa fa-question-circle"} aria-hidden="true" />
            {muc?.tom ?? ketQua.muc}
          </h2>
          {muc && muc.nghia !== muc.tom.toLowerCase() && <p className="nghia-muc">{muc.nghia}</p>}
          <div data-tp="outLuat">
            {luat && <><strong>Luật áp dụng</strong><p>{luat}</p></>}
            <details>
              <summary>Mã mức và luật tương thích</summary>
              <p>Mã mức <code className="ma">{ketQua.muc}</code></p>
              <p>Mã luật <code>{ketQua.ma_luat ?? "mặc định"}</code></p>
            </details>
          </div>
        </section>
      )}
      <button type="button" className="nut-chinh" data-tp="subKiemTraTiep" onClick={quayLai}>
        <i className="fa fa-exchange" aria-hidden="true" /> Kiểm tra ống kính khác
      </button>
    </KhungTrang>
  );
}

function moTaLuat({ ma_luat, muc }: TuongThich) {
  switch (ma_luat) {
    case "same_mount_lens_covers_body":
      return "Ống kính và thân máy cùng ngàm. Vòng ảnh của ống kính bao phủ toàn bộ cảm biến.";
    case "canon_efs_on_ef_body":
      return "Ống kính Canon EF-S không lắp được trên thân máy ngàm Canon EF.";
    case "canon_ef_efs_on_efm_adapter":
      return "Ống kính Canon EF hoặc EF-S cần ngàm chuyển để lắp trên thân máy Canon EF-M.";
    case "nikon_dx_on_fx_f":
      return "Ống kính DX lắp được trên thân máy FX cùng ngàm Nikon F nhưng ảnh bị cắt khung.";
    case null:
      if (muc === "incompatible") return "Hai ngàm khác nhau. Bảng luật không có ngàm chuyển chính hãng cho cặp này.";
      return "Hệ thống áp dụng mức mặc định.";
    default:
      return null;
  }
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
