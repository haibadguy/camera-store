import { FormEvent, useId, useState } from "react";
import HopBaoLoi from "../chung/HopBaoLoi";
import KhungTrang from "../chung/KhungTrang";
import { moLaiTuDau } from "../chung/dieuHuong";
import { cauBaoLoi } from "../services/api";
import { dangNhap } from "../services/thanhVienService";
import GDChinhThanhVien from "./GDChinhThanhVien";

/** Đăng nhập (UC1). Thành phần: inTenDangNhap, inMatKhau, subDangNhap. Không có thuộc tính ẩn. */
export default function GDDangNhap() {
  // id riêng cho mỗi lần mở màn hình: màn hình dưới vẫn nằm trong trang (ẩn), id cố định sẽ bị trùng
  const idRieng = useId();
  const [tenDangNhap, setTenDangNhap] = useState("");
  const [matKhau, setMatKhau] = useState("");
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
      moLaiTuDau(<GDChinhThanhVien thanhVien={thanhVien} />);
    } catch (err) {
      setLoi(cauBaoLoi(err));
      setDangGui(false);
    }
  }

  return (
    <KhungTrang tieuDe="Đăng nhập">
      <form className="the bieu-mau" onSubmit={guiDangNhap}>
        <label htmlFor={idRieng + "inTenDangNhap"}>Tên đăng nhập</label>
        <input id={idRieng + "inTenDangNhap"} data-tp="inTenDangNhap" autoComplete="username" value={tenDangNhap}
          onChange={(e) => setTenDangNhap(e.target.value)} />
        <label htmlFor={idRieng + "inMatKhau"}>Mật khẩu</label>
        <input id={idRieng + "inMatKhau"} data-tp="inMatKhau" type="password" autoComplete="current-password" value={matKhau}
          onChange={(e) => setMatKhau(e.target.value)} />
        <p className="ghi-chu">Tên đăng nhập có dạng tv + mã thành viên, ví dụ tv409.</p>
        {loi && <HopBaoLoi noiDung={loi} />}
        <button type="submit" className="nut-chinh" data-tp="subDangNhap" disabled={dangGui}>
          {dangGui ? "Đang kiểm tra..." : "Đăng nhập"}
        </button>
      </form>
    </KhungTrang>
  );
}
