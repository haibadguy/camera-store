import { useEffect, useState } from "react";
import { cauBaoLoi } from "../services/api";
import type { SanPham } from "../services/kieu";
import { timKiem } from "../services/sanPhamService";
import type { TruyVan } from "./ThanhTimKiem";

// Kết quả chỉ thuộc về lần gửi hiện tại. Sửa từ khóa hoặc loại sẽ vô hiệu hóa cả phản hồi đang về.
export function useTimSanPham(macDinh?: TruyVan) {
  const [q, setQ] = useState(macDinh);
  const [ketQua, setKetQua] = useState<{ q: TruyVan; ds?: SanPham[]; loi?: string }>();
  useEffect(() => {
    if (!q) return;
    let huy = false;
    timKiem(q.tuKhoa, q.loai || null).then(
      (ds) => { if (!huy) setKetQua({ q, ds }); },
      (err) => { if (!huy) setKetQua({ q, loi: cauBaoLoi(err) }); },
    );
    return () => { huy = true; };
  }, [q]);

  const hienTai = ketQua?.q === q ? ketQua : undefined;
  return {
    q, ds: hienTai?.ds, loi: hienTai?.loi, dangTim: !!q && !hienTai,
    tim: setQ, xoa: () => setQ(undefined), thuLai: () => q && setQ({ ...q }),
  };
}
