// Đổi mã trong dữ liệu sang chữ hiển thị. Mã lạ thì hiện nguyên mã.

const TEN_NGAM: Record<string, string> = {
  nikon_f: "Nikon F", nikon_z: "Nikon Z", nikon_1: "Nikon 1", canon_ef: "Canon EF", canon_efs: "Canon EF-S",
  canon_efm: "Canon EF-M", canon_rf: "Canon RF", canon_fd: "Canon FD", sony_e: "Sony E", sony_a: "Sony A",
  mft: "Micro Four Thirds", four_thirds: "Four Thirds", fuji_x: "Fujifilm X", fuji_g: "Fujifilm G",
  pentax_k: "Pentax K", pentax_q: "Pentax Q", samsung_nx: "Samsung NX", leica_m: "Leica M", l_mount: "L-Mount",
  sigma_sa: "Sigma SA", t_mount: "T-mount", m42: "M42", khong_co: "không có ngàm", khong_ro: "chưa xác định",
  nhieu: "nhiều ngàm",
};

const TEN_KHO: Record<string, string> = { ff: "Full-frame", apsc: "APS-C", khac: "khổ khác", khong_ro: "chưa rõ" };

export const TEN_LOAI: Record<string, string> = { than: "thân máy", ong: "ống kính", phu_kien: "phụ kiện", khac: "khác" };

/** Nghĩa của 5 mức tương thích (docs/api_contract.md mục 6.2). */
export const NGHIA_MUC: Record<string, { tom: string; nghia: string; lapDuoc: boolean | null }> = {
  compatible_with: { tom: "Lắp được", nghia: "lắp trực tiếp, đủ khung hình", lapDuoc: true },
  crops_sensor: {
    tom: "Lắp được",
    nghia: "lắp trực tiếp, ống cho cảm biến nhỏ hơn nên ảnh bị cắt khung",
    lapDuoc: true,
  },
  requires_adapter: { tom: "Không lắp trực tiếp được", nghia: "cần ngàm chuyển chính hãng", lapDuoc: false },
  incompatible: { tom: "Không lắp được", nghia: "không lắp được", lapDuoc: false },
  unknown: { tom: "Chưa biết", nghia: "chưa đủ thông tin để biết lắp được hay không", lapDuoc: null },
};

export function tenNgam(ma: string | null | undefined): string {
  if (!ma) return "chưa xác định";
  return TEN_NGAM[ma] ?? ma;
}

export function tenKho(ma: string | null | undefined): string | null {
  if (!ma) return null;
  return TEN_KHO[ma] ?? ma;
}

export function khoangSo(a: number, b: number, donVi: string, tienTo = ""): string {
  return a === b ? `${tienTo}${a}${donVi}` : `${tienTo}${a}–${b}${donVi}`;
}

/** Rút gọn nhãn của danh sách, giữ tên gốc ở tiêu đề và màn hình chi tiết. */
export function tenNgan(ten: string): string {
  const [nhan] = ten.split(/\s+(?:\(Discontinued by Manufacturer\)|\(OLD MODEL\)|Lens with Auto Focus\b|\[Vibration Reduction\]|for SD\d|for Nikon DSLR with\b|Camera Lens - Fixed\b|Ultra-Fast Standard\b|Medium Telephoto Lens for\b)|-water resistant back pack\b/i);
  return /\d/.test(nhan) ? nhan : ten;
}

export function nhanThanMay(ten: string): string {
  const [nhan] = ten.split(/\s+(?:\d+(?:\.\d+)?\s*MP\b|(?:DX|FX)-Format\b|DSLR\b|with\b|4K\b|\(Body Only\)|\(WH\)|\(BK\)|EF-S\s+\d)/i);
  return /\d/.test(nhan) || nhan.split(/\s+/).length >= 3 ? nhan : ten;
}

/** Ngày của thời điểm ISO theo giờ UTC (thời điểm đánh giá trong dữ liệu lưu theo UTC), vd 09/04/2005. */
export function ngay(iso: string): string {
  return new Date(iso).toLocaleDateString("vi-VN", { timeZone: "UTC", day: "2-digit", month: "2-digit", year: "numeric" });
}
