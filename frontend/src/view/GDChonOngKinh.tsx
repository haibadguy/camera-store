import { FormEvent, useId, useState } from "react";
import HopBaoLoi from "../chung/HopBaoLoi";
import KhungTrang from "../chung/KhungTrang";
import { moManHinh } from "../chung/dieuHuong";
import { khoangSo, tenKho, tenNgam } from "../chung/dinhDang";
import { cauBaoLoi } from "../services/api";
import type { SanPham } from "../services/kieu";
import { SO_KET_QUA_TOI_DA, timKiem } from "../services/sanPhamService";
import GDKetQuaTuongThich from "./GDKetQuaTuongThich";

/** Chọn ống kính (UC5). Thành phần: outThanMay, inTuKhoa, subTim, outsubDanhSachOngKinh. Thuộc tính ẩn: thanMay. */
export default function GDChonOngKinh({ thanMay }: { thanMay: SanPham }) {
  // id riêng cho mỗi lần mở màn hình: màn hình dưới vẫn nằm trong trang (ẩn), id cố định sẽ bị trùng
  const idRieng = useId();
  const [tuKhoa, setTuKhoa] = useState("");
  const [ds, setDs] = useState<SanPham[] | null>(null);
  const [loi, setLoi] = useState<string | null>(null);
  const [dangTim, setDangTim] = useState(false);

  async function tim(e: FormEvent<HTMLFormElement>) {
    e.preventDefault();
    setLoi(null);
    setDangTim(true);
    try {
      setDs(await timKiem(tuKhoa.trim(), "ong"));
    } catch (err) {
      setLoi(cauBaoLoi(err));
    } finally {
      setDangTim(false);
    }
  }

  return (
    <KhungTrang tieuDe="Kiểm tra ống kính lắp được: chọn ống kính">
      <section className="the" data-tp="outThanMay">
        <h2>Thân máy đã chọn</h2>
        <p>
          <strong>{thanMay.ten}</strong>
          <span className="thong-so">
            ngàm {tenNgam(thanMay.ngam)}
            {tenKho(thanMay.kho_cam_bien) && `, ${tenKho(thanMay.kho_cam_bien)}`}
          </span>
        </p>
      </section>
      <form className="the bieu-mau bieu-mau-ngang" onSubmit={tim}>
        <label htmlFor={idRieng + "inTuKhoa"}>Tên ống kính</label>
        <input id={idRieng + "inTuKhoa"} data-tp="inTuKhoa" value={tuKhoa} placeholder="vd nikon 35mm"
          onChange={(e) => setTuKhoa(e.target.value)} />
        <button type="submit" className="nut-chinh" data-tp="subTim" disabled={dangTim}>Tìm</button>
      </form>
      {loi && <HopBaoLoi noiDung={loi} />}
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
                  onClick={() => moManHinh(<GDKetQuaTuongThich thanMay={thanMay} ongKinh={o} />)}>
                  <strong>{o.ten}</strong>
                  <span className="thong-so">
                    ngàm {tenNgam(o.ngam)}
                    {o.ngam_khong_chac ? " (không chắc chắn)" : ""}
                    {tenKho(o.kho_cam_bien) && `, ${tenKho(o.kho_cam_bien)}`}
                    {o.tieu_cu_nho_nhat != null && o.tieu_cu_lon_nhat != null
                      && `, ${khoangSo(o.tieu_cu_nho_nhat, o.tieu_cu_lon_nhat, " mm")}`}
                  </span>
                </button>
              </li>
            ))}
          </ul>
        </>
      )}
    </KhungTrang>
  );
}
