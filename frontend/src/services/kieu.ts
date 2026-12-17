// Kiểu dữ liệu nhận từ backend Spring Boot (docs/api_contract.md 1.4). Tên trường là tên JSON (snake_case): thực thể
// đọc từ CSDL theo tên thuộc tính của lớp model (vd ten_dang_nhap), /api/recommend và /api/items giữ tên của hợp đồng
// 1.3 (vd item_id, title).

/** Thực thể ThanhVien (POST /api/login). */
export type ThanhVien = { id: number; ten_dang_nhap: string };

export type LoaiSanPham = "than" | "ong" | "phu_kien" | "khac";

export type MucDichChup = { id: number; ma: string; ten: string };

/** Thực thể SanPham (/api/products, trong DanhGia, TuongThich). Trường của ThanMay, OngKinh chỉ có ở loại tương ứng. */
export type SanPham = {
  id: number;
  asin: string;
  ten: string;
  loai: LoaiSanPham;
  ngam: string | null;
  kho_cam_bien: string | null;
  nguon_ngam: string | null;
  danh_muc: string;
  trong_ma_tran: boolean;
  la_may_phim?: boolean;
  so_ong_lap_duoc?: number;
  ngam_khong_chac?: boolean;
  tieu_cu_nho_nhat?: number | null;
  tieu_cu_lon_nhat?: number | null;
  khau_do_tai_tieu_cu_nho_nhat?: number | null;
  khau_do_tai_tieu_cu_lon_nhat?: number | null;
  danh_sach_muc_dich?: MucDichChup[];
};

/** /api/items/{id}: chi tiết sản phẩm, JSON giữ như hợp đồng 1.3 mục 5 (đọc từ CSDL). */
export type ChiTietSanPham = {
  item_id: number;
  asin: string;
  title: string;
  type: LoaiSanPham;
  type_label: string;
  mount: string | null;
  khung: string | null;
  may_phim: boolean;
  mount_uncertain: boolean;
  mount_source: string | null;
  categories: string;
  in_matrix: boolean;
  focal_mm: { min: number; max: number } | null;
  max_aperture_f: { at_min_focal: number; at_max_focal: number } | null;
  usecases: string[];
  usecases_label: string[];
  n_lenses_m1?: number;
};

/** Thực thể DanhGia (/api/users/{id}/reviews). thoi_diem dạng ISO 8601, giờ UTC. */
export type DanhGia = { id: number; thanh_vien: ThanhVien; san_pham: SanPham; so_sao: number; thoi_diem: string };

/** Thực thể TuongThich (/api/compatibility): một ô của ma trận M. */
export type TuongThich = { id: number; than_may: SanPham; ong_kinh: SanPham; muc: string; ma_luat: string | null };

/** Câu giải thích của một gợi ý (hợp đồng 1.3 mục 4.3). text giữ nguyên văn như Recommendation Service trả về. */
export type CauGiaiThich = {
  text: string;
  b_star: number;
  candidate_bodies: number[];
  rho: string;
  c_star: string | null;
  b_star_source: "train" | "val" | "test" | null;
  verified: boolean;
  errors: string[];
};

/** Một gợi ý trong /api/recommend. explanation null: sản phẩm không có câu giải thích. */
export type GoiY = {
  rank: number;
  item_id: number;
  asin: string;
  title: string;
  type: LoaiSanPham;
  type_label: string;
  score: number;
  explanation: CauGiaiThich | null;
};

/** Thân máy dịch vụ dùng cho mặt nạ (trường bodies của /api/recommend, hợp đồng 1.4). */
export type ThanMayDungDeLoc = {
  item_id: number;
  asin: string;
  title: string;
  mount: string | null;
  khung: string | null;
  may_phim: boolean;
  in_matrix: boolean;
  n_lenses_m1: number;
  source: "train" | "val" | "test";
};

/** /api/recommend: kết quả tư vấn (hợp đồng 1.3 mục 4.2, thêm bodies). */
export type KetQuaTuVan = {
  user_id: number;
  k: number;
  exclude: "all_history" | "train_val";
  has_bodies: boolean;
  n_bodies: number;
  items: GoiY[];
  mask: {
    rule: string;
    n_lenses_blocked: number;
    n_blocked_in_topk_before_mask: number;
    blocked_in_topk_before_mask: Array<Pick<GoiY, "item_id" | "asin" | "title" | "type" | "type_label">>;
  };
  bodies: ThanMayDungDeLoc[];
};
