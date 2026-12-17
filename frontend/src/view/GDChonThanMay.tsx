import { useId, useState } from "react";
import AnhSanPham from "../chung/AnhSanPham";
import HopBaoLoi from "../chung/HopBaoLoi";
import KhungTrang from "../chung/KhungTrang";
import { moManHinh } from "../chung/dieuHuong";
import { tenKho, tenNgam } from "../chung/dinhDang";
import { useTimSanPham } from "../chung/useTimSanPham";
import type { ThanhVien } from "../services/kieu";
import { SO_KET_QUA_TOI_DA } from "../services/sanPhamService";
import GDChonOngKinh from "./GDChonOngKinh";

/** Chọn thân máy (UC5). Thành phần: inTuKhoa, subTim, outsubDanhSachThanMay. Không có thuộc tính ẩn. */
export default function GDChonThanMay({ thanhVien }: { thanhVien: ThanhVien | null }) {
  // id riêng cho mỗi lần mở màn hình: màn hình dưới vẫn nằm trong trang (ẩn), id cố định sẽ bị trùng
  const idRieng = useId();
  const [tuKhoa, setTuKhoa] = useState("");
  const { ds, loi, dangTim, tim, xoa, thuLai } = useTimSanPham();

  return (
    <KhungTrang thanhVien={thanhVien} muc="kiem-tra" tieuDe="Kiểm tra ống kính lắp được: chọn thân máy">
      <form className="bieu-mau bieu-mau-ngang" onSubmit={(e) => { e.preventDefault(); tim({ tuKhoa: tuKhoa.trim(), loai: "than" }); }}>
        <label htmlFor={idRieng + "inTuKhoa"}>Tên thân máy</label>
        <input id={idRieng + "inTuKhoa"} data-tp="inTuKhoa" value={tuKhoa} placeholder="vd d3100"
          onChange={(e) => { xoa(); setTuKhoa(e.target.value); }} />
        <button type="submit" className="nut-chinh" data-tp="subTim" disabled={dangTim}>
          <i className="fa fa-search" aria-hidden="true" /> {dangTim ? "Đang tìm..." : "Tìm"}
        </button>
      </form>
      {loi && <HopBaoLoi noiDung={loi} thuLai={thuLai} />}
      {ds && ds.length === 0 && <p>Không có thân máy nào khớp từ khóa.</p>}
      {ds && ds.length > 0 && (
        <>
          {ds.length >= SO_KET_QUA_TOI_DA && (
            <p className="ghi-chu">Hiện {SO_KET_QUA_TOI_DA} thân máy đầu tiên; gõ thêm từ khóa để thu hẹp.</p>
          )}
          <ul className="danh-sach-chon" data-tp="outsubDanhSachThanMay">
            {ds.map((t) => (
              <li key={t.id}>
                <button type="button" className="the muc-chon" onClick={() => moManHinh(<GDChonOngKinh thanhVien={thanhVien} thanMay={t} />)}>
                  <span className="chon-anh"><AnhSanPham id={t.id} /></span>
                  <span className="ma-sp">Mã {t.id}</span>
                  <strong>{t.ten}</strong>
                  <span className="thong-so">
                    ngàm {tenNgam(t.ngam)}
                    {tenKho(t.kho_cam_bien) && `, ${tenKho(t.kho_cam_bien)}`}
                    {t.trong_ma_tran
                      ? ` · lắp trực tiếp được ${t.so_ong_lap_duoc} ống kính`
                      : " · chưa có trong bảng tương thích"}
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
