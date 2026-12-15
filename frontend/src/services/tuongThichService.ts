import { goiApi } from "./api";
import type { TuongThich } from "./kieu";

/** UC5. TuongThichController GET /api/compatibility (TuongThichDAO.kiemTra). Cặp ngoài M: LoiApi PAIR_NOT_IN_MATRIX. */
export function kiemTra(idThanMay: number, idOngKinh: number): Promise<TuongThich> {
  return goiApi<TuongThich>(`/compatibility?body_id=${idThanMay}&lens_id=${idOngKinh}`);
}
