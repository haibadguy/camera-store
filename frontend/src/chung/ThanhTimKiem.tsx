import { useState } from "react";
import { TEN_LOAI } from "./dinhDang";
import type { LoaiSanPham } from "../services/kieu";

export type TruyVan = { tuKhoa: string; loai: LoaiSanPham | "" };

type Props = {
  macDinh?: TruyVan;
  tim: (q: TruyVan) => void;
  khiSua?: () => void;
  dangTim?: boolean;
  trenTrangTim?: boolean;
};

export default function ThanhTimKiem({ macDinh, tim, khiSua, dangTim, trenTrangTim }: Props) {
  const [tuKhoa, setTuKhoa] = useState(macDinh?.tuKhoa ?? "");
  const [loai, setLoai] = useState<TruyVan["loai"]>(macDinh?.loai ?? "");
  return (
    <form role="search" onChange={khiSua} onSubmit={(e) => { e.preventDefault(); tim({ tuKhoa: tuKhoa.trim(), loai }); }}>
      <select className="input-select" aria-label="Loại" data-tp={trenTrangTim ? "inLoai" : undefined}
        value={loai} onChange={(e) => setLoai(e.target.value as TruyVan["loai"])}>
        <option value="">Tất cả loại</option>
        {Object.entries(TEN_LOAI).map(([ma, ten]) => <option key={ma} value={ma}>{ten}</option>)}
      </select>
      <input className="input" type="search" aria-label="Từ khóa trong tên" placeholder="Tìm kiếm sản phẩm"
        data-tp={trenTrangTim ? "inTuKhoa" : undefined} value={tuKhoa} onChange={(e) => setTuKhoa(e.target.value)} />
      <button className="search-btn" type="submit" data-tp={trenTrangTim ? "subTim" : undefined} disabled={dangTim}>
        <i className="fa fa-search" aria-hidden="true" /><span>Tìm</span>
      </button>
    </form>
  );
}
