// hop_den.mjs -- Lái giao diện trên trình duyệt thật (Edge có sẵn, Playwright) cho kiểm thử hộp đen. Script chỉ làm
// đúng các bước được giao và ghi lại những gì hiện trên màn hình sau mỗi bước, kèm ảnh. Bật / tắt dịch vụ, in dữ liệu
// CSDL, tính kết quả mong đợi và so sánh là việc của tools/kiem_thu/hop_den.py.
//
//   node tools/demo_e2e/hop_den.mjs --web http://127.0.0.1:5173 --ca <tệp JSON các ca> --out <thư mục>
//
// Tệp các ca: [{ "ma": "HD1", "buoc": [ { "lam": ..., ... }, ... ] }, ...]. Các việc ("lam"):
//   mo_trang                       mở trang chủ (địa chỉ --web)
//   bam      tp                    bấm thành phần data-tp = tp của màn hình đang hiện
//   nhap     o: {tp: giá trị}, bam: tp     điền các ô rồi bấm
//   bam_muc  muc, khop: {bộ chọn con: chữ}, nut     bấm (nút con "nut" của) mục đầu tiên trong danh sách "muc" có
//                                                  chữ của mọi bộ chọn con đúng bằng giá trị cho trước
// Kết quả: <out>/thuc_te.json, ảnh <out>/anh/<mã ca>_<số bước>.png.

import { chromium } from "playwright-core";
import { mkdirSync, readFileSync, writeFileSync } from "node:fs";
import { join } from "node:path";

const args = Object.fromEntries(
  process.argv.slice(2).reduce((acc, x, i, a) => (x.startsWith("--") ? [...acc, [x.slice(2), a[i + 1]]] : acc), []),
);
const { web, ca, out } = args;
if (!web || !ca || !out) throw new Error("thiếu --web / --ca / --out");
const anh = join(out, "anh");
mkdirSync(anh, { recursive: true });
const cacCa = JSON.parse(readFileSync(ca, "utf-8"));

// Màn hình đang hiện: App để mọi màn hình đã mở trong trang, chỉ màn hình trên cùng không có thuộc tính hidden.
const HIEN = "#root > div:not([hidden])";

/** Đọc nội dung màn hình đang hiện (chạy trong trang). */
function docManHinh(HIEN) {
  const r = document.querySelector(HIEN);
  const t = (el) => (el ? el.innerText.trim() : null);
  const tat = (sel) => [...r.querySelectorAll(sel)];
  const chuRieng = (el) => (el ? [...el.childNodes].filter((n) => n.nodeType === 3).map((n) => n.textContent).join("").trim() : null);
  const mucH2 = r.querySelector("[data-tp=outMucTuongThich]");
  const soDanhGia = tat("h2").map((h) => h.innerText.trim()).find((s) => s.endsWith("sản phẩm đã đánh giá")) ?? null;
  // Nút nghiệp vụ trải trên header, menu và thân trang. Đọc theo thứ tự DOM.
  const nut = r.querySelector("[data-tp=subQuayLai]")
    ? "button[data-tp=subQuayLai], main button.nut-chinh, main button.nut-phu"
    : "button[data-tp]";
  return {
    tieu_de: t(r.querySelector("h1")),
    nguoi_dung: t(r.querySelector(".nguoi-dung")),
    nut: tat(nut).map((b) => b.innerText.trim()).filter((s) => s && s !== "Xem chi tiết"),
    o_nhap: tat("label").map((l) => l.innerText.trim()),
    bao_loi: t(r.querySelector(".hop-bao-loi p")),
    ten_dang_nhap: t(r.querySelector("[data-tp=outTenDangNhap]")),
    danh_sach_than: tat(".danh-sach-than li").map((li) => ({ ten: li.querySelector("strong").title, thong_so: t(li.querySelector(".thong-so")) })),
    so_ong_bi_an: t(r.querySelector("[data-tp=outSoOngBiAn]")),
    goi_y: tat("[data-tp=outsubDanhSachGoiY] > li").map((li) => ({
      hang: t(li.querySelector(".hang")), nhan: t(li.querySelector(".nhan")), ten: li.querySelector("h3").title,
      giai_thich: t(li.querySelector("blockquote")),
    })),
    san_pham: t(r.querySelector("[data-tp=outSanPham] h2")),
    thong_tin: Object.fromEntries(tat("[data-tp=outSanPham] dl > div").map((d) => [t(d.querySelector("dt")), t(d.querySelector("dd"))])),
    cau_giai_thich: t(r.querySelector("[data-tp=outCauGiaiThich] blockquote")),
    danh_sach_chon: tat(".danh-sach-chon li").map((li) => ({ ten: t(li.querySelector("strong")), thong_so: t(li.querySelector(".thong-so")) })),
    than_da_chon: t(r.querySelector("section[data-tp=outThanMay] strong")),
    ong_da_chon: t(r.querySelector("section[data-tp=outOngKinh] strong")),
    muc_tom: chuRieng(mucH2),
    muc_ma: t(r.querySelector("[data-tp=outLuat] .ma")),
    muc_nghia: r.querySelector(".nghia-muc")?.textContent.trim() ?? null,
    luat: t(r.querySelector("[data-tp=outLuat] > p")),
    ma_luat: t(r.querySelector("[data-tp=outLuat] details p:last-child code")),
    so_danh_gia: soDanhGia,
    danh_gia: tat("[data-tp=outsubDanhSachDanhGia] tbody tr").map((tr) => [...tr.querySelectorAll("td")].map((td) => td.innerText.trim())),
  };
}

const browser = await chromium.launch({ channel: "msedge", headless: true });
const ketQua = { trinh_duyet: `msedge ${browser.version()}`, web, ca: [] };

for (const c of cacCa) {
  const context = await browser.newContext({ viewport: { width: 1280, height: 800 }, locale: "vi-VN" });
  const page = await context.newPage();
  const kq = { ma: c.ma, buoc: [], loi_console: [], yeu_cau_api: [] };
  page.on("console", (m) => { if (m.type() === "error") kq.loi_console.push(m.text()); });
  page.on("pageerror", (e) => kq.loi_console.push(`pageerror: ${e.message}`));
  page.on("response", (r) => {
    const u = new URL(r.url());
    if (u.pathname.startsWith("/api/")) kq.yeu_cau_api.push({ lenh: r.request().method(), duong_dan: u.pathname + u.search, trang_thai: r.status() });
  });
  // Chờ màn hình xong việc: không còn yêu cầu /api/ nào đang chờ trả lời, không còn chữ "Đang ..." (role=status),
  // không còn nút bị khóa (nút Đăng nhập, Tìm khóa trong lúc gửi), và giữ như vậy thêm 300 ms.
  // (waitForLoadState("networkidle") không dùng được: nó chỉ chờ lúc tải trang, không chờ các fetch sau đó.)
  let dangBay = 0;
  const laApi = (r) => new URL(r.url()).pathname.startsWith("/api/");
  page.on("request", (r) => { if (laApi(r)) dangBay += 1; });
  page.on("requestfinished", (r) => { if (laApi(r)) dangBay -= 1; });
  page.on("requestfailed", (r) => { if (laApi(r)) dangBay -= 1; });
  const ranh = () => page.evaluate((sel) => {
    const r = document.querySelector(sel);
    return !!r && !r.querySelector("[role=status]") && ![...r.querySelectorAll("button")].some((x) => x.disabled);
  }, HIEN);
  const man = () => page.locator(HIEN);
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
  console.log(`ca ${c.ma}`);
  for (const [i, b] of c.buoc.entries()) {
    const so = String(i + 1).padStart(2, "0");
    try {
      if (b.lam === "mo_trang") {
        await page.goto(web);
      } else if (b.lam === "bam") {
        await man().locator(`[data-tp=${b.tp}]`).click();
      } else if (b.lam === "nhap") {
        for (const [tp, giaTri] of Object.entries(b.o)) await man().locator(`[data-tp=${tp}]`).fill(giaTri);
        await man().locator(`[data-tp=${b.bam}]`).click();
      } else if (b.lam === "bam_muc") {
        const muc = await man().locator(b.muc).all();
        let trung = null;
        for (const m of muc) {
          let dung = true;
          for (const [sel, chu] of Object.entries(b.khop)) {
            if ((await m.locator(sel).first().innerText()).trim() !== chu) { dung = false; break; }
          }
          if (dung) { trung = m; break; }
        }
        if (!trung) throw new Error(`không có mục khớp ${JSON.stringify(b.khop)} trong ${b.muc}`);
        await (b.nut ? trung.locator(b.nut) : trung).click();
      } else {
        throw new Error(`việc lạ: ${b.lam}`);
      }
      await cho();
      const ma = man().locator("[data-tp=outLuat] details:not([open]) > summary");
      if (await ma.count()) await ma.click();
      const tep = `${c.ma}_${so}.png`;
      await page.screenshot({ path: join(anh, tep), fullPage: true });
      const manHinh = await page.evaluate(docManHinh, HIEN);
      kq.buoc.push({ so: i + 1, anh: tep, man_hinh: manHinh });
      console.log(`  bước ${i + 1}: ${manHinh.tieu_de}${manHinh.bao_loi ? " | báo lỗi: " + manHinh.bao_loi : ""}`);
    } catch (e) {
      kq.buoc.push({ so: i + 1, loi: String(e) });
      console.log(`  bước ${i + 1}: LỖI ${e}`);
      break;
    }
  }
  ketQua.ca.push(kq);
  await context.close();
}

await browser.close();
writeFileSync(join(out, "thuc_te.json"), JSON.stringify(ketQua, null, 2), "utf-8");
console.log(`ghi ${join(out, "thuc_te.json")}`);
