import { useId, useState } from "react";
import AnhSanPham from "../chung/AnhSanPham";
import HopBaoLoi from "../chung/HopBaoLoi";
import KhungTrang from "../chung/KhungTrang";
import { moManHinh } from "../chung/dieuHuong";
import { khoangSo, tenKho, tenNgam } from "../chung/dinhDang";
import { useTimSanPham } from "../chung/useTimSanPham";
import type { ThanhVien, SanPham } from "../services/kieu";
import { SO_KET_QUA_TOI_DA } from "../services/sanPhamService";
import GDKetQuaTuongThich from "./GDKetQuaTuongThich";

/** Chọn ống kính (UC5). Thành phần: outThanMay, inTuKhoa, subTim, outsubDanhSachOngKinh. Thuộc tính ẩn: thanMay. */
export default function GDChonOngKinh({ thanMay, thanhVien }: { thanMay: SanPham; thanhVien: ThanhVien | null }) {
  // id riêng cho mỗi lần mở màn hình: màn hình dưới vẫn nằm trong trang (ẩn), id cố định sẽ bị trùng
  const idRieng = useId();
  const [tuKhoa, setTuKhoa] = useState("");
  const { ds, loi, dangTim, tim, xoa, thuLai } = useTimSanPham();

  return (
    <KhungTrang thanhVien={thanhVien} muc="kiem-tra" tieuDe="Kiểm tra ống kính lắp được: chọn ống kính">
      <section className="thiet-bi" data-tp="outThanMay">
        <AnhSanPham id={thanMay.id} />
        <h2>Thân máy đã chọn</h2>
        <p>
          <strong>{thanMay.ten}</strong>
          <span className="thong-so">
            ngàm {tenNgam(thanMay.ngam)}
            {tenKho(thanMay.kho_cam_bien) && `, ${tenKho(thanMay.kho_cam_bien)}`}
          </span>
        </p>
      </section>
      <form className="bieu-mau bieu-mau-ngang" onSubmit={(e) => { e.preventDefault(); tim({ tuKhoa: tuKhoa.trim(), loai: "ong" }); }}>
        <label htmlFor={idRieng + "inTuKhoa"}>Tên ống kính</label>
        <input id={idRieng + "inTuKhoa"} data-tp="inTuKhoa" value={tuKhoa} placeholder="vd nikon 35mm"
          onChange={(e) => { xoa(); setTuKhoa(e.target.value); }} />
        <button type="submit" className="nut-chinh" data-tp="subTim" disabled={dangTim}>
          <i className="fa fa-search" aria-hidden="true" /> {dangTim ? "Đang tìm..." : "Tìm"}
        </button>
      </form>
      {loi && <HopBaoLoi noiDung={loi} thuLai={thuLai} />}
      {ds && ds.length === 0 && <p>Không có ống kính nào khớp từ khóa.</p>}
      {ds && ds.length > 0 && (
        <>
          {ds.length >= SO_KET_QUA_TOI_DA && (
            <p className="ghi-chu">Hiện {SO_KET_QUA_TOI_DA} ống kính đầu tiên; gõ thêm từ khóa để thu hẹp.</p>
          )}
          <ul className="danh-sach-chon" data-tp="outsubDanhSachOngKinh">
            {ds.map((o) => (
              <li key={o.id}>
                <button type="button" className="the muc-chon"
                  onClick={() => moManHinh(<GDKetQuaTuongThich thanhVien={thanhVien} thanMay={thanMay} ongKinh={o} />)}>
                  <span className="chon-anh"><AnhSanPham id={o.id} /></span>
                  <span className="ma-sp">Mã {o.id}</span>
                  <strong>{o.ten}</strong>
                  <span className="thong-so">
                    ngàm {tenNgam(o.ngam)}
                    {o.ngam_khong_chac ? " (không chắc chắn)" : ""}
                    {tenKho(o.kho_cam_bien) && `, ${tenKho(o.kho_cam_bien)}`}
                    {o.tieu_cu_nho_nhat != null && o.tieu_cu_lon_nhat != null
                      && `, ${khoangSo(o.tieu_cu_nho_nhat, o.tieu_cu_lon_nhat, " mm")}`}
                  </span>
                  <span className="chon-nut">Chọn <i className="fa fa-angle-right" aria-hidden="true" /></span>
                </button>
              </li>
            ))}
          </ul>
        </>
      )}
    </KhungTrang>
  );
}
