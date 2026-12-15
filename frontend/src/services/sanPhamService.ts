import { goiApi } from "./api";
import type { ChiTietSanPham, LoaiSanPham, SanPham } from "./kieu";

/** Số sản phẩm tối đa /api/products trả về (SanPhamDAO.SO_KET_QUA_TOI_DA). */
export const SO_KET_QUA_TOI_DA = 100;

/** UC4. SanPhamController GET /api/products (SanPhamDAO.timKiem). loai null: mọi loại. */
export function timKiem(tuKhoa: string, loai: LoaiSanPham | null): Promise<SanPham[]> {
  const q = new URLSearchParams({ keyword: tuKhoa });
  if (loai) q.set("type", loai);
  return goiApi<SanPham[]>(`/products?${q}`);
}

/** UC6. SanPhamController GET /api/items/{id} (SanPhamDAO.layChiTiet). */
export function layChiTiet(id: number): Promise<ChiTietSanPham> {
  return goiApi<ChiTietSanPham>(`/items/${id}`);
}
