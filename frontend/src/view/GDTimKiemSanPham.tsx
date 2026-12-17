import ThanhTimKiem, { type TruyVan } from "../chung/ThanhTimKiem";
import AnhSanPham from "../chung/AnhSanPham";
import HopBaoLoi from "../chung/HopBaoLoi";
import KhungTrang from "../chung/KhungTrang";
import { moManHinh } from "../chung/dieuHuong";
import { TEN_LOAI, tenNgam } from "../chung/dinhDang";
import { useTimSanPham } from "../chung/useTimSanPham";
import type { SanPham, ThanhVien } from "../services/kieu";
import { SO_KET_QUA_TOI_DA } from "../services/sanPhamService";
import GDChiTietSanPham from "./GDChiTietSanPham";

/**
 * Tìm kiếm sản phẩm (UC4). Thành phần: inTuKhoa, inLoai, subTim, outsubDanhSachSanPham. Thuộc tính ẩn: thanhVien
 * (null nếu là Khách).
 */
type Props = { thanhVien: ThanhVien | null; truyVan?: TruyVan };

export default function GDTimKiemSanPham({ thanhVien, truyVan }: Props) {
  const { q, ds, loi, dangTim, tim, xoa, thuLai } = useTimSanPham(truyVan);

  return (
    <KhungTrang tieuDe="Tìm kiếm sản phẩm" thanhVien={thanhVien} muc="tim"
      thanhTim={<ThanhTimKiem macDinh={truyVan} tim={tim} khiSua={xoa} dangTim={dangTim} trenTrangTim />}>
      {!q && <p>Nhập từ khóa hoặc chọn loại sản phẩm trên thanh tìm kiếm.</p>}
      {dangTim && <p role="status">Đang tìm sản phẩm...</p>}
      {loi && <HopBaoLoi noiDung={loi} thuLai={thuLai} />}
      {ds && <KetQuaTim ds={ds} chon={(sp) => moManHinh(<GDChiTietSanPham thanhVien={thanhVien} sanPham={sp} goiY={null} />)} />}
    </KhungTrang>
  );
}

function KetQuaTim({ ds, chon }: { ds: SanPham[]; chon: (sp: SanPham) => void }) {
  if (ds.length === 0) return <p>Không có sản phẩm nào khớp từ khóa.</p>;
  return (
    <>
      <p className="ghi-chu">
        {ds.length >= SO_KET_QUA_TOI_DA
          ? `Hiện ${SO_KET_QUA_TOI_DA} sản phẩm đầu tiên. Chọn loại sản phẩm hoặc nhập thêm từ khóa để thu hẹp kết quả.`
          : `${ds.length} sản phẩm.`}
      </p>
      <table className="bang bang-tim" data-tp="outsubDanhSachSanPham">
        <thead>
          <tr>
            <th>Sản phẩm</th>
            <th>Loại</th>
            <th>Ngàm</th>
          </tr>
        </thead>
        <tbody>
          {ds.map((sp) => (
            <tr key={sp.id}>
              <td>
                <button type="button" className="lien-ket" onClick={() => chon(sp)}>
                  <AnhSanPham id={sp.id} />
                  <span>{sp.ten || "(sản phẩm không có tên)"}</span>
                </button>
              </td>
              <td>{TEN_LOAI[sp.loai]}</td>
              <td>{sp.loai === "than" || sp.loai === "ong" ? tenNgam(sp.ngam) : ""}</td>
            </tr>
          ))}
        </tbody>
      </table>
    </>
  );
}
