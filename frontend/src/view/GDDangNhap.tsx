import { FormEvent, useId, useState } from "react";
import HopBaoLoi from "../chung/HopBaoLoi";
import KhungTrang from "../chung/KhungTrang";
import { moLaiTuDau } from "../chung/dieuHuong";
import { cauBaoLoi } from "../services/api";
import { dangNhap } from "../services/thanhVienService";
import GDChinhThanhVien from "./GDChinhThanhVien";
import GDGoiY from "./GDGoiY";
import GDLichSuDanhGia from "./GDLichSuDanhGia";

type Dich = "tu-van" | "lich-su";

/** Đăng nhập (UC1). Thành phần: inTenDangNhap, inMatKhau, subDangNhap. Không có thuộc tính ẩn. */
export default function GDDangNhap({ dich }: { dich?: Dich }) {
  const [tiepTheo, setTiepTheo] = useState(dich);
  // id riêng cho mỗi lần mở màn hình: màn hình dưới vẫn nằm trong trang (ẩn), id cố định sẽ bị trùng
  const idRieng = useId();
  const [tenDangNhap, setTenDangNhap] = useState("");
  const [matKhau, setMatKhau] = useState("");
  const [hienMatKhau, setHienMatKhau] = useState(false);
  const [loi, setLoi] = useState<string | null>(null);
  const [dangGui, setDangGui] = useState(false);

  async function guiDangNhap(e: FormEvent<HTMLFormElement>) {
    e.preventDefault();
    if (!tenDangNhap.trim() || !matKhau) {
      setLoi("Nhập tên đăng nhập và mật khẩu.");
      return;
    }
    setLoi(null);
    setDangGui(true);
    try {
      const thanhVien = await dangNhap(tenDangNhap.trim(), matKhau);
      const trang = tiepTheo === "tu-van" ? <GDGoiY thanhVien={thanhVien} />
        : tiepTheo === "lich-su" ? <GDLichSuDanhGia thanhVien={thanhVien} /> : undefined;
      moLaiTuDau(<GDChinhThanhVien thanhVien={thanhVien} />, trang);
    } catch (err) {
      setLoi(cauBaoLoi(err));
      setDangGui(false);
    }
  }

  return (
    <KhungTrang tieuDe="Đăng nhập" muc="dang-nhap" chonDich={setTiepTheo}>
      <div className="login-layout">
        <img src="/images/products/sony-zve10-kit.jpg" alt="" />
        <form className="bieu-mau dang-nhap" onSubmit={guiDangNhap}>
          {tiepTheo && <p aria-live="polite">Đăng nhập để xem {tiepTheo === "tu-van" ? "gợi ý dành cho bạn" : "lịch sử đánh giá"}.</p>}
          <label htmlFor={idRieng + "inTenDangNhap"}>Tên đăng nhập</label>
          <input id={idRieng + "inTenDangNhap"} data-tp="inTenDangNhap" autoComplete="username" value={tenDangNhap}
            onChange={(e) => setTenDangNhap(e.target.value)} />
          <label htmlFor={idRieng + "inMatKhau"}>Mật khẩu</label>
          <div className="password-field">
            <input id={idRieng + "inMatKhau"} data-tp="inMatKhau" type={hienMatKhau ? "text" : "password"}
              autoComplete="current-password" value={matKhau} onChange={(e) => setMatKhau(e.target.value)} />
            <button type="button" aria-label={hienMatKhau ? "Ẩn mật khẩu" : "Hiện mật khẩu"}
              onClick={() => setHienMatKhau(!hienMatKhau)}>
              <i className={hienMatKhau ? "fa fa-eye-slash" : "fa fa-eye"} aria-hidden="true" />
            </button>
          </div>
          <p className="ghi-chu">Tên đăng nhập có dạng tv + mã thành viên, ví dụ tv409.</p>
          {loi && <HopBaoLoi noiDung={loi} />}
          <button type="submit" className="nut-chinh" data-tp="subDangNhap" disabled={dangGui}>
            {dangGui ? "Đang kiểm tra..." : "Đăng nhập"}
          </button>
        </form>
      </div>
    </KhungTrang>
  );
}
