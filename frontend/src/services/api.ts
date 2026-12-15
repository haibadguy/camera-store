// Gọi HTTP tới backend Spring Boot. Lỗi của backend có dạng chung {"error": {"code", "message", "details"}}
// (hợp đồng mục 7); câu hiện cho người dùng chọn theo mã lỗi, không hiện message kỹ thuật của backend.

export const API_URL = (import.meta.env.VITE_API_URL ?? "http://localhost:8080/api").replace(/\/$/, "");
const THOI_GIAN_CHO_MS = 10_000;

const CAU_THEO_MA_LOI: Record<string, string> = {
  LOGIN_FAILED: "Tên đăng nhập hoặc mật khẩu không đúng.",
  USER_NOT_FOUND: "Không tìm thấy thành viên này.",
  ITEM_NOT_FOUND: "Không tìm thấy sản phẩm này.",
  NOT_A_BODY: "Sản phẩm đã chọn không phải thân máy.",
  NOT_A_LENS: "Sản phẩm đã chọn không phải ống kính.",
  PAIR_NOT_IN_MATRIX: "Cặp thân máy và ống kính này không có trong bảng tương thích, hệ thống không xếp mức.",
  INVALID_PARAM: "Dữ liệu nhập chưa hợp lệ.",
  MODEL_SERVICE_UNAVAILABLE: "Dịch vụ gợi ý đang tạm dừng, thử lại sau.",
  MODEL_SERVICE_TIMEOUT: "Dịch vụ gợi ý phản hồi chậm, thử lại sau.",
  MODEL_SERVICE_ERROR: "Dịch vụ gợi ý tạm lỗi, thử lại sau.",
  MODEL_SERVICE_BAD_RESPONSE: "Dịch vụ gợi ý trả dữ liệu chưa đúng, thử lại sau.",
  DATABASE_ERROR: "Không đọc được cơ sở dữ liệu, thử lại sau.",
};

/** Lỗi khi gọi backend: ma là mã lỗi của backend (hoặc NETWORK_ERROR, TIMEOUT, BAD_RESPONSE phía trình duyệt). */
export class LoiApi extends Error {
  constructor(
    readonly ma: string,
    readonly trangThai: number,
    message: string,
    readonly chiTiet: Record<string, unknown> = {},
  ) {
    super(message);
  }
}

type ThanLoi = { error?: { code?: string; details?: Record<string, unknown> } };

export async function goiApi<T>(duongDan: string, tuyChon: RequestInit = {}): Promise<T> {
  const huy = new AbortController();
  const hen = setTimeout(() => huy.abort(), THOI_GIAN_CHO_MS);
  let phanHoi: Response;
  try {
    phanHoi = await fetch(`${API_URL}${duongDan}`, { ...tuyChon, signal: huy.signal });
  } catch {
    clearTimeout(hen);
    if (huy.signal.aborted) throw new LoiApi("TIMEOUT", 0, "Máy chủ phản hồi chậm, thử lại sau.");
    throw new LoiApi("NETWORK_ERROR", 0, "Không kết nối được máy chủ, thử lại sau.");
  }
  let than: unknown = null;
  try {
    than = await phanHoi.json();
  } catch {
    than = null;
  } finally {
    clearTimeout(hen);
  }
  if (!phanHoi.ok) {
    const loi = (than as ThanLoi | null)?.error;
    const ma = loi?.code ?? "HTTP_ERROR";
    throw new LoiApi(ma, phanHoi.status, CAU_THEO_MA_LOI[ma] ?? "Có lỗi, thử lại sau.", loi?.details ?? {});
  }
  if (than === null) throw new LoiApi("BAD_RESPONSE", phanHoi.status, "Máy chủ trả dữ liệu chưa đúng, thử lại sau.");
  return than as T;
}

/** Câu báo lỗi cho người dùng từ một lỗi bất kỳ. */
export function cauBaoLoi(loi: unknown): string {
  return loi instanceof LoiApi ? loi.message : "Có lỗi, thử lại sau.";
}
