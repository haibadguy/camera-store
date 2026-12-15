import { goiApi } from "./api";
import type { KetQuaTuVan } from "./kieu";

/**
 * UC2. TuVanController GET /api/recommend (KetQuaTuVanDAO.layKetQuaTuVan, qua Recommendation Service). Không gửi
 * exclude: dịch vụ dùng mặc định all_history (bỏ mọi sản phẩm thành viên đã đánh giá).
 */
export function layKetQuaTuVan(idThanhVien: number, k: number): Promise<KetQuaTuVan> {
  return goiApi<KetQuaTuVan>(`/recommend?user_id=${idThanhVien}&k=${k}`);
}
