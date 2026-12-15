import { FormEvent, useId, useState } from "react";
import HopBaoLoi from "../chung/HopBaoLoi";
import KhungTrang from "../chung/KhungTrang";
import { moManHinh } from "../chung/dieuHuong";
import { TEN_LOAI, tenNgam } from "../chung/dinhDang";
import { cauBaoLoi } from "../services/api";
import type { LoaiSanPham, SanPham, ThanhVien } from "../services/kieu";
import { SO_KET_QUA_TOI_DA, timKiem } from "../services/sanPhamService";
import GDChiTietSanPham from "./GDChiTietSanPham";

/**
 * Tìm kiếm sản phẩm (UC4). Thành phần: inTuKhoa, inLoai, subTim, outsubDanhSachSanPham. Thuộc tính ẩn: thanhVien
 * (null nếu là Khách).
 */
export default function GDTimKiemSanPham({ thanhVien }: { thanhVien: ThanhVien | null }) {
  // id riêng cho mỗi lần mở màn hình: màn hình dưới vẫn nằm trong trang (ẩn), id cố định sẽ bị trùng
  const idRieng = useId();
  const [tuKhoa, setTuKhoa] = useState("");
  const [loai, setLoai] = useState<LoaiSanPham | "">("");
  const [ds, setDs] = useState<SanPham[] | null>(null);
  const [loi, setLoi] = useState<string | null>(null);
  const [dangTim, setDangTim] = useState(false);

  async function tim(e: FormEvent<HTMLFormElement>) {
    e.preventDefault();
    setLoi(null);
    setDangTim(true);
    try {
      setDs(await timKiem(tuKhoa.trim(), loai || null));
    } catch (err) {
      setLoi(cauBaoLoi(err));
    } finally {
      setDangTim(false);
    }
  }

  return (
    <KhungTrang tieuDe="Tìm kiếm sản phẩm" tenDangNhap={thanhVien?.ten_dang_nhap}>
      <form className="the bieu-mau bieu-mau-ngang" onSubmit={tim}>
        <label htmlFor={idRieng + "inTuKhoa"}>Từ khóa trong tên</label>
        <input id={idRieng + "inTuKhoa"} data-tp="inTuKhoa" value={tuKhoa} placeholder="vd nikon 35mm"
          onChange={(e) => setTuKhoa(e.target.value)} />
        <label htmlFor={idRieng + "inLoai"}>Loại</label>
        <select id={idRieng + "inLoai"} data-tp="inLoai" value={loai} onChange={(e) => setLoai(e.target.value as LoaiSanPham | "")}>
          <option value="">Tất cả</option>
          {Object.entries(TEN_LOAI).map(([ma, ten]) => <option key={ma} value={ma}>{ten}</option>)}
        </select>
        <button type="submit" className="nut-chinh" data-tp="subTim" disabled={dangTim}>Tìm</button>
      </form>
      {loi && <HopBaoLoi noiDung={loi} />}
      {ds && <KetQuaTim ds={ds} chon={(sp) => moManHinh(<GDChiTietSanPham thanhVien={thanhVien} sanPham={sp} goiY={null} />)} />}
    </KhungTrang>
  );
}

function KetQuaTim({ ds, chon }: { ds: SanPham[]; chon: (sp: SanPham) => void }) {
  if (ds.length === 0) return <p>Không có sản phẩm nào khớp từ khóa.</p>;
  return (
    <>
      <p className="ghi-chu">
        {ds.length >= SO_KET_QUA_TOI_DA
          ? `Hiện ${SO_KET_QUA_TOI_DA} sản phẩm đầu tiên; gõ thêm từ khóa để thu hẹp.`
          : `${ds.length} sản phẩm.`}
      </p>
      <table className="bang" data-tp="outsubDanhSachSanPham">
        <thead>
          <tr>
            <th>Sản phẩm</th>
            <th>Loại</th>
            <th>Ngàm</th>
          </tr>
        </thead>
        <tbody>
          {ds.map((sp) => (
            <tr key={sp.id}>
              <td>
                <button type="button" className="lien-ket" onClick={() => chon(sp)}>{sp.ten || "(sản phẩm không có tên)"}</button>
              </td>
              <td>{TEN_LOAI[sp.loai]}</td>
              <td>{sp.loai === "than" || sp.loai === "ong" ? tenNgam(sp.ngam) : ""}</td>
            </tr>
          ))}
        </tbody>
      </table>
    </>
  );
}
