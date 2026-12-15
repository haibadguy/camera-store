// chup_anh_quyen.mjs -- Chụp ảnh giao diện cho quyển (chương 3). Viết 12/12/2026; viết lại 15/12/2026 cho 10 lớp giao
// diện GD… (quyết định điều phối 15/12 mục 4.3), độ phân giải 200% (deviceScaleFactor 2: khung nhìn 1280 x 800 điểm,
// ảnh 2560 điểm ảnh chiều ngang). Edge có sẵn (Playwright, channel msedge), chụp cả trang (fullPage); GDGoiY dài nên
// thêm ảnh "phan_dau" chỉ khung nhìn đầu trang. Script chỉ lái trình duyệt; bật / tắt FastAPI, Spring, Vite là việc
// của ai/service/chup_anh_quyen.py.
//
//   node tools/demo_e2e/chup_anh_quyen.mjs --phase up   --web <Vite> --api <Spring /api> --out <thư mục>
//   node tools/demo_e2e/chup_anh_quyen.mjs --phase down --web <Vite> --api <Spring /api> --out <thư mục>
//
// phase up  : MD2 (Khách): GDTrangChu -> GDTimKiemSanPham ("nikon 35mm 1.8g", ống kính); GDChonThanMay ("d3100") ->
//             GDChonOngKinh (thân 9022, "nikon 35mm 1.8g") -> GDKetQuaTuongThich (ống 13212). MD1, MD3 (Thành viên
//             tv409): GDDangNhap (đã điền) -> GDChinhThanhVien -> GDGoiY -> GDChiTietSanPham (gợi ý đầu tiên có câu giải
//             thích) -> GDLichSuDanhGia. Thêm GDDangNhap sai mật khẩu (hộp báo lỗi).
// phase down: FastAPI đã tắt, Spring vẫn chạy: tv409 đăng nhập, GDGoiY hiện hộp báo lỗi.
// Mỗi ảnh kiểm: tiêu đề màn hình đúng lớp, không còn [role=status]; ảnh thường: có đủ thành phần (data-tp) của lớp theo
// bảng 4.3, không có hộp báo lỗi; ảnh trạng thái lỗi (sai mật khẩu, dịch vụ tắt): hộp báo lỗi đúng câu mong đợi (khi
// lỗi, màn hình không hiện các thành phần đầu ra nên không kiểm thành phần). Ghi ảnh vào <out>/screens/<Lớp>.png, nội dung kiểm vào <out>/chup_<phase>.json.

import { chromium } from "playwright-core";
import { mkdirSync, writeFileSync } from "node:fs";
import { join } from "node:path";

const args = Object.fromEntries(
  process.argv.slice(2).reduce((acc, x, i, a) => (x.startsWith("--") ? [...acc, [x.slice(2), a[i + 1]]] : acc), []),
);
const { phase, web, api, out } = args;
if (!phase || !web || !api || !out) throw new Error("thiếu --phase / --web / --api / --out");
const screens = join(out, "screens");
mkdirSync(screens, { recursive: true });
const log = (s) => console.log(s);
const MAT_KHAU = "camera2026";

// Bảng 4.3: tiêu đề màn hình (h1 trong code) và thành phần pha phân tích (data-tp) của từng lớp
const LOP = {
  GDTrangChu: { h1: "Trang chủ", tp: ["subTimKiem", "subKiemTraLapDuoc", "subDangNhap"] },
  GDTimKiemSanPham: { h1: "Tìm kiếm sản phẩm", tp: ["inTuKhoa", "inLoai", "subTim", "outsubDanhSachSanPham"] },
  GDChiTietSanPham: { h1: "Chi tiết sản phẩm", tp: ["outSanPham", "outCauGiaiThich", "subQuayLai"] },
  GDDangNhap: { h1: "Đăng nhập", tp: ["inTenDangNhap", "inMatKhau", "subDangNhap"] },
  GDChinhThanhVien: { h1: "Trang chính thành viên",
                      tp: ["outTenDangNhap", "subXemGoiY", "subXemLichSu", "subTimKiem", "subKiemTraLapDuoc", "subDangXuat"] },
  GDGoiY: { h1: "Sản phẩm được tư vấn", tp: ["outThanMay", "outSoOngBiAn", "outsubDanhSachGoiY"] },
  GDLichSuDanhGia: { h1: "Lịch sử đánh giá", tp: ["outsubDanhSachDanhGia"] },
  GDChonThanMay: { h1: "Kiểm tra ống kính lắp được: chọn thân máy", tp: ["inTuKhoa", "subTim", "outsubDanhSachThanMay"] },
  GDChonOngKinh: { h1: "Kiểm tra ống kính lắp được: chọn ống kính",
                   tp: ["outThanMay", "inTuKhoa", "subTim", "outsubDanhSachOngKinh"] },
  GDKetQuaTuongThich: { h1: "Kết quả kiểm tra ống kính lắp được",
                        tp: ["outThanMay", "outOngKinh", "outMucTuongThich", "outLuat", "subKiemTraTiep"] },
};
const HIEN = "#root > div:not([hidden])";
const res = { phase, web, api, shots: [], console_errors: [], checks: {} };

const browser = await chromium.launch({ channel: "msedge", headless: true });
res.browser = `msedge ${browser.version()}`;
const page = await browser.newPage({ viewport: { width: 1280, height: 800 }, deviceScaleFactor: 2 });
res.viewport = { ...page.viewportSize(), deviceScaleFactor: 2 };
page.on("console", (m) => { if (m.type() === "error") res.console_errors.push(m.text()); });
page.on("pageerror", (e) => res.console_errors.push(`pageerror: ${e.message}`));

// Chờ màn hình xong việc (như hop_den.mjs): không còn yêu cầu /api/ đang bay, không còn [role=status], không còn nút
// bị khóa, giữ 300 ms
let dangBay = 0;
const laApi = (r) => new URL(r.url()).pathname.startsWith("/api/");
page.on("request", (r) => { if (laApi(r)) dangBay += 1; });
page.on("requestfinished", (r) => { if (laApi(r)) dangBay -= 1; });
page.on("requestfailed", (r) => { if (laApi(r)) dangBay -= 1; });
const ranh = () => page.evaluate((sel) => {
  const r = document.querySelector(sel);
  return !!r && !r.querySelector("[role=status]") && ![...r.querySelectorAll("button")].some((x) => x.disabled);
}, HIEN);
const cho = async () => {
  await page.waitForTimeout(150);
  const t0 = Date.now();
  let ranhTu = null;
  while (Date.now() - t0 < 15000) {
    if (dangBay === 0 && (await ranh())) {
      ranhTu ??= Date.now();
      if (Date.now() - ranhTu >= 300) return;
    } else {
      ranhTu = null;
    }
    await page.waitForTimeout(50);
  }
  throw new Error("quá 15 s màn hình chưa xong việc");
};
const man = () => page.locator(HIEN);
const tp = (ten) => man().locator(`[data-tp=${ten}]`);
const bam = async (ten) => { await tp(ten).click(); await cho(); };
const tieuDe = async (api_) => (await fetch(`${api}/items/${api_}`).then((r) => r.json())).title.trim();

/** Bấm mục (nút) đầu tiên trong danh sách data-tp = ds có <strong> đúng bằng tên sản phẩm id. */
async function chonMuc(ds, id) {
  const ten = await tieuDe(id);
  const muc = tp(ds).locator("li").filter({ has: page.locator("strong", { hasText: ten }) });
  if ((await muc.count()) < 1) throw new Error(`không thấy sản phẩm ${id} (${ten}) trong ${ds}`);
  await muc.first().locator("button").first().click();
  await cho();
}

async function shot(lop, ten = lop, { phanDau = false, baoLoi = null } = {}) {
  await cho();
  const kiem = await page.evaluate((sel) => {
    const r = document.querySelector(sel);
    return { h1: r.querySelector("h1")?.innerText.trim() ?? null,
             tp: [...new Set([...r.querySelectorAll("[data-tp]")].map((e) => e.getAttribute("data-tp")))],
             bao_loi: r.querySelector(".hop-bao-loi p")?.innerText.trim() ?? null,
             dang_tai: !!r.querySelector("[role=status]") };
  }, HIEN);
  const thieu = LOP[lop].tp.filter((t) => !kiem.tp.includes(t));
  const dung = kiem.h1 === LOP[lop].h1 && !kiem.dang_tai
    && (baoLoi === null ? thieu.length === 0 && kiem.bao_loi === null : kiem.bao_loi === baoLoi);
  const file = `${ten}.png`;
  await page.screenshot({ path: join(screens, file), fullPage: true });
  const muc = { file, lop, ...kiem, thieu_thanh_phan: thieu, bao_loi_mong_doi: baoLoi, dung };
  if (phanDau) {
    muc.phan_dau = `${ten}_phan_dau.png`;
    await page.evaluate(() => window.scrollTo(0, 0));
    await page.screenshot({ path: join(screens, muc.phan_dau), fullPage: false });
  }
  res.shots.push(muc);
  res.checks[ten] = dung;
  log(`  ${dung ? "ĐÚNG" : "SAI"} ${file}${muc.phan_dau ? " + " + muc.phan_dau : ""}: h1 "${kiem.h1}", thiếu thành phần ` +
      `${JSON.stringify(thieu)}${kiem.bao_loi ? `, hộp báo lỗi "${kiem.bao_loi}"` : ""}`);
}

async function dangNhap(ten, matKhau, chupTruoc = false) {
  await page.goto(web);
  await cho();
  await bam("subDangNhap");
  await tp("inTenDangNhap").fill(ten);
  await tp("inMatKhau").fill(matKhau);
  if (chupTruoc) await shot("GDDangNhap");
  await bam("subDangNhap");
}

try {
  if (phase === "up") {
    log("MD2 và tìm kiếm (Khách)");
    await page.goto(web);
    await cho();
    await shot("GDTrangChu");
    await bam("subTimKiem");
    await tp("inTuKhoa").fill("nikon 35mm 1.8g");
    await tp("inLoai").selectOption("ong");
    await bam("subTim");
    await shot("GDTimKiemSanPham");
    await page.goto(web);
    await cho();
    await bam("subKiemTraLapDuoc");
    await tp("inTuKhoa").fill("d3100");
    await bam("subTim");
    await shot("GDChonThanMay");
    await chonMuc("outsubDanhSachThanMay", 9022);
    await tp("inTuKhoa").fill("nikon 35mm 1.8g");
    await bam("subTim");
    await shot("GDChonOngKinh");
    await chonMuc("outsubDanhSachOngKinh", 13212);
    await shot("GDKetQuaTuongThich");

    log("MD1, MD3 (Thành viên tv409)");
    await dangNhap("tv409", MAT_KHAU, true);
    await shot("GDChinhThanhVien");
    await bam("subXemGoiY");
    await shot("GDGoiY", "GDGoiY", { phanDau: true });
    const lis = tp("outsubDanhSachGoiY").locator(":scope > li");
    let vt = 0;
    for (let i = 0; i < (await lis.count()); i++) {
      if (await lis.nth(i).locator("blockquote").count()) { vt = i; break; }
    }
    await lis.nth(vt).getByRole("button", { name: "Xem chi tiết" }).click();
    await cho();
    await shot("GDChiTietSanPham");
    await bam("subQuayLai");
    await bam("subQuayLai");
    await bam("subXemLichSu");
    await shot("GDLichSuDanhGia");

    log("đăng nhập sai mật khẩu");
    await dangNhap("tv409", "sai-mat-khau");
    await shot("GDDangNhap", "GDDangNhap_sai_mat_khau", { baoLoi: "Tên đăng nhập hoặc mật khẩu không đúng." });
  } else {
    log("FastAPI đã tắt: tv409 xem sản phẩm được tư vấn");
    await dangNhap("tv409", MAT_KHAU);
    await bam("subXemGoiY");
    await shot("GDGoiY", "GDGoiY_dich_vu_tat", { baoLoi: "Dịch vụ gợi ý đang tạm dừng, thử lại sau." });
  }
} finally {
  res.no_console_error_except_http = res.console_errors.every((t) => t.includes("Failed to load resource"));
  log(`lỗi console: ${JSON.stringify(res.console_errors)}`);
  await browser.close();
  writeFileSync(join(out, `chup_${phase}.json`), JSON.stringify(res, null, 2), "utf8");
  log(`KẾT QUẢ ${phase}: ${JSON.stringify(res.checks)}`);
}
