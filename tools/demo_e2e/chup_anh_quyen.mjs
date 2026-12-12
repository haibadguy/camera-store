// chup_anh_quyen.mjs -- Chụp ảnh giao diện cho quyển (chương 3). Viết 12/12/2026.
// Cùng trình duyệt và khung như demo_e2e.mjs: Edge có sẵn (Playwright, channel msedge), viewport 1366 x 900, chụp cả
// trang (fullPage), thêm một ảnh "phan_dau" chỉ khung nhìn đầu trang cho các trang dài. Script này chỉ lái trình duyệt;
// bật / tắt FastAPI, Spring, Vite là việc của ai/service/chup_anh_quyen.py.
//
//   node tools/demo_e2e/chup_anh_quyen.mjs --phase up   --web <Vite api> --out <thư mục> --mat-na <mã người>
//   node tools/demo_e2e/chup_anh_quyen.mjs --phase down --web <Vite api> --out <thư mục>
//
// phase up  : trang chủ (nhãn "Dữ liệu minh họa"), chọn hồ sơ, gợi ý 409, chi tiết sản phẩm (ống đầu tiên có câu
//             giải thích của 409, như demo_e2e.mjs), gợi ý người minh họa mặt nạ, gợi ý 47.
// phase down: FastAPI đã tắt, Spring vẫn chạy: bấm hồ sơ 409, chụp khung lỗi.
// Ghi ảnh vào <out>/screens/, nội dung đọc được trên trang vào <out>/chup_<phase>.json.

import { chromium } from "playwright-core";
import { mkdirSync, writeFileSync } from "node:fs";
import { join } from "node:path";

const args = Object.fromEntries(
  process.argv.slice(2).reduce((acc, x, i, a) => (x.startsWith("--") ? [...acc, [x.slice(2), a[i + 1]]] : acc), []),
);
const { phase, web, out } = args;
const matNa = Number(args["mat-na"] ?? -1);
if (!phase || !web || !out) throw new Error("thiếu --phase / --web / --out");
if (phase === "up" && !(matNa >= 0)) throw new Error("phase up cần --mat-na <mã người>");
const screens = join(out, "screens");
mkdirSync(screens, { recursive: true });
const log = (s) => console.log(s);
const res = { phase, web, shots: [], pages: {}, console_errors: [] };

const browser = await chromium.launch({ channel: "msedge", headless: true });
res.browser = `msedge ${browser.version()}`;
const page = await browser.newPage({ viewport: { width: 1366, height: 900 } });
res.viewport = page.viewportSize();
page.on("console", (m) => { if (m.type() === "error") res.console_errors.push(m.text()); });
page.on("pageerror", (e) => res.console_errors.push(`pageerror: ${e.message}`));

async function shot(name, { top = false } = {}) {
  const file = `${name}.png`;
  await page.screenshot({ path: join(screens, file), fullPage: true });
  res.shots.push(file);
  log(`  ảnh ${file}`);
  if (top) {
    const f2 = `${name}_phan_dau.png`;
    await page.evaluate(() => window.scrollTo(0, 0));
    await page.screenshot({ path: join(screens, f2), fullPage: false });
    res.shots.push(f2);
    log(`  ảnh ${f2}`);
  }
}

async function openPicker() {
  await page.goto(web);
  await page.getByRole("button", { name: "Tư vấn thiết bị" }).click();
  await page.getByRole("heading", { name: "Chọn hồ sơ để bắt đầu" }).waitFor();
}

async function pickUser(id, how) {
  if (how === "quick") {
    await page.locator(".demo-user-card", { has: page.getByRole("heading", { name: `Hồ sơ ${id}`, exact: true }) })
      .getByRole("button", { name: "Xem các lựa chọn" }).click();
  } else {
    await page.locator("#demo-user-id").fill(String(id));
    await page.getByRole("form", { name: "Tìm hồ sơ khác" }).getByRole("button", { name: "Tìm gợi ý" }).click();
  }
  await page.locator(".demo-recommendation-card, [role=alert]").first().waitFor({ timeout: 15000 });
  await page.waitForLoadState("networkidle");
}

async function readUser() {
  const cards = page.locator(".demo-recommendation-card");
  const items = [];
  for (let i = 0; i < await cards.count(); i++) {
    const c = cards.nth(i);
    const exp = c.locator(".demo-explanation p");
    items.push({ rank: Number(await c.locator(".demo-rank strong").innerText()), title: (await c.locator("h2").innerText()).trim(),
      explanation: (await exp.count()) ? (await exp.innerText()).trim() : null });
  }
  const note = page.getByRole("complementary", { name: "Ống kính phù hợp với máy của bạn" });
  return {
    summary: await page.locator(".demo-summary-grid strong").allInnerTexts(),
    note_bodies: (await note.locator(".demo-profile-devices span").allInnerTexts()).map((t) => t.trim()),
    note_sentences: (await note.locator(":scope > p").allInnerTexts()).map((t) => t.trim()),
    items,
  };
}

async function user(id, how, name, detail = false) {
  log(`hồ sơ ${id}`);
  await openPicker();
  await pickUser(id, how);
  const u = await readUser();
  res.pages[name] = u;
  log(`  ${u.items.length} mục, ${u.items.filter((x) => x.explanation).length} câu; ghi chú: ${JSON.stringify(u.note_sentences)}`);
  await shot(name, { top: true });
  if (detail) {
    const pos = Math.max(0, u.items.findIndex((s) => s.explanation !== null));
    await page.locator(".demo-recommendation-card").nth(pos).getByRole("button", { name: "Xem thông tin sản phẩm" }).click();
    await page.locator(".demo-detail-card").waitFor();
    await page.locator(".demo-detail-card [role=status]").waitFor({ state: "detached", timeout: 15000 });
    await page.waitForLoadState("networkidle");
    const t = (await page.locator(".demo-detail-card h1").innerText()).trim();
    res.pages[`chi_tiet_${id}`] = { rank: u.items[pos].rank, title: t };
    log(`  chi tiết hạng ${u.items[pos].rank}: ${t}`);
    await shot(`04_chi_tiet_${id}_hang${u.items[pos].rank}`);
  }
}

try {
  if (phase === "up") {
    await page.goto(web);
    await page.waitForLoadState("networkidle");
    res.pages.trang_chu = { nhan_du_lieu_minh_hoa: await page.getByText("Dữ liệu minh họa", { exact: true }).count() };
    await shot("01_trang_chu", { top: true });
    await openPicker();
    await page.waitForLoadState("networkidle");
    await shot("02_chon_ho_so");
    await user(409, "quick", "03_goi_y_409", true);
    await user(matNa, "input", `05_goi_y_${matNa}_mat_na`);
    await user(47, "quick", "06_goi_y_47");
  } else if (phase === "down") {
    log("FastAPI đã tắt: bấm hồ sơ 409");
    await openPicker();
    await pickUser(409, "quick");
    const alert = page.locator("[role=alert]");
    res.pages.down = (await alert.count())
      ? { title: (await alert.locator("strong").innerText()).trim(), message: (await alert.locator("p").innerText()).trim() }
      : null;
    log(`  khung lỗi: ${JSON.stringify(res.pages.down)}`);
    await shot("07_tat_dich_vu");
  }
} finally {
  writeFileSync(join(out, `chup_${phase}.json`), JSON.stringify(res, null, 1), "utf-8");
  await browser.close();
}
