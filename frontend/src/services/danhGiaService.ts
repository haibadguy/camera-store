import { goiApi } from "./api";
import type { DanhGia } from "./kieu";

/** UC3. DanhGiaController GET /api/users/{id}/reviews (DanhGiaDAO.layDanhGiaCuaThanhVien). */
export function layDanhGiaCuaThanhVien(idThanhVien: number): Promise<DanhGia[]> {
  return goiApi<DanhGia[]>(`/users/${idThanhVien}/reviews`);
}
