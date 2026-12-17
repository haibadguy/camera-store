import { useRef, type ReactNode } from "react";
import type { ThanhVien } from "../services/kieu";
import { moLaiTuDau, moManHinh, quayLai } from "./dieuHuong";
import ThanhTimKiem, { type TruyVan } from "./ThanhTimKiem";
import GDTrangChu from "../view/GDTrangChu";
import GDChinhThanhVien from "../view/GDChinhThanhVien";
import GDDangNhap from "../view/GDDangNhap";
import GDChonThanMay from "../view/GDChonThanMay";
import GDGoiY from "../view/GDGoiY";
import GDLichSuDanhGia from "../view/GDLichSuDanhGia";
import GDTimKiemSanPham from "../view/GDTimKiemSanPham";

type Props = {
  tieuDe: string;
  thanhVien?: ThanhVien | null;
  muc?: "trang-chu" | "tim" | "kiem-tra" | "tu-van" | "lich-su" | "dang-nhap";
  chonDich?: (dich: "tu-van" | "lich-su") => void;
  thanhTim?: ReactNode;
  children: ReactNode;
};

export default function KhungTrang({ tieuDe, thanhVien = null, muc, thanhTim, chonDich, children }: Props) {
  const dauTrang = useRef<HTMLElement>(null);
  const trangChu = muc === "trang-chu";
  const veDau = () => moLaiTuDau(thanhVien ? <GDChinhThanhVien thanhVien={thanhVien} /> : <GDTrangChu />);
  const tim = (q?: TruyVan) => moManHinh(<GDTimKiemSanPham thanhVien={thanhVien} truyVan={q} />);
  const moTimKiem = () => {
    if (thanhTim) dauTrang.current?.querySelector("input")?.focus();
    else tim();
  };
  const kiemTra = () => moManHinh(<GDChonThanMay thanhVien={thanhVien} />);
  const dangNhap = () => { if (muc !== "dang-nhap") moManHinh(<GDDangNhap />); };
  const tuVan = () => {
    if (!thanhVien) return chonDich ? chonDich("tu-van") : moManHinh(<GDDangNhap dich="tu-van" />);
    if (muc !== "tu-van") moManHinh(<GDGoiY thanhVien={thanhVien} />);
  };
  const lichSu = () => {
    if (!thanhVien) return chonDich ? chonDich("lich-su") : moManHinh(<GDDangNhap dich="lich-su" />);
    if (muc !== "lich-su") moManHinh(<GDLichSuDanhGia thanhVien={thanhVien} />);
  };

  return (
    <div className="trang">
      <header ref={dauTrang}>
        <div className="top-header">
          <div className="container header-links">
            <span><i className="fa fa-camera" aria-hidden="true" /> Tư vấn thiết bị nhiếp ảnh</span>
            {thanhVien ? (
              <div className="account">
                <span className="nguoi-dung">Thành viên: <strong data-tp="outTenDangNhap">{thanhVien.ten_dang_nhap}</strong></span>
                <button data-tp="subDangXuat" onClick={() => moLaiTuDau(<GDTrangChu />)}>Đăng xuất</button>
              </div>
            ) : (
              <button data-tp={trangChu ? "subDangNhap" : undefined} onClick={muc === "dang-nhap" ? veDau : dangNhap}>
                <i className={muc === "dang-nhap" ? "fa fa-home" : "fa fa-user-o"} aria-hidden="true" /> {muc === "dang-nhap" ? "Trang chủ" : "Đăng nhập"}
              </button>
            )}
          </div>
        </div>
        <div className="header">
          <div className="container header-row">
            <button className="header-logo" onClick={veDau}>Camera Store<span>.</span></button>
            <div className="header-search">{thanhTim ?? <ThanhTimKiem tim={tim} />}</div>
            <div className="header-ctn">
              <button onClick={tuVan} data-tp={thanhVien && !trangChu ? "subXemGoiY" : undefined}
                aria-current={muc === "tu-van" ? "page" : undefined} aria-label="Tư vấn">
                <i className="fa fa-lightbulb-o" aria-hidden="true" />Tư vấn
              </button>
              <button onClick={lichSu} data-tp={thanhVien && !trangChu ? "subXemLichSu" : undefined}
                aria-current={muc === "lich-su" ? "page" : undefined} aria-label="Lịch sử đánh giá">
                <i className="fa fa-history" aria-hidden="true" />Lịch sử đánh giá
              </button>
            </div>
          </div>
        </div>
        <nav className="navigation" aria-label="Điều hướng chính">
          <div className="container main-nav">
            <button aria-current={trangChu ? "page" : undefined} onClick={veDau}>Trang chủ</button>
            <button data-tp="subTimKiem" aria-current={muc === "tim" ? "page" : undefined}
              onClick={moTimKiem}>Tìm kiếm<span className="nav-long"> sản phẩm</span></button>
            <button className="nav-category" onClick={() => tim({ tuKhoa: "", loai: "than" })}>Thân máy</button>
            <button className="nav-category" onClick={() => tim({ tuKhoa: "", loai: "ong" })}>Ống kính</button>
            <button className="nav-category" onClick={() => tim({ tuKhoa: "", loai: "phu_kien" })}>Phụ kiện</button>
            <button className="nav-compat" data-tp="subKiemTraLapDuoc" aria-current={muc === "kiem-tra" ? "page" : undefined}
              aria-label="Kiểm tra ống kính lắp được" onClick={kiemTra}>
              <i className="fa fa-exchange" aria-hidden="true" /> Kiểm tra ống kính<span className="nav-long"> lắp được</span>
            </button>
          </div>
        </nav>
      </header>
      <main className="container">
        {trangChu ? <h1 className="sr-only">{tieuDe}</h1> : (
          <div className="page-title">
            <h1>{tieuDe}</h1>
            <button className="nut-quay-lai" data-tp="subQuayLai" onClick={quayLai}>
              <i className="fa fa-arrow-left" aria-hidden="true" /> Quay lại
            </button>
          </div>
        )}
        {children}
      </main>
      <footer>
        <div className="container">
          <span>Camera Store</span>
          <a href="/images/products/credits.html" target="_blank" rel="noreferrer">Nguồn ảnh</a>
          <span>Giao diện Electro của <a href="https://colorlib.com" target="_blank" rel="noreferrer">Colorlib</a></span>
        </div>
      </footer>
    </div>
  );
}
