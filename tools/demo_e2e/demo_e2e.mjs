// demo_e2e.mjs -- Kiểm đầu cuối giao diện trên trình duyệt thật (Edge có sẵn, Playwright). Viết 28/10/2026; viết lại
// 15/12/2026 cho giao diện 10 lớp GD… và luồng đăng nhập (bỏ trang chọn hồ sơ và chế độ dữ liệu mẫu).
// Script này chỉ lái trình duyệt; bật / tắt FastAPI, Spring, Vite là việc của ai/service/check_demo.py.
//
//   node tools/demo_e2e/demo_e2e.mjs --phase up   --web http://127.0.0.1:5173 --api http://127.0.0.1:8098/api --out <thư mục>
//   node tools/demo_e2e/demo_e2e.mjs --phase down --web ... --api ... --out <thư mục>
//
// phase up  : FastAPI + Spring đang chạy. Thành viên tv409, tv47 (mở chi tiết), tv178 (nhiều hệ máy), tv1476 (có thân
//             chưa có trong bảng tương thích), tv0 (không có thân) đăng nhập bằng mật khẩu demo chung -> GDChinhThanhVien
//             -> GDGoiY. Mong đợi lấy từ /api/recommend (script gọi Spring): danh sách (hạng, loại, tên, câu giải thích
//             nguyên văn), thân máy (trường bodies), dòng số ống bị ẩn (câu của đặc tả, điền từ trường của API); ống bị
//             mặt nạ gỡ khỏi top-k phải không lắp trực tiếp và không "unknown" trên MỌI thân theo /api/compatibility
//             (đọc CSDL, độc lập với dịch vụ) và không có trong danh sách. tv409, tv47 mở chi tiết gợi ý đầu tiên có câu
//             giải thích. tv99999 (không có trong CSDL) -> câu sai đăng nhập; bỏ trống mật khẩu -> câu nhắc, không gọi API.
//             Bơm verified = false vào phản hồi thật của tv47 -> câu vẫn hiện, kèm ghi chú "câu chưa qua bước kiểm".
// phase down: đã tắt FastAPI, Spring vẫn chạy: tv409 vẫn đăng nhập được (chỉ cần CSDL), GDGoiY báo dịch vụ tạm dừng.
// Ghi ảnh màn hình vào <out>/screens/, kết quả vào <out>/e2e_<phase>.json; in từng bước ra stdout.

import { chromium } from "playwright-core";
import { mkdirSync, writeFileSync } from "node:fs";
import { join } from "node:path";

const args = Object.fromEntries(
  process.argv.slice(2).reduce((acc, x, i, a) => (x.startsWith("--") ? [...acc, [x.slice(2), a[i + 1]]] : acc), []),
);
const { phase, web, api, out } = args;
if (!phase || !web || !api || !out) throw new Error("thiếu --phase / --web / --api / --out");
if (!["up", "down"].includes(phase)) throw new Error(`phase không hợp lệ: ${phase}`);
const screens = join(out, "screens");
mkdirSync(screens, { recursive: true });

const MAT_KHAU = "camera2026";   // mật khẩu demo chung (nhóm chốt 15/12/2026)
const USERS = [{ id: 409, detail: true }, { id: 47, detail: true }, { id: 178 }, { id: 1476 }, { id: 0 }];
const UNKNOWN_USER = 99999;
const CAU = {
  sai_dang_nhap: "Tên đăng nhập hoặc mật khẩu không đúng.",
  thieu_o: "Nhập tên đăng nhập và mật khẩu.",
  dich_vu_tat: "Dịch vụ gợi ý đang tạm dừng, thử lại sau.",
  chua_kiem: " (câu chưa qua bước kiểm)",
};
const MUC_KHONG_CHAN = ["compatible_with", "crops_sensor", "unknown"];
// Chữ trái hợp đồng / quyết định của nhóm (dữ liệu là đánh giá, không phải đang dùng; all_history loại hẳn chứ không
// "ưu tiên"; câu giải thích là hậu kiểm, không phải lý do mô hình chọn). So không phân biệt hoa thường, trên mọi chữ.
const BANNED = ["đang dùng", "lịch sử sử dụng", "ưu tiên", "Gợi ý phù hợp", "vì sao gợi ý", "được chọn vì", "lý do gợi ý",
  "vì sao sản phẩm này", "lý do sản phẩm phù hợp"];
// Thuật ngữ kỹ thuật không được lộ trên giao diện. Không xét chữ trong câu giải thích (hiện nguyên văn như dịch vụ trả về,
// có mã ngàm như "nikon_f"). Bỏ "bảng tương thích" khỏi danh sách cũ: từ 15/12 đó là tên gọi của tblTuongThich trên
// giao diện (GDGoiY, GDChiTietSanPham).
const TECHNICAL_UI_WORDS = ["QĐ 4-9", "item_id", "contract", "nikon_f", "điểm của mô hình", "run_demo.ps1", "HTTP"];
const HIEN = "#root > div:not([hidden])";   // màn hình đang hiện (App giữ mọi màn hình đã mở, ẩn các màn hình dưới)

const log = (s) => console.log(s);
const res = { phase, web, api, checks: {}, users: [], requests: [], console_errors: [] };
const getApi = async (path) => {
  const r = await fetch(`${api}${path}`);
  return { status: r.status, json: await r.json() };
};

const browser = await chromium.launch({ channel: "msedge", headless: true });
res.browser = `msedge ${browser.version()}`;
const page = await browser.newPage({ viewport: { width: 1366, height: 900 } });
page.on("console", (m) => { if (m.type() === "error") res.console_errors.push(m.text()); });
page.on("pageerror", (e) => res.console_errors.push(`pageerror: ${e.message}`));
// Yêu cầu tới máy này ngoài Vite và Spring (vd gọi thẳng FastAPI) là sai kiến trúc; yêu cầu ra Internet chỉ ghi lại.
const allowedOrigins = [new URL(web).origin, new URL(api).origin];
res.other_local_requests = [];
res.external_hosts = [];
page.on("request", (r) => {
  const u = new URL(r.url());
  if (!u.protocol.startsWith("http") || allowedOrigins.includes(u.origin)) return;
  if (["127.0.0.1", "localhost", "[::1]"].includes(u.hostname)) res.other_local_requests.push(r.url());
  else if (!res.external_hosts.includes(u.host)) res.external_hosts.push(u.host);
});
page.on("response", async (r) => {
  if (!new URL(r.url()).pathname.startsWith("/api/")) return;   // chỉ yêu cầu API, không tính file mã của Vite
  let body = null;
  try { body = await r.json(); } catch { /* không phải JSON */ }
  res.requests.push({ method: r.request().method(), url: r.url(), status: r.status(), error: body?.error ?? null });
});

// Chờ màn hình xong việc: không còn yêu cầu /api/ đang bay, không còn [role=status], không còn nút bị khóa, giữ 300 ms
// (như hop_den.mjs; networkidle không chờ fetch).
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
const chu = async (loc) => ((await loc.count()) ? (await loc.first().innerText()).trim() : null);
const tieuDe = () => chu(man().locator("h1"));
const baoLoi = () => chu(man().locator(".hop-bao-loi p"));

let shotNo = 0;
async function shot(name) {
  shotNo += 1;
  const file = `${phase === "up" ? "" : phase + "_"}${String(shotNo).padStart(2, "0")}_${name}.png`;
  await page.screenshot({ path: join(screens, file), fullPage: true });
  log(`  ảnh ${file}`);
}

async function dangNhap(ten, matKhau) {
  await page.goto(web);
  await cho();
  await tp("subDangNhap").click();
  await cho();
  await tp("inTenDangNhap").fill(ten);
  await tp("inMatKhau").fill(matKhau);
  await tp("subDangNhap").click();
  await cho();
  return tieuDe();
}

/** Chữ của màn hình đang hiện: toàn bộ, và phần ngoài câu giải thích. */
const chuManHinh = () => page.evaluate((sel) => {
  const r = document.querySelector(sel);
  const ban = r.cloneNode(true);
  ban.querySelectorAll("blockquote.cau-giai-thich").forEach((b) => b.remove());
  document.body.appendChild(ban);          // innerText cần phần tử nằm trong trang
  const ngoai = ban.innerText;
  ban.remove();
  return { tat_ca: r.innerText, ngoai_cau_giai_thich: ngoai };
}, HIEN);

async function bannedWords(where, row) {
  const t = await chuManHinh();
  for (const w of BANNED) if (t.tat_ca.toLowerCase().includes(w.toLowerCase())) row.mismatches.push(`${where}: có chữ "${w}"`);
  for (const w of TECHNICAL_UI_WORDS) if (t.ngoai_cau_giai_thich.includes(w)) row.mismatches.push(`${where}: còn thuật ngữ kỹ thuật "${w}"`);
}

const readList = () => page.evaluate((sel) => {
  const t = (el) => (el ? el.innerText.trim() : null);
  return [...document.querySelectorAll(`${sel} [data-tp=outsubDanhSachGoiY] > li`)].map((li) => ({
    rank: Number(t(li.querySelector(".hang"))), type_label: t(li.querySelector(".nhan")), title: li.querySelector("h3").title.trim(), visible: t(li.querySelector("h3")),
    explanation: t(li.querySelector("blockquote.cau-giai-thich")),
    bodies: [...li.querySelectorAll("[data-body-id]")].map((b) => Number(b.dataset.bodyId)),
  }));
}, HIEN);

function compareList(shown, items, row) {
  const want = items.map((it) => ({
    rank: it.rank, type_label: it.type_label, title: it.title.trim(),
    explanation: it.explanation ? it.explanation.text.trim() + (it.explanation.verified ? "" : CAU.chua_kiem) : null,
  }));
  if (shown.length !== want.length) row.mismatches.push(`số mục: màn hình ${shown.length}, API ${want.length}`);
  want.forEach((w, i) => {
    const s = shown[i] ?? {};
    if (!s.visible || !w.title.startsWith(s.visible)) row.mismatches.push(`hạng ${w.rank}: tên hiển thị không khớp API`);
    for (const k of ["rank", "type_label", "title", "explanation"]) {
      if (s[k] !== w[k]) row.mismatches.push(`hạng ${w.rank} ${k}: màn hình ${JSON.stringify(s[k])}, API ${JSON.stringify(w[k])}`);
    }
  });
  return want;
}

/** Dòng số ống bị ẩn: câu của đặc tả GDGoiY, điền từ trường của API (không đọc code React). */
function expectedMaskLine(rec) {
  const n = rec.mask.n_lenses_blocked;
  const ngoai = rec.bodies.filter((b) => !b.in_matrix);
  if (n > 0) return `Đã loại ${n} ống kính khỏi danh mục xét gợi ý.`;
  if (rec.bodies.length === 0) return "Chưa lọc ống kính vì chưa có đánh giá thân máy.";
  if (ngoai.length > 0) {
    return `Chưa lọc ống kính vì ${ngoai.map((b) => b.title).join(", ")} chưa có trong bảng tương thích.`;
  }
  return "Không có ống kính nào phải ẩn.";
}

async function checkUser({ id, detail }) {
  const { json: rec } = await getApi(`/recommend?user_id=${id}&k=10`);
  const row = { user_id: id, mismatches: [] };
  log(`tv${id}: API ${rec.items.length} mục, ${rec.bodies.length} thân (chưa có trong bảng: ` +
      `${rec.bodies.filter((b) => !b.in_matrix).length}), ống bị ẩn ${rec.mask.n_lenses_blocked}, bị gỡ khỏi top-10 ` +
      `${rec.mask.n_blocked_in_topk_before_mask}`);
  const t1 = await dangNhap(`tv${id}`, MAT_KHAU);
  if (t1 !== "Trang chính thành viên") row.mismatches.push(`sau đăng nhập: màn hình "${t1}"`);
  const nguoi = await chu(man().locator(".nguoi-dung"));
  if (nguoi !== `Thành viên: tv${id}`) row.mismatches.push(`thanh trên: ${JSON.stringify(nguoi)}`);
  await tp("subXemGoiY").click();
  await cho();
  const t2 = await tieuDe();
  const loi = await baoLoi();
  if (t2 !== "Gợi ý dành cho bạn" || loi) {
    row.mismatches.push(`GDGoiY: tiêu đề "${t2}", báo lỗi ${JSON.stringify(loi)}`);
    log(`  LỖI: ${JSON.stringify(row.mismatches)}`);
    res.users.push(row);
    return false;
  }
  const shown = await readList();
  compareList(shown, rec.items, row);
  // Thân máy: đúng các thân của trường bodies, đúng thứ tự; thân chưa có trong bảng có ghi chú
  const than = await man().locator(".danh-sach-than li").evaluateAll((lis) => lis.map((li) => ({
    ten: li.querySelector("strong").title.trim(), nhan: li.querySelector("strong").innerText.trim(), thong_so: li.querySelector(".thong-so").innerText.trim(),
  })));
  const heading = await chu(man().locator(".tu-van-loc h2"));
  if (heading !== `Thân máy trong lịch sử đánh giá (${rec.bodies.length})`) row.mismatches.push("Sai số thân máy");
  // So mã thân với toàn bộ candidate_bodies, kể cả khi câu giải thích chỉ nhắc một máy.
  rec.items.forEach((g, i) => {
    const ids = g.type === "ong" && g.explanation?.verified ? g.explanation.candidate_bodies : [];
    const expected = rec.bodies.filter((b) => ids.includes(b.item_id)).map((b) => b.item_id);
    if (JSON.stringify(shown[i]?.bodies) !== JSON.stringify(expected)) {
      row.mismatches.push(`hạng ${g.rank}: máy lắp trực tiếp ${shown[i]?.bodies}, mong đợi ${expected}`);
    }
  });
  const wantThan = rec.bodies.map((b) => b.title.trim());
  if (JSON.stringify(than.map((x) => x.ten)) !== JSON.stringify(wantThan)) {
    row.mismatches.push(`thân máy: màn hình ${JSON.stringify(than.map((x) => x.ten))}, API ${JSON.stringify(wantThan)}`);
  }
  rec.bodies.forEach((b, i) => {
    if (!than[i]?.nhan || !b.title.startsWith(than[i].nhan) || !than[i].thong_so.includes(`Mã ${b.item_id} ·`)) {
      row.mismatches.push(`thân ${b.item_id}: sai nhãn hoặc mã sản phẩm`);
    }
    const ghiChu = (than[i]?.thong_so ?? "").includes("chưa có trong bảng tương thích");
    if (ghiChu !== !b.in_matrix) row.mismatches.push(`thân ${b.item_id}: ghi chú "chưa có trong bảng" ${ghiChu}, in_matrix ${b.in_matrix}`);
  });
  if (rec.bodies.length === 0) {
    const cauRong = await chu(tp("outThanMay"));
    if (cauRong !== "Lịch sử đánh giá của bạn chưa có thân máy nào.") row.mismatches.push(`câu không có thân: ${JSON.stringify(cauRong)}`);
  }
  row.mask_line = await chu(tp("outSoOngBiAn"));
  const wantLine = expectedMaskLine(rec);
  if (row.mask_line !== wantLine) row.mismatches.push(`dòng số ống bị ẩn: màn hình ${JSON.stringify(row.mask_line)}, mong đợi ${JSON.stringify(wantLine)}`);
  const go = rec.mask.n_blocked_in_topk_before_mask;
  row.removed_line = await chu(man().locator(".tac-dong-loc"));
  const wantGo = go > 0 ? `${go} ống kính trong Top ${rec.k} ban đầu đã được thay thế.`
    : `Bộ lọc không làm thay đổi Top ${rec.k}.`;
  if (await man().locator(".ong-bi-loai").count() !== go) row.mismatches.push("Sai số dòng lý do loại");
  if (row.removed_line !== wantGo) row.mismatches.push(`dòng ống bị gỡ: màn hình ${JSON.stringify(row.removed_line)}, mong đợi ${JSON.stringify(wantGo)}`);
  // Kiểm độc lập ý nghĩa mặt nạ: ống bị gỡ không lắp trực tiếp, không unknown trên MỌI thân (CSDL, /api/compatibility)
  row.removed_check = [];
  for (const lens of rec.mask.blocked_in_topk_before_mask) {
    const muc = [];
    for (const b of rec.bodies) {
      const r = await getApi(`/compatibility?body_id=${b.item_id}&lens_id=${lens.item_id}`);
      muc.push(r.status === 200 ? r.json.muc : `HTTP ${r.status}`);
    }
    const lyDo = man().locator(".ong-bi-loai").filter({ hasText: lens.title });
    await lyDo.locator("summary").click();
    await cho();
    const hienThi = await lyDo.locator("[data-muc]").evaluateAll((ds) => ds.map((el) => el.dataset.muc));
    if (JSON.stringify(hienThi) !== JSON.stringify(muc)) row.mismatches.push(`ống ${lens.item_id}: sai bảng lý do loại`);
    row.removed_check.push({ lens: lens.item_id, muc_theo_than: muc });
    if (!muc.length || muc.some((m) => MUC_KHONG_CHAN.includes(m) || m.startsWith("HTTP"))) {
      row.mismatches.push(`ống bị gỡ ${lens.item_id}: mức theo từng thân ${muc}`);
    }
    if (shown.some((s) => s.title === lens.title.trim())) row.mismatches.push(`ống bị gỡ ${lens.item_id} vẫn trong danh sách`);
  }
  await bannedWords(`GDGoiY tv${id}`, row);
  row.n_items = shown.length;
  row.n_explanations = shown.filter((s) => s.explanation !== null).length;
  row.shown = shown;
  log(`  màn hình: ${shown.length} mục, ${row.n_explanations} câu giải thích, thân ${JSON.stringify(than.map((x) => x.ten))}`);
  log(`  dòng số ống bị ẩn: ${JSON.stringify(row.mask_line)}; ống bị gỡ / mức theo từng thân: ${JSON.stringify(row.removed_check)}`);
  await shot(`goi_y_tv${id}`);

  if (detail) {
    const pos = Math.max(0, rec.items.findIndex((it) => it.explanation !== null));
    const g = rec.items[pos];
    await man().locator("[data-tp=outsubDanhSachGoiY] > li").nth(pos).getByRole("button", { name: "Xem chi tiết" }).click();
    await cho();
    const { status, json: sp } = await getApi(`/items/${g.item_id}`);
    const thongTin = Object.fromEntries(await man().locator("[data-tp=outSanPham] dl > div").evaluateAll((ds) => ds.map((d) => [
      d.querySelector("dt").innerText.trim(), d.querySelector("dd").innerText.trim()])));
    row.detail = {
      rank: g.rank, item_id: g.item_id, tieu_de: await tieuDe(), ten: await chu(tp("outSanPham").locator("h2")),
      thong_tin: thongTin, bao_loi: await baoLoi(),
      tieu_de_cau: await chu(tp("outCauGiaiThich").locator("h2")), cau: await chu(tp("outCauGiaiThich").locator("blockquote")),
    };
    const detailBodies = await tp("outSanPham").locator("[data-body-id]").evaluateAll((els) =>
      els.map((el) => Number(el.dataset.bodyId)));
    if (JSON.stringify(detailBodies) !== JSON.stringify(shown[pos]?.bodies)) row.mismatches.push("Sai thân máy ở chi tiết");
    if (g.type === "ong" && rec.bodies.length) {
      const bang = man().locator(`.bang-cap[data-lens-id="${g.item_id}"]`);
      if (await bang.locator("tr").count() !== rec.bodies.length) row.mismatches.push("Thiếu dòng tương thích");
      for (const b of rec.bodies) {
        const dong = bang.locator(`[data-than="${b.item_id}"]`);
        if (sp.in_matrix && b.in_matrix) {
          const cap = await getApi(`/compatibility?body_id=${b.item_id}&lens_id=${g.item_id}`);
          if (cap.status !== 200 || await dong.locator("[data-muc]").getAttribute("data-muc") !== cap.json.muc)
            row.mismatches.push(`Sai mức của cặp ${b.item_id}/${g.item_id}`);
        } else if (!(await chu(dong))?.includes("Chưa có trong bảng tương thích")) row.mismatches.push("Thiếu ghi chú ngoài bảng");
      }
    }
    const muonCo = {
      tieu_de: "Chi tiết sản phẩm", ten: g.title.trim(), bao_loi: null,
      tieu_de_cau: g.explanation ? `Câu giải thích (gợi ý hạng ${g.rank})` : null,
      cau: g.explanation ? g.explanation.text.trim() : null,
    };
    for (const [k, v] of Object.entries(muonCo)) {
      if (row.detail[k] !== v) row.mismatches.push(`chi tiết ${k}: màn hình ${JSON.stringify(row.detail[k])}, mong đợi ${JSON.stringify(v)}`);
    }
    if (status !== 200 || thongTin["Mã ASIN"] !== sp.asin || thongTin["Loại"] !== sp.type_label) {
      row.mismatches.push(`bảng thông tin: Mã ASIN ${thongTin["Mã ASIN"]}, Loại ${thongTin["Loại"]}; /api/items ${status} ${sp.asin} ${sp.type_label}`);
    }
    await bannedWords(`GDChiTietSanPham tv${id}`, row);
    log(`  chi tiết hạng ${g.rank} (${g.item_id}): ${row.detail.ten} | ${JSON.stringify(thongTin)}`);
    await shot(`chi_tiet_tv${id}_hang${g.rank}`);
  }
  log(`  so với API: ${row.mismatches.length ? "LỆCH " + JSON.stringify(row.mismatches) : "TRÙNG"}`);
  res.users.push(row);
  return row.mismatches.length === 0;
}

// Bơm verified = false vào phản hồi thật của tv47: câu vẫn hiện nguyên văn, kèm ghi chú "câu chưa qua bước kiểm".
async function checkVerifiedFalse() {
  let injected = null;
  await page.route("**/api/recommend?*", async (route) => {
    const resp = await route.fetch();
    const j = await resp.json();
    const it = j.items.find((x) => x.explanation);
    injected = { rank: it.rank, text: it.explanation.text };
    it.explanation.verified = false;
    it.explanation.errors = ["kiểm thử: bơm verified = false"];
    await route.fulfill({ response: resp, json: j });
  });
  await dangNhap("tv47", MAT_KHAU);
  await tp("subXemGoiY").click();
  await cho();
  await page.unrouteAll();
  const shown = await readList();
  const s = shown.find((x) => x.rank === injected.rank);
  const khac = shown.filter((x) => x.rank !== injected.rank && x.explanation !== null);
  const ok = s?.bodies.length === 0 && s.explanation === injected.text.trim() + CAU.chua_kiem && khac.every((x) => !x.explanation.endsWith(CAU.chua_kiem));
  res.verified_false = { injected_rank: injected.rank, shown: s?.explanation };
  log(`bơm verified = false ở hạng ${injected.rank} của tv47: màn hình "${s?.explanation}" -> ${ok ? "ĐÚNG" : "SAI"}`);
  await shot("verified_false_bom_thu");
  return ok;
}

try {
  if (phase === "up") {
    await page.goto(web);
    await cho();
    await shot("trang_chu");
    for (const u of USERS) res.checks[`user_${u.id}`] = await checkUser(u);

    log(`tài khoản không có trong CSDL: tv${UNKNOWN_USER}`);
    const t = await dangNhap(`tv${UNKNOWN_USER}`, MAT_KHAU);
    res.unknown_user = { tieu_de: t, bao_loi: await baoLoi() };
    log(`  giao diện: ${JSON.stringify(res.unknown_user)}`);
    await shot("tai_khoan_khong_co");
    res.checks.unknown_user_message = t === "Đăng nhập" && res.unknown_user.bao_loi === CAU.sai_dang_nhap;

    log("bỏ trống mật khẩu: tv409");
    await page.goto(web);
    await cho();
    await tp("subDangNhap").click();
    await cho();
    const nTruoc = res.requests.filter((r) => r.url.endsWith("/login")).length;
    await tp("inTenDangNhap").fill("tv409");
    await tp("subDangNhap").click();
    await cho();
    res.bad_input = { tieu_de: await tieuDe(), bao_loi: await baoLoi(),
                      so_lan_goi_login: res.requests.filter((r) => r.url.endsWith("/login")).length - nTruoc };
    log(`  giao diện: ${JSON.stringify(res.bad_input)}`);
    await shot("bo_trong_mat_khau");
    res.checks.bad_input_rejected = res.bad_input.tieu_de === "Đăng nhập" && res.bad_input.bao_loi === CAU.thieu_o
      && res.bad_input.so_lan_goi_login === 0;

    res.checks.verified_false_shown_with_note = await checkVerifiedFalse();
  } else {
    log("FastAPI đã tắt: tv409 đăng nhập rồi xem sản phẩm được tư vấn");
    const t = await dangNhap("tv409", MAT_KHAU);
    await tp("subXemGoiY").click();
    await cho();
    res.fastapi_down = { sau_dang_nhap: t, tieu_de: await tieuDe(), bao_loi: await baoLoi() };
    log(`  giao diện: ${JSON.stringify(res.fastapi_down)}`);
    await shot("tat_fastapi");
    res.checks.login_without_fastapi = t === "Trang chính thành viên";
    res.checks.fastapi_down_message = res.fastapi_down.tieu_de === "Gợi ý dành cho bạn"
      && res.fastapi_down.bao_loi === CAU.dich_vu_tat;
  }
} finally {
  // Yêu cầu chỉ đi tới Spring (/api/...), không gọi dịch vụ nào khác trên máy (nên không gọi thẳng FastAPI).
  res.checks.only_spring = res.requests.length > 0 && res.requests.every((r) => r.url.startsWith(api + "/"))
    && res.other_local_requests.length === 0;
  res.checks.no_console_error_except_http = res.console_errors.every((t) => t.includes("Failed to load resource"));
  log(`yêu cầu API của trang: ${res.requests.length} (${JSON.stringify([...new Set(res.requests.map((r) => r.status))])})`);
  log(`yêu cầu tới dịch vụ khác trên máy (phải rỗng): ${JSON.stringify(res.other_local_requests)}; ` +
      `máy chủ Internet: ${JSON.stringify(res.external_hosts)}`);
  log(`lỗi console: ${JSON.stringify(res.console_errors)}`);
  await browser.close();
  writeFileSync(join(out, `e2e_${phase}.json`), JSON.stringify(res, null, 2), "utf8");
  log(`KẾT QUẢ ${phase}: ${JSON.stringify(res.checks)}`);
}
