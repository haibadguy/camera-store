import KhungTrang from "../chung/KhungTrang";
import { moLaiTuDau, moManHinh } from "../chung/dieuHuong";
import type { ThanhVien } from "../services/kieu";
import GDChonThanMay from "./GDChonThanMay";
import GDGoiY from "./GDGoiY";
import GDLichSuDanhGia from "./GDLichSuDanhGia";
import GDTimKiemSanPham from "./GDTimKiemSanPham";
import GDTrangChu from "./GDTrangChu";

/**
 * Trang chính của thành viên. Thành phần: outTenDangNhap, subXemGoiY, subXemLichSu, subTimKiem, subKiemTraLapDuoc,
 * subDangXuat. Thuộc tính ẩn: thanhVien.
 */
export default function GDChinhThanhVien({ thanhVien }: { thanhVien: ThanhVien }) {
  return (
    <KhungTrang tieuDe="Trang chính thành viên" tenDangNhap={thanhVien.ten_dang_nhap} coQuayLai={false}>
      <p className="gioi-thieu">
        Xin chào, <strong data-tp="outTenDangNhap">{thanhVien.ten_dang_nhap}</strong>.
      </p>
      <div className="luoi-chuc-nang">
        <button type="button" className="nut-chinh nut-lon" data-tp="subXemGoiY"
          onClick={() => moManHinh(<GDGoiY thanhVien={thanhVien} />)}>
          Xem sản phẩm được tư vấn
        </button>
        <button type="button" className="nut-chinh nut-lon" data-tp="subXemLichSu"
          onClick={() => moManHinh(<GDLichSuDanhGia thanhVien={thanhVien} />)}>
          Xem lịch sử đánh giá
        </button>
        <button type="button" className="nut-chinh nut-lon" data-tp="subTimKiem"
          onClick={() => moManHinh(<GDTimKiemSanPham thanhVien={thanhVien} />)}>
          Tìm kiếm sản phẩm
        </button>
        <button type="button" className="nut-chinh nut-lon" data-tp="subKiemTraLapDuoc"
          onClick={() => moManHinh(<GDChonThanMay />)}>
          Kiểm tra ống kính lắp được
        </button>
      </div>
      <button type="button" className="nut-phu" data-tp="subDangXuat" onClick={() => moLaiTuDau(<GDTrangChu />)}>
        Đăng xuất
      </button>
    </KhungTrang>
  );
}
