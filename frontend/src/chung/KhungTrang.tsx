import { ReactNode } from "react";
import { quayLai } from "./dieuHuong";

type Props = {
  tieuDe: string;
  /** Tên đăng nhập hiện ở góc phải khi thành viên đã đăng nhập. */
  tenDangNhap?: string | null;
  /** Có nút Quay lại (trở về màn hình trước). */
  coQuayLai?: boolean;
  children: ReactNode;
};

/** Khung chung của mọi màn hình: thanh tên hệ thống, nút Quay lại, tiêu đề. */
export default function KhungTrang({ tieuDe, tenDangNhap, coQuayLai = true, children }: Props) {
  return (
    <div className="trang">
      <header className="thanh-tren">
        <div className="khung thanh-tren-noi-dung">
          <span className="ten-he-thong">Tư vấn thiết bị nhiếp ảnh</span>
          {tenDangNhap && <span className="nguoi-dung">Thành viên: {tenDangNhap}</span>}
        </div>
      </header>
      <main className="khung noi-dung">
        {coQuayLai && (
          <button type="button" className="nut-phu nut-quay-lai" data-tp="subQuayLai" onClick={quayLai}>
            ← Quay lại
          </button>
        )}
        <h1>{tieuDe}</h1>
        {children}
      </main>
    </div>
  );
}
