import KhungTrang from "../chung/KhungTrang";
import type { ThanhVien } from "../services/kieu";
import { moManHinh } from "../chung/dieuHuong";
import GDGoiY from "./GDGoiY";
import GDLichSuDanhGia from "./GDLichSuDanhGia";
import { DanhMuc } from "./GDTrangChu";

export default function GDChinhThanhVien({ thanhVien }: { thanhVien: ThanhVien }) {
  return (
    <KhungTrang tieuDe="Trang chính thành viên" thanhVien={thanhVien} muc="trang-chu">
      <div className="member-links">
        <button data-tp="subXemGoiY" onClick={() => moManHinh(<GDGoiY thanhVien={thanhVien} />)}>
          Xem sản phẩm được tư vấn <i className="fa fa-arrow-circle-right" aria-hidden="true" />
        </button>
        <button data-tp="subXemLichSu" onClick={() => moManHinh(<GDLichSuDanhGia thanhVien={thanhVien} />)}>
          Xem lịch sử đánh giá <i className="fa fa-angle-right" aria-hidden="true" />
        </button>
      </div>
      <DanhMuc thanhVien={thanhVien} />
    </KhungTrang>
  );
}
