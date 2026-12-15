import { FormEvent, useId, useState } from "react";
import HopBaoLoi from "../chung/HopBaoLoi";
import KhungTrang from "../chung/KhungTrang";
import { moManHinh } from "../chung/dieuHuong";
import { tenKho, tenNgam } from "../chung/dinhDang";
import { cauBaoLoi } from "../services/api";
import type { SanPham } from "../services/kieu";
import { SO_KET_QUA_TOI_DA, timKiem } from "../services/sanPhamService";
import GDChonOngKinh from "./GDChonOngKinh";

/** Chọn thân máy (UC5). Thành phần: inTuKhoa, subTim, outsubDanhSachThanMay. Không có thuộc tính ẩn. */
export default function GDChonThanMay() {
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
      setDs(await timKiem(tuKhoa.trim(), "than"));
    } catch (err) {
      setLoi(cauBaoLoi(err));
    } finally {
      setDangTim(false);
    }
  }

  return (
    <KhungTrang tieuDe="Kiểm tra ống kính lắp được: chọn thân máy">
      <form className="the bieu-mau bieu-mau-ngang" onSubmit={tim}>
        <label htmlFor={idRieng + "inTuKhoa"}>Tên thân máy</label>
        <input id={idRieng + "inTuKhoa"} data-tp="inTuKhoa" value={tuKhoa} placeholder="vd d3100"
          onChange={(e) => setTuKhoa(e.target.value)} />
        <button type="submit" className="nut-chinh" data-tp="subTim" disabled={dangTim}>Tìm</button>
      </form>
      {loi && <HopBaoLoi noiDung={loi} />}
      {ds && ds.length === 0 && <p>Không có thân máy nào khớp từ khóa.</p>}
      {ds && ds.length > 0 && (
        <>
          {ds.length >= SO_KET_QUA_TOI_DA && (
            <p className="ghi-chu">Hiện {SO_KET_QUA_TOI_DA} thân máy đầu tiên; gõ thêm từ khóa để thu hẹp.</p>
          )}
          <ul className="danh-sach-chon" data-tp="outsubDanhSachThanMay">
            {ds.map((t) => (
              <li key={t.id}>
                <button type="button" className="the muc-chon" onClick={() => moManHinh(<GDChonOngKinh thanMay={t} />)}>
                  <strong>{t.ten}</strong>
                  <span className="thong-so">
                    ngàm {tenNgam(t.ngam)}
                    {tenKho(t.kho_cam_bien) && `, ${tenKho(t.kho_cam_bien)}`}
                    {t.trong_ma_tran
                      ? ` · lắp trực tiếp được ${t.so_ong_lap_duoc} ống kính`
                      : " · chưa có trong bảng tương thích"}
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
