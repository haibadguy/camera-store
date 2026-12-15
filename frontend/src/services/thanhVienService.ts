import { goiApi } from "./api";
import type { ThanhVien } from "./kieu";

/** UC1. ThanhVienController POST /api/login (ThanhVienDAO.kiemTraDangNhap). Sai: LoiApi mã LOGIN_FAILED. */
export function dangNhap(tenDangNhap: string, matKhau: string): Promise<ThanhVien> {
  return goiApi<ThanhVien>("/login", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ ten_dang_nhap: tenDangNhap, mat_khau: matKhau }),
  });
}
