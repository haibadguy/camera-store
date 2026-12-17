import { useCallback, useEffect, useState } from "react";
import AnhSanPham from "../chung/AnhSanPham";
import HopBaoLoi from "../chung/HopBaoLoi";
import KhungTrang from "../chung/KhungTrang";
import { moManHinh } from "../chung/dieuHuong";
import { ngay, nhanThanMay, TEN_LOAI, tenNgam } from "../chung/dinhDang";
import { cauBaoLoi } from "../services/api";
import { layDanhGiaCuaThanhVien } from "../services/danhGiaService";
import type { DanhGia, ThanhVien } from "../services/kieu";
import GDChiTietSanPham from "./GDChiTietSanPham";

/**
 * Xem lịch sử đánh giá (UC3). Thành phần: outsubDanhSachDanhGia. Thuộc tính ẩn: thanhVien. Thân máy trong lịch sử
 * chính là các thân dùng để lọc ống kính khi tư vấn (chế độ mặc định: cả lịch sử).
 */
export default function GDLichSuDanhGia({ thanhVien }: { thanhVien: ThanhVien }) {
  const [ds, setDs] = useState<DanhGia[] | null>(null);
  const [loi, setLoi] = useState<string | null>(null);

  const tai = useCallback(() => {
    setLoi(null);
    layDanhGiaCuaThanhVien(thanhVien.id).then(setDs, (err) => setLoi(cauBaoLoi(err)));
  }, [thanhVien.id]);

  useEffect(tai, [tai]);

  const than = (ds ?? []).filter((d) => d.san_pham.loai === "than");
  const duDuLieu = than.every((d) => d.san_pham.trong_ma_tran);
  return (
    <KhungTrang tieuDe="Lịch sử đánh giá" thanhVien={thanhVien} muc="lich-su">
      {!ds && !loi && <p role="status">Đang lấy lịch sử đánh giá...</p>}
      {loi && <HopBaoLoi noiDung={loi} thuLai={tai} />}
      {ds && (
        <>
          <section className="than-loc">
            <h2>Thân máy trong lịch sử đánh giá ({than.length})</h2>
            {than.length === 0 ? (
              <p>Lịch sử chưa có thân máy nào, nên khi tư vấn hệ thống không ẩn ống kính nào.</p>
            ) : (
              <ul className="danh-sach-than">
                {than.map((d) => (
                  <li key={d.id}>
                    <AnhSanPham id={d.san_pham.id} />
                    <strong title={d.san_pham.ten}>{nhanThanMay(d.san_pham.ten)}</strong>
                    <span className="thong-so">
                      Mã {d.san_pham.id} · Ngàm {tenNgam(d.san_pham.ngam)}
                      {d.san_pham.trong_ma_tran ? "" : " · chưa có trong bảng tương thích"}
                    </span>
                  </li>
                ))}
              </ul>
            )}
            {!duDuLieu && <p className="ghi-chu">Có thân máy chưa có trong bảng tương thích nên hệ thống chưa lọc ống kính.</p>}
          </section>
          <h2>{ds.length} sản phẩm đã đánh giá</h2>
          <table className="bang bang-lich-su" data-tp="outsubDanhSachDanhGia">
            <thead>
              <tr>
                <th>STT</th>
                <th>Sản phẩm</th>
                <th>Loại</th>
                <th>Số sao</th>
                <th>Ngày đánh giá</th>
              </tr>
            </thead>
            <tbody>
              {ds.map((d, i) => (
                <tr key={d.id} className={d.san_pham.loai === "than" ? "dong-than" : undefined}>
                  <td>{i + 1}</td>
                  <td>
                    <button type="button" className="lien-ket"
                      onClick={() => moManHinh(<GDChiTietSanPham thanhVien={thanhVien} sanPham={d.san_pham} goiY={null} />)}>
                      {d.san_pham.ten || "(sản phẩm không có tên)"}
                    </button>
                  </td>
                  <td>
                    {TEN_LOAI[d.san_pham.loai]}
                    {d.san_pham.loai === "than" && (
                      <span className="ghi-chu-loc"><i className="fa fa-filter" aria-hidden="true" /> {duDuLieu ? "Dùng để lọc ống kính" : "Chưa lọc ống kính"}</span>
                    )}
                  </td>
                  <td className="sao" aria-label={`${d.so_sao} sao`}>{"★".repeat(d.so_sao)}{"☆".repeat(5 - d.so_sao)}</td>
                  <td>{ngay(d.thoi_diem)}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </>
      )}
    </KhungTrang>
  );
}
