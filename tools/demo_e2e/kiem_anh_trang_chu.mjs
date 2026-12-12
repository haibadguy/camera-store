// kiem_anh_trang_chu.mjs -- Kiểm ảnh trang chủ chạy không cần mạng và chụp lại ảnh trang chủ cho quyển. Viết 12/12/2026.
// Tự bật Vite (chế độ api như chup_anh_quyen; trang chủ không gọi API), mở bằng Edge (Playwright, channel msedge),
// khung 1366 x 900 như các lần chụp trước. Mọi yêu cầu ra ngoài 127.0.0.1 bị chặn (abort) để chứng tỏ trang không phụ
// thuộc mạng.
//   1. mọi <img> trên trang chủ tải được (complete, naturalWidth > 0), không yêu cầu ảnh nào ra ngoài;
//   2. thẻ Canon EOS R6 Mark II (link ảnh gốc chết) hiện ô dự phòng ghi tên máy;
//   3. thử lỗi: chặn một file ảnh nội bộ -> thẻ đó chuyển sang ô dự phòng (onError);
//   4. chụp 01_trang_chu.png (cả trang) và 01_trang_chu_phan_dau.png (khung đầu) vào <out>/screens/.
//
//   node tools/demo_e2e/kiem_anh_trang_chu.mjs --out <thư mục mới> [--port 5175]

import { chromium } from "playwright-core";
import { spawn } from "node:child_process";
import { existsSync, mkdirSync, writeFileSync } from "node:fs";
import { join } from "node:path";
import { fileURLToPath } from "node:url";

const args = Object.fromEntries(
  process.argv.slice(2).reduce((acc, x, i, a) => (x.startsWith("--") ? [...acc, [x.slice(2), a[i + 1]]] : acc), []),
);
const out = args.out;
const port = Number(args.port ?? 5175);
if (!out) throw new Error("thiếu --out");
if (existsSync(out)) throw new Error(`thư mục đã có, không ghi đè: ${out}`);
mkdirSync(join(out, "screens"), { recursive: true });
const FRONTEND = fileURLToPath(new URL("../../frontend/", import.meta.url));
const web = `http://127.0.0.1:${port}`;
const log = (s) => console.log(s);
const res = { web, checks: {}, blocked_external: [], images: [], console_errors: [] };

const vite = spawn(process.execPath, [join(FRONTEND, "node_modules/vite/bin/vite.js"), "--host", "127.0.0.1", "--port",
  String(port), "--strictPort"], { cwd: FRONTEND, env: { ...process.env, VITE_RECOMMENDATION_SOURCE: "api",
  VITE_API_URL: "http://127.0.0.1:8098/api" }, stdio: "ignore" });
const t0 = Date.now();
for (;;) {
  try { if ((await fetch(web)).ok) break; } catch { /* chưa lên */ }
  if (Date.now() - t0 > 60000) { vite.kill(); throw new Error("Vite không lên sau 60 s"); }
  await new Promise((r) => setTimeout(r, 500));
}
log(`Vite sẵn sàng sau ${((Date.now() - t0) / 1000).toFixed(1)} s: ${web}`);

const browser = await chromium.launch({ channel: "msedge", headless: true });
res.browser = `msedge ${browser.version()}`;
try {
  const page = await browser.newPage({ viewport: { width: 1366, height: 900 } });
  page.on("console", (m) => { if (m.type() === "error") res.console_errors.push(m.text()); });
  page.on("pageerror", (e) => res.console_errors.push(`pageerror: ${e.message}`));
  await page.route("**/*", (route) => {
    const u = new URL(route.request().url());
    if (u.hostname === "127.0.0.1" || u.hostname === "localhost") return route.continue();
    res.blocked_external.push(route.request().url());
    return route.abort();
  });

  async function readImages() {
    return page.$$eval("main img", (imgs) => imgs.map((i) => ({ src: i.getAttribute("src"), alt: i.alt,
      complete: i.complete, w: i.naturalWidth })));
  }
  async function fallbacks() {
    return page.locator(".product-image-fallback").evaluateAll((els) => els.map((e) => e.getAttribute("aria-label")));
  }

  // 1, 2
  await page.goto(web);
  await page.waitForLoadState("networkidle");
  res.images = await readImages();
  res.fallbacks = await fallbacks();
  const imgOk = res.images.length > 0 && res.images.every((i) => i.complete && i.w > 0 && i.src.startsWith("/img/"));
  res.checks.moi_img_tai_duoc_noi_bo = imgOk;
  res.checks.khong_yeu_cau_ra_ngoai = res.blocked_external.length === 0;
  res.checks.r6_o_du_phong = JSON.stringify(res.fallbacks) === JSON.stringify(["Canon EOS R6 Mark II Body"]);
  log(`1. ${res.images.length} <img>: ${res.images.map((i) => `${i.alt} ${i.w}px`).join("; ")} -> ${imgOk ? "ĐẠT" : "KHÔNG ĐẠT"}`);
  log(`   yêu cầu ra ngoài bị chặn: ${res.blocked_external.length}`);
  log(`2. ô dự phòng: ${JSON.stringify(res.fallbacks)} -> ${res.checks.r6_o_du_phong ? "ĐẠT" : "KHÔNG ĐẠT"}`);

  // 4: ảnh cho quyển (trước bước thử lỗi)
  await page.screenshot({ path: join(out, "screens", "01_trang_chu.png"), fullPage: true });
  await page.evaluate(() => window.scrollTo(0, 0));
  await page.screenshot({ path: join(out, "screens", "01_trang_chu_phan_dau.png"), fullPage: false });
  log("4. ảnh 01_trang_chu.png, 01_trang_chu_phan_dau.png");

  // 3: thử lỗi một ảnh nội bộ
  const target = res.images[0];
  const p2 = await browser.newPage({ viewport: { width: 1366, height: 900 } });
  await p2.route("**/*", (route) => {
    const u = new URL(route.request().url());
    if (u.hostname !== "127.0.0.1" && u.hostname !== "localhost") return route.abort();
    if (u.pathname === target.src) return route.fulfill({ status: 404, body: "" });
    return route.continue();
  });
  await p2.goto(web);
  await p2.waitForLoadState("networkidle");
  const fb2 = await p2.locator(".product-image-fallback").evaluateAll((els) => els.map((e) => e.getAttribute("aria-label")));
  const broken = await p2.$$eval("main img", (imgs) => imgs.filter((i) => !(i.complete && i.naturalWidth > 0)).length);
  res.thu_loi = { chan: target.src, fallbacks: fb2, img_vo: broken };
  res.checks.onerror_chuyen_du_phong = fb2.includes(target.alt) && broken === 0;
  log(`3. chặn ${target.src} (${target.alt}): ô dự phòng ${JSON.stringify(fb2)}, ảnh vỡ còn ${broken} -> `
    + `${res.checks.onerror_chuyen_du_phong ? "ĐẠT" : "KHÔNG ĐẠT"}`);
  await p2.close();
  res.checks.khong_loi_console = res.console_errors.length === 0;
  log(`lỗi console: ${res.console_errors.length}`);
} finally {
  await browser.close();
  vite.kill();
}
const ok = Object.values(res.checks).every(Boolean);
writeFileSync(join(out, "summary.json"), JSON.stringify(res, null, 1), "utf-8");
log(`KẾT QUẢ: ${JSON.stringify(res.checks)} -> ${ok ? "ĐẠT" : "KHÔNG ĐẠT"}`);
process.exit(ok ? 0 : 1);
