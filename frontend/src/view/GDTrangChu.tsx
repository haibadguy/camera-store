import { useEffect, useRef, useState } from "react";
import AnhSanPham from "../chung/AnhSanPham";
import KhungTrang from "../chung/KhungTrang";
import HopBaoLoi from "../chung/HopBaoLoi";
import { moManHinh } from "../chung/dieuHuong";
import { tenNgam, tenKho, tenNgan } from "../chung/dinhDang";
import { cauBaoLoi } from "../services/api";
import type { ChiTietSanPham, LoaiSanPham, ThanhVien } from "../services/kieu";
import { layChiTiet } from "../services/sanPhamService";
import GDChiTietSanPham from "./GDChiTietSanPham";
import GDTimKiemSanPham from "./GDTimKiemSanPham";

const danhMuc: { loai: LoaiSanPham; ten: string; anh: number }[] = [
  { loai: "than", ten: "Thân máy", anh: 9022 },
  { loai: "ong", ten: "Ống kính", anh: 15485 },
  { loai: "phu_kien", ten: "Phụ kiện", anh: 13454 },
];

// Chỉ chọn vị trí trưng bày. Tên, loại và thông số lấy từ CSDL qua Spring Boot.
const maTrungBay = [9022, 13212, 13448, 13454, 24837, 15485, 7817];

// Các màn hình khách và thành viên dùng chung danh mục công khai trong một lần mở trang.
const danhMucChung = new Map<number, Promise<ChiTietSanPham>>();
function taiSanPham(id: number) {
  const daTai = danhMucChung.get(id);
  if (daTai) return daTai;
  const yeuCau = layChiTiet(id).catch((err) => {
    danhMucChung.delete(id);
    throw err;
  });
  danhMucChung.set(id, yeuCau);
  return yeuCau;
}

export function DanhMuc({ thanhVien }: { thanhVien: ThanhVien | null }) {
  const ke = useRef<HTMLDivElement>(null);
  const [ds, setDs] = useState<ChiTietSanPham[] | null>(null);
  const [loi, setLoi] = useState("");
  const [dangTai, setDangTai] = useState(true);
  const [lanTai, setLanTai] = useState(0);
  const [loc, setLoc] = useState<LoaiSanPham | "">("");

  useEffect(() => {
    let huy = false;
    setLoi("");
    setDangTai(true);
    Promise.allSettled(maTrungBay.map(taiSanPham)).then((ketQua) => {
      if (huy) return;
      const ds = ketQua.flatMap((k) => k.status === "fulfilled" ? [k.value] : []);
      setDs(ds);
      setDangTai(false);
      const loi = ketQua.find((k) => k.status === "rejected");
      if (loi) setLoi(ds.length ? `Chưa tải được ${ketQua.length - ds.length} sản phẩm.` : cauBaoLoi(loi.reason));
    });
    return () => { huy = true; };
  }, [lanTai]);

  const hienThi = ds?.filter((sp) => !loc || sp.type === loc) ?? [];
  function chuyen(huong: 1 | -1) {
    const hang = ke.current;
    if (!hang || hang.children.length < 2) return;
    const buoc = hang.children[1].getBoundingClientRect().left - hang.children[0].getBoundingClientRect().left;
    const cuoi = hang.scrollWidth - hang.clientWidth;
    const viTri = Math.round(hang.scrollLeft / buoc) * buoc + huong * buoc;
    hang.scrollTo({ left: viTri > cuoi + 1 ? 0 : viTri < 0 ? cuoi : viTri });
  }

  return (
    <>
      <div className="shops">
        {danhMuc.map(({ loai, ten, anh }) => (
          <button className="shop" key={loai} onClick={() => moManHinh(
            <GDTimKiemSanPham thanhVien={thanhVien} truyVan={{ tuKhoa: "", loai }} />
          )}>
            <span className="shop-img"><AnhSanPham id={anh} /></span>
            <span className="shop-body">
              <strong>{ten}</strong>
              <span className="cta-btn">Xem tất cả <i className="fa fa-arrow-circle-right" aria-hidden="true" /></span>
            </span>
          </button>
        ))}
      </div>
      <div className="section-title">
        <h2>Sản phẩm</h2>
        <div className="section-nav">
          {[{ loai: "" as const, ten: "Tất cả" }, ...danhMuc].map(({ loai, ten }) => (
            <button key={loai} aria-pressed={loc === loai} onClick={() => { setLoc(loai); ke.current?.scrollTo({ left: 0, behavior: "instant" }); }}>{ten}</button>
          ))}
        </div>
        {hienThi.length > 2 && (
          <div className={hienThi.length > 4 ? "shelf-nav" : "shelf-nav small-only"}>
            <button aria-label="Sản phẩm trước" onClick={() => chuyen(-1)}><i className="fa fa-angle-left" aria-hidden="true" /></button>
            <button aria-label="Sản phẩm sau" onClick={() => chuyen(1)}><i className="fa fa-angle-right" aria-hidden="true" /></button>
          </div>
        )}
      </div>
      {dangTai && <p role="status">Đang lấy thông tin sản phẩm...</p>}
      {loi && <HopBaoLoi noiDung={loi} thuLai={() => setLanTai(lanTai + 1)} />}
      <div className="products" ref={ke}>
        {hienThi.map((sp) => (
          <button key={sp.item_id} className="product" onClick={() => moManHinh(
            <GDChiTietSanPham thanhVien={thanhVien} sanPham={{ id: sp.item_id, ten: sp.title }} goiY={null} />
          )}>
            <span className="product-img"><AnhSanPham id={sp.item_id} /></span>
            <span className="product-body">
              <span className="product-category">{sp.type_label} · Mã {sp.item_id}</span>
              <strong className="product-name" title={sp.title}>{tenNgan(sp.title)}</strong>
              {(sp.type === "than" || sp.type === "ong") ? (
                <span className="product-spec">{[tenNgam(sp.mount), tenKho(sp.khung)].filter(Boolean).join(" · ")}</span>
              ) : <span className="product-spec">ASIN {sp.asin}</span>}
            </span>
            <span className="product-link"><i className="fa fa-eye" aria-hidden="true" /> Xem chi tiết</span>
          </button>
        ))}
      </div>
    </>
  );
}

export default function GDTrangChu() {
  return (
    <KhungTrang tieuDe="Trang chủ" muc="trang-chu">
      <DanhMuc thanhVien={null} />
    </KhungTrang>
  );
}
