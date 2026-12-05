import assert from "node:assert/strict";
import { randomUUID } from "node:crypto";
import { mkdir } from "node:fs/promises";
import { join } from "node:path";
import { chromium, request } from "playwright-core";

// Chạy với cơ sở dữ liệu kiểm thử riêng, vừa chạy Flyway. Bài kiểm tạo đơn hàng và trừ tồn kho.
const [ui, api, evidenceDir] = process.argv.slice(2);
assert(ui && api && evidenceDir, "node store_e2e.mjs <ui-url> <spring-api-url> <evidence-dir>");
await mkdir(evidenceDir, { recursive: true });

async function get(path) {
  const response = await fetch(`${api}${path}`);
  assert.equal(response.status, 200, path);
  return response.json();
}

async function write(client, path, data, method = "POST") {
  const csrf = await client.get(`${api}/store/session/csrf`);
  assert.equal(csrf.status(), 200);
  const { header_name, token } = (await csrf.json()).result;
  const response = await client.fetch(`${api}${path}`, {
    method, headers: { [header_name]: token }, data,
  });
  return { status: response.status(), body: await response.json() };
}

const primary = await request.newContext();
const secondary = await request.newContext();
const email = `${randomUUID()}@example.test`;
const otherEmail = `${randomUUID()}@example.test`;
const password = `demo-${randomUUID()}`;
const postOrder = (data) => write(primary, "/store/orders", data);

const registration = { email, password, display_name: "Khách kiểm thử" };
assert.equal((await (await primary.get(`${api}/store/session`)).json()).result, null);
assert.equal((await primary.get(`${api}/store/orders`)).status(), 401);
assert.equal((await primary.post(`${api}/store/accounts`, { data: registration })).status(), 403);
assert.equal((await write(primary, "/store/accounts", registration)).status, 200);
assert.equal((await write(primary, "/store/accounts", { ...registration, email: email.toUpperCase() })).status, 409);
assert.equal((await write(primary, "/store/session", { email, password: `${password}-sai` })).status, 401);
assert.equal((await write(primary, "/store/session", { email, password })).status, 200);
assert.equal((await primary.get(`${api}/store/admin/orders`)).status(), 403);
assert.equal((await primary.get(`${api}/store/admin/accounts`)).status(), 403);
assert.equal((await write(secondary, "/store/accounts", { ...registration, email: otherEmail })).status, 200);
assert.equal((await write(secondary, "/store/session", { email: otherEmail, password })).status, 200);
const newAccountResult = await secondary.get(`${api}/store/recommendations`);
assert.equal(newAccountResult.status(), 200);
assert.equal((await newAccountResult.json()).result.source, "NO_RESEARCH_PROFILE");

const smokeOrder = (items) => ({
  request_id: randomUUID(), buyer_name: "Khách kiểm thử", delivery_address: "Địa chỉ giả lập", items,
});

const catalog = async () => (await get("/store/catalog")).result;
const readStock = async (id) => (await catalog()).find((item) => item.id === id).stock;
const model = await get("/health");
assert.equal(model.contract_version, "1.3");
assert.equal(model.seed, 1);
const recommendation = await get("/recommend?user_id=409&k=10");
const initial = await catalog();
const lens = initial.find((item) => item.asin === "B01DZP4UAM");
const lastProduct = initial.find((item) => item.asin === "B000V9CQJI");
assert(lens?.stock >= 2 && lastProduct?.stock > 0, "Cần dữ liệu seed còn tồn kho trong DB kiểm thử mới");
const rankedLens = recommendation.items.find((item) => item.asin === lens.asin);
assert.equal(rankedLens.rank, 2);
assert.equal(rankedLens.explanation.verified, true);
assert(recommendation.mask.n_lenses_blocked > 0);
for (const [itemId, expected] of [[15485, 1], [13448, 0], [105, null]]) {
  const compatibility = await get(`/compat?body_id=9022&lens_id=${itemId}`);
  assert.equal(compatibility.m, expected);
  assert.equal(compatibility.in_matrix, expected !== null);
}

const invalid = await postOrder(smokeOrder([{ product_id: lens.id, quantity: 0 }]));
assert.equal(invalid.status, 422);

const rejected = await postOrder(smokeOrder([
  { product_id: lens.id, quantity: 1 }, { product_id: lastProduct.id, quantity: lastProduct.stock + 1 },
]));
assert.equal(rejected.status, 409);
assert.equal(rejected.body.error.code, "OUT_OF_STOCK");
assert.equal(await readStock(lens.id), lens.stock, "Đơn thiếu hàng phải rollback toàn bộ");

const browser = await chromium.launch({ channel: "msedge", headless: true });
let submittedBody;
try {
  const desktop = await browser.newPage({ viewport: { width: 1440, height: 900 } });
  await desktop.goto(ui);
  await desktop.getByRole("heading", { name: lens.name }).waitFor();
  await desktop.screenshot({ path: join(evidenceDir, "catalog-desktop.png") });
  await desktop.getByRole("button", { name: "Mở tư vấn cá nhân hóa" }).click();
  const profile = desktop.locator(".demo-user-card").filter({ has: desktop.getByRole("heading", { name: "Hồ sơ 409", exact: true }) });
  await profile.getByRole("button", { name: "Xem các lựa chọn" }).click();
  const card = desktop.locator(".demo-recommendation-card").filter({ hasText: rankedLens.title });
  await card.getByText("Liên quan tới máy của bạn").waitFor();
  assert.equal(await desktop.getByRole("note", { name: "Bản xem trước" }).count(), 0);
  await desktop.screenshot({ path: join(evidenceDir, "advice-desktop.png") });
  await card.getByRole("button", { name: "Xem thông tin sản phẩm" }).click();
  await desktop.getByRole("button", { name: "Kiểm tra tương thích" }).click();
  await desktop.getByRole("status").filter({ hasText: "lắp trực tiếp, dùng đủ khung hình" }).waitFor();
  await desktop.screenshot({ path: join(evidenceDir, "compatibility-desktop.png") });
  await desktop.getByRole("button", { name: `Thêm vào giỏ ${lens.name}` }).click();
  await desktop.getByRole("heading", { name: lens.name }).waitFor();
  await desktop.reload();
  await desktop.getByRole("button", { name: "Giỏ hàng (1)" }).click();
  await desktop.getByRole("heading", { name: lens.name }).waitFor();
  await desktop.getByRole("button", { name: `Tăng số lượng ${lens.name}` }).click();
  await desktop.getByRole("button", { name: "Đăng nhập hoặc đăng ký" }).click();
  await desktop.getByLabel("Email").fill(email);
  await desktop.getByLabel("Mật khẩu").fill(password);
  await desktop.getByRole("button", { name: "Đăng nhập", exact: true }).click();
  await desktop.getByLabel("Tên người nhận").fill("Khách kiểm thử trình duyệt");
  await desktop.getByLabel("Địa chỉ giao hàng").fill("Địa chỉ giả lập");
  const orderResponse = desktop.waitForResponse((response) => response.url() === `${api}/store/orders` && response.request().method() === "POST");
  await desktop.getByRole("button", { name: "Xác nhận đặt hàng" }).click();
  const placed = await orderResponse;
  assert.equal(placed.status(), 200);
  submittedBody = placed.request().postDataJSON();
  const result = (await placed.json()).result;
  assert.equal(result.total, lens.price * 2);
  assert.equal(result.payment_method, "COD_DEMO");
  await desktop.getByRole("heading", { name: "Đã đặt hàng demo" }).waitFor();
  await desktop.getByText(result.order_id).waitFor();
  await desktop.screenshot({ path: join(evidenceDir, "receipt-desktop.png") });
  await desktop.getByRole("button", { name: "Tài khoản", exact: true }).click();
  await desktop.getByLabel("Tên hiển thị").fill("Khách đã cập nhật");
  await desktop.getByRole("button", { name: "Lưu tên" }).click();
  await desktop.getByText("Đã cập nhật hồ sơ.").waitFor();
  await desktop.getByRole("button", { name: `Xem chi tiết đơn ${result.order_id}` }).click();
  await desktop.getByText(`${lens.name} × 2`, { exact: false }).waitFor();

  const mobile = await browser.newPage({ viewport: { width: 390, height: 844 }, isMobile: true, hasTouch: true });
  await mobile.goto(ui);
  await mobile.getByRole("heading", { name: lens.name }).waitFor();
  assert(await mobile.evaluate(() => document.documentElement.scrollWidth <= innerWidth));
  await mobile.screenshot({ path: join(evidenceDir, "catalog-mobile.png") });
  await mobile.getByRole("button", { name: `Thêm vào giỏ ${lens.name}` }).click();
  await mobile.getByRole("heading", { name: "Đăng nhập để đặt hàng" }).waitFor();
  assert(await mobile.evaluate(() => document.documentElement.scrollWidth <= innerWidth));
  await mobile.screenshot({ path: join(evidenceDir, "cart-mobile.png") });

  const demoEmail = process.env.STORE_E2E_DEMO_EMAIL;
  const demoPassword = process.env.STORE_E2E_DEMO_PASSWORD;
  if (demoEmail && demoPassword) {
    const demo = await browser.newPage({ viewport: { width: 1440, height: 900 } });
    await demo.goto(ui);
    await demo.getByRole("button", { name: "Tài khoản", exact: true }).click();
    await demo.getByLabel("Email").fill(demoEmail);
    await demo.getByLabel("Mật khẩu").fill(demoPassword);
    await demo.getByRole("button", { name: "Đăng nhập", exact: true }).click();
    await demo.getByRole("button", { name: "Gợi ý tài khoản", exact: true }).click();
    await demo.getByRole("heading", { name: lens.name }).waitFor();
    assert.equal((await demo.request.get(`${api}/store/recommendations?body_id=105`)).status(), 422);
    const strictResponse = demo.waitForResponse((response) => response.url().includes("/store/recommendations?k=10&body_id=9022"));
    await demo.getByLabel("Kiểm tra theo thân máy").selectOption("9022");
    const strict = await strictResponse;
    assert.equal(strict.status(), 200);
    const compatible = (await strict.json()).result;
    assert.equal(compatible.source, "MODEL_COMPATIBLE_TOP_K");
    assert.deepEqual(compatible.items.map(({ rank }) => rank), [2, 4]);
    assert.equal(await demo.getByRole("option", { name: "Nikon D3100", exact: true }).count(), 1);
    assert(compatible.items.every(({ compatibility_verified }) => compatibility_verified));
    const lensCard = demo.getByRole("article").filter({ has: demo.getByRole("heading", { name: lens.name, exact: true }) });
    await lensCard.getByText("Đã xác nhận lắp được trên thân đã chọn.").waitFor();
    const viewed = demo.waitForResponse((response) => response.url().endsWith("/store/behaviors") && response.request().method() === "POST");
    await lensCard.getByText("Liên quan tới máy trong hồ sơ").click();
    assert.equal((await viewed).status(), 200);
    await demo.screenshot({ path: join(evidenceDir, "account-recommendations.png") });
    const added = demo.waitForResponse((response) => response.url().endsWith("/store/behaviors") && response.request().method() === "POST");
    await lensCard.getByRole("button", { name: `Thêm vào giỏ ${lens.name}` }).click();
    assert.equal((await added).status(), 200);
    console.log("ĐẠT: hồ sơ theo tài khoản, xác minh artifact, lọc M=1 và ghi hành vi.");
  } else {
    console.log("CHƯA CHẠY: nhánh tài khoản nghiên cứu 409, cần cấu hình tài khoản demo của DB kiểm thử.");
  }
} finally {
  await browser.close();
}

const replay = await postOrder({ ...submittedBody, total: 1 });
assert.equal(replay.status, 200);
assert.equal(replay.body.result.order_id, submittedBody.request_id);
assert.equal(replay.body.result.total, lens.price * 2);
assert.equal(await readStock(lens.id), lens.stock - 2, "Gửi lại cùng mã không được trừ kho lần hai");
const changed = await postOrder({ ...submittedBody, buyer_name: "Tên đã đổi" });
assert.equal(changed.status, 409);
assert.equal(changed.body.error.code, "REQUEST_ID_CONFLICT");
const detailUrl = `${api}/store/orders/${submittedBody.request_id}`;
assert.equal((await primary.get(detailUrl)).status(), 200);
assert.equal((await secondary.get(detailUrl)).status(), 404);

const lastUnits = [{ product_id: lastProduct.id, quantity: lastProduct.stock }];
const concurrent = await Promise.all([postOrder(smokeOrder(lastUnits)), postOrder(smokeOrder(lastUnits))]);
assert.deepEqual(concurrent.map(({ status }) => status).sort(), [200, 409]);
assert.equal(await readStock(lastProduct.id), 0);

const adminEmail = process.env.STORE_E2E_ADMIN_EMAIL;
const adminPassword = process.env.STORE_E2E_ADMIN_PASSWORD;
if (adminEmail && adminPassword) {
  const admin = await request.newContext();
  try {
    assert.equal((await write(admin, "/store/session", { email: adminEmail, password: adminPassword })).status, 200);
    assert.equal((await admin.get(`${api}/store/admin/orders`)).status(), 200);
    const accounts = (await (await admin.get(`${api}/store/admin/accounts`)).json()).result;
    assert(accounts.some((entry) => entry.email === email && entry.display_name === "Khách đã cập nhật"));
    assert(accounts.every((entry) => !("password_hash" in entry) && !("password" in entry)));
    const order = concurrent.find(({ status }) => status === 200).body.result;
    const adminPath = `/store/admin/orders/${order.order_id}`;
    assert.equal((await write(admin, adminPath, { status: "DELIVERED" }, "PATCH")).status, 409);
    assert.equal((await write(primary, adminPath, { status: "CANCELLED" }, "PATCH")).status, 403);
    assert.equal((await write(admin, adminPath, { status: "CANCELLED" }, "PATCH")).status, 200);
    assert.equal((await write(admin, adminPath, { status: "CANCELLED" }, "PATCH")).status, 200);
    assert.equal(await readStock(lastProduct.id), lastProduct.stock);
    console.log("ĐẠT: quản trị chuyển trạng thái hợp lệ và hủy lặp chỉ hoàn tồn một lần.");

    const draft = { sku: `SMOKE-${randomUUID().slice(0, 8).toUpperCase()}`, definition: {
      name: "Thiết bị kiểm thử quản trị", brand: "Camera Store", category: "Phụ kiện", mount: "Không áp dụng",
      description: "Dữ liệu kiểm thử giao dịch quản trị", price: 10000, stock: 2, active: true,
    } };
    assert.equal((await primary.get(`${api}/store/admin/products`)).status(), 403);
    const created = await write(admin, "/store/admin/products", draft);
    assert.equal(created.status, 200);
    assert.equal((await write(admin, "/store/admin/products", draft)).status, 409);
    const productPath = `/store/admin/products/${created.body.result.id}`;
    const revised = { version: created.body.result.version, definition: { ...draft.definition, active: false } };
    assert.equal((await write(admin, productPath, revised, "PATCH")).status, 200);
    assert.equal((await write(admin, productPath, revised, "PATCH")).status, 409);
    assert.equal((await catalog()).some((item) => item.sku === draft.sku), false);
    console.log("ĐẠT: quản trị danh mục, SKU duy nhất, kiểm phiên bản sửa và ngừng bán.");
  } finally {
    await admin.dispose();
  }
} else {
  console.log("CHƯA CHẠY: nhánh thao tác quản trị, cần tài khoản admin của DB kiểm thử.");
}
assert.equal((await write(primary, "/store/session/logout")).status, 200);
assert.equal((await primary.get(detailUrl)).status(), 401);
await primary.dispose();
await secondary.dispose();
console.log("ĐẠT: gợi ý thật, giải thích, ASIN → SKU → giỏ → COD, CSRF, đăng nhập, sở hữu đơn, rollback, gửi lại và tranh tồn kho.");
