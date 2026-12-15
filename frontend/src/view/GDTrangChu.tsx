import KhungTrang from "../chung/KhungTrang";
import { moManHinh } from "../chung/dieuHuong";
import GDChonThanMay from "./GDChonThanMay";
import GDDangNhap from "./GDDangNhap";
import GDTimKiemSanPham from "./GDTimKiemSanPham";

/** Trang chủ của Khách. Thành phần: subTimKiem, subKiemTraLapDuoc, subDangNhap. Không có thuộc tính ẩn. */
export default function GDTrangChu() {
  return (
    <KhungTrang tieuDe="Trang chủ" coQuayLai={false}>
      <p className="gioi-thieu">
        Hệ thống tư vấn thân máy, ống kính và phụ kiện nhiếp ảnh. Khách tìm được sản phẩm và kiểm tra một ống kính có lắp
        được trên một thân máy không; thành viên đăng nhập để xem các sản phẩm được tư vấn riêng cho mình.
      </p>
      <div className="luoi-chuc-nang">
        <section className="the">
          <h2>Tìm kiếm sản phẩm</h2>
          <p>Tìm theo từ khóa trong tên và theo loại sản phẩm.</p>
          <button type="button" className="nut-chinh" data-tp="subTimKiem"
            onClick={() => moManHinh(<GDTimKiemSanPham thanhVien={null} />)}>
            Tìm kiếm sản phẩm
          </button>
        </section>
        <section className="the">
          <h2>Kiểm tra ống kính lắp được</h2>
          <p>Chọn một thân máy và một ống kính để xem mức tương thích của cặp đó và luật quyết định mức.</p>
          <button type="button" className="nut-chinh" data-tp="subKiemTraLapDuoc"
            onClick={() => moManHinh(<GDChonThanMay />)}>
            Kiểm tra ống kính lắp được
          </button>
        </section>
        <section className="the">
          <h2>Thành viên</h2>
          <p>Đăng nhập để xem sản phẩm được tư vấn và lịch sử đánh giá của mình.</p>
          <button type="button" className="nut-chinh" data-tp="subDangNhap" onClick={() => moManHinh(<GDDangNhap />)}>
            Đăng nhập
          </button>
        </section>
      </div>
    </KhungTrang>
  );
}
