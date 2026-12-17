// Chạy khi demo đang bật. Lỗi mạng và lỗi mô hình chỉ được mô phỏng trong trang thử nghiệm.
import assert from "node:assert/strict";
import { mkdirSync } from "node:fs";
import { join } from "node:path";
import { chromium } from "playwright-core";

const web = "http://127.0.0.1:5173";
const out = process.argv[2] ?? "results/demo/run_demo_logs/ui";
mkdirSync(out, { recursive: true });
const browser = await chromium.launch({ channel: "msedge" });
try {
  const page = await browser.newPage({ viewport: { width: 1366, height: 768 } });
  page.setDefaultTimeout(10000);
  const errors = [];
  page.on("pageerror", (e) => errors.push(e.message));
  const root = page.locator("#root > div:not([hidden])");
  const tp = (ten) => root.locator(`[data-tp="${ten}"]`);
  const bam = (ten) => tp(ten).click();
  const chup = (ten) => page.screenshot({ path: join(out, ten + ".png") });
  const thuLai = root.getByRole("button", { name: "Thử lại" });
  const tim = async (q) => {
    await tp("inTuKhoa").fill(q);
    await bam("subTim");
  };
  const dangNhap = async (dich, ten) => {
    await page.goto(web);
    await root.getByRole("button", { name: dich, exact: true }).click();
    await tp("inTenDangNhap").fill(ten);
    await tp("inMatKhau").fill("camera2026");
    await bam("subDangNhap");
  };

  // Giữ lại sáu sản phẩm còn lại, chỉ gọi lại mục lỗi.
  const calls = [];
  page.on("request", (r) => { if (r.url().includes("/api/items/")) calls.push(r.url()); });
  await page.route("**/api/items/13212", (r) => r.abort(), { times: 1 });
  await page.goto(web);
  await thuLai.waitFor();
  assert.equal(await root.locator(".product").count(), 6);
  await chup("trang-chu-loi-mot-muc");
  await thuLai.click();
  await root.locator(".product").nth(6).waitFor();
  assert.equal(calls.length, 8);
  console.log("Trang chủ tải lại đúng 1 mục lỗi");

  // Kiểm tra cả hai liên kết yêu cầu đăng nhập và vị trí danh sách sau khi quay lại.
  await dangNhap("Lịch sử đánh giá", "tv409");
  await tp("outsubDanhSachDanhGia").waitFor();
  assert.equal(await tp("outsubDanhSachDanhGia").locator("tbody tr").count(), 5);
  await bam("subQuayLai");
  assert.equal(await tp("outTenDangNhap").innerText(), "tv409");
  await dangNhap("Tư vấn", "tv47");
  const cuoi = tp("outsubDanhSachGoiY").locator(":scope > li").last();
  await cuoi.scrollIntoViewIfNeeded();
  const truoc = await page.evaluate(() => scrollY);
  assert.ok(truoc > 0);
  await page.route("**/api/compatibility?body_id=12369&*", (r) => r.abort(), { times: 1 });
  await cuoi.locator("button").click();
  await thuLai.waitFor();
  await root.locator(".bang-cap [data-muc]").waitFor();
  await thuLai.click();
  await root.locator(".bang-cap [data-muc]").nth(1).waitFor();
  await bam("subQuayLai");
  await cuoi.waitFor();
  assert.equal(await page.evaluate(() => scrollY), truoc);
  console.log("Đăng nhập đúng đích, thử lại từng cặp, khôi phục vị trí cuộn", truoc);

  // Thử cả tìm kiếm thông thường và hai bước chọn thiết bị khi truy vấn sau lỗi.
  const sanPham = "**/api/products?*";
  async function thuLoi(q, ds) {
    await page.route(sanPham, (r) => r.abort(), { times: 1 });
    await tim(q);
    await thuLai.waitFor();
    assert.equal(await tp(ds).count(), 0);
    await thuLai.click();
    await tp(ds).waitFor();
  }
  await bam("subKiemTraLapDuoc");
  await tim("d500");
  await tp("outsubDanhSachThanMay").waitFor();
  await thuLoi("d3100", "outsubDanhSachThanMay");
  await root.locator(".muc-chon").filter({ hasText: "Mã 9022" }).click();
  await tim("nikon 35mm 1.8g");
  await root.locator(".muc-chon").filter({ hasText: "Mã 13212" }).waitFor();
  await thuLoi("canon ef 24-70mm", "outsubDanhSachOngKinh");
  await root.locator(".muc-chon").filter({ hasText: "Mã 13448" }).waitFor();
  await bam("subTimKiem");
  await tim("d3100");
  await tp("outsubDanhSachSanPham").waitFor();
  await thuLoi("d500", "outsubDanhSachSanPham");
  await tp("inLoai").selectOption("ong");
  assert.equal(await tp("outsubDanhSachSanPham").count(), 0);

  // Giữ phản hồi đầu đến khi truy vấn thứ hai đã hiển thị.
  let tiepTuc;
  const cho = new Promise((resolve) => { tiepTuc = resolve; });
  await page.route(sanPham, async (r) => { await cho; await r.continue(); }, { times: 1 });
  const cham = page.waitForRequest((r) => r.url().includes("keyword=nikon"));
  await tim("nikon");
  await cham;
  await tim("canon ef 24-70mm");
  const ds = tp("outsubDanhSachSanPham");
  await ds.waitFor();
  const moi = await ds.innerText();
  const xong = page.waitForEvent("requestfinished", (r) => r.url().includes("keyword=nikon"));
  tiepTuc();
  await xong;
  await page.evaluate(() => new Promise((resolve) => requestAnimationFrame(() => requestAnimationFrame(resolve))));
  assert.equal(await ds.innerText(), moi);
  console.log("Ba màn hình tìm kiếm không dùng kết quả cũ sau lỗi hoặc phản hồi muộn");

  await page.route("**/api/recommend?*", (r) => r.fulfill({
    status: 503, json: { error: { code: "MODEL_SERVICE_UNAVAILABLE" } },
  }), { times: 1 });
  await dangNhap("Tư vấn", "tv409");
  assert.match(await root.getByRole("alert").innerText(), /tạm dừng/);
  await chup("hd4-mo-phong");
  await bam("subTimKiem");
  await tp("inLoai").selectOption("than");
  await tim("d3100");
  await ds.getByText(/Nikon D3100 DSLR Camera with 18-55mm/).first().waitFor();
  await chup("hd4-tim-kiem");
  await bam("subQuayLai");
  await thuLai.click();
  await tp("outSoOngBiAn").waitFor();
  console.log("Mô phỏng HD4, tìm kiếm qua Spring thật, thử lại thành công");
  assert.deepEqual(errors, []);
} finally {
  await browser.close();
}
