// Run only via scripts/check-policy-portal.sh against disposable Company A data.
import assert from "node:assert/strict";
import { readFile } from "node:fs/promises";
import { test } from "node:test";
import { setTimeout as delay } from "node:timers/promises";
import { chromium } from "playwright";
import { portal, signIn } from "./local-account.mjs";

const button = (page, name) => page.getByRole("button", { name, exact: true });
const click = (page, name) => button(page, name).click();
const screen = process.env.POLICY_SCREENSHOTS;
const url = portal + "/hr/documents";
const file = (name, text) => ({ name, mimeType: "text/markdown", buffer: Buffer.from(text) });

async function capture(page, name) {
  await page.evaluate(() => document.fonts.ready);
  assert.ok(await page.evaluate(() => [document.documentElement, ...document.querySelectorAll("dialog")]
    .every(el => el.scrollWidth <= el.clientWidth + 1)), name);
  if (screen) await page.screenshot({
    path: screen + "/" + name + ".png",
    mask: [page.locator("main section > div:first-child > span:last-child")],
    maskColor: "#d6e6dd",
  });
}

async function request(page, path, data, method = "POST") {
  return page.evaluate(async ({ path, data, method }) => {
    const { csrf_token } = await (await fetch("/api/v1/me")).json();
    const res = await fetch("/api/v1/hr/" + path, {
      method, headers: { "Content-Type": "application/json", "X-CSRF-Token": csrf_token,
        "Idempotency-Key": crypto.randomUUID() },
      body: JSON.stringify(data),
    });
    if (!res.ok) throw new Error("Fixture request failed " + res.status);
    return res.json();
  }, { path, data, method });
}

test("HR reviews evidence, imports drafts and resolves a concurrent edit", async () => {
  const items = JSON.parse(await readFile(process.env.POLICY_ROWS, "utf8"));
  assert.equal(items.length, 34);
  assert.equal(items.flatMap(row => row.faqs).length, 108);
  const browser = await chromium.launch();
  let page;
  try {
    page = await signIn(browser, "linh");
    const results = await request(page, "documents/import", { items });
    assert.equal(results.items.length, 34);
    assert.ok(results.items.every(row => ["created", "unchanged"].includes(row.outcome)));
    await page.getByRole("link", { name: "Chính sách" }).click();
    await page.waitForURL(url);
    await page.getByRole("listitem").nth(9).waitFor();
    await capture(page, "library");
    await page.route("**/api/v1/hr/documents?*", route => route.abort(), { times: 1 });
    await click(page, "Tải lại");
    await page.getByText("Chưa tải được thư viện.").waitFor();
    await click(page, "Thử lại");
    await page.getByRole("listitem").nth(9).waitFor();
    await click(page, "Trang sau");
    await page.getByText("Trang 2", { exact: true }).waitFor();
    await page.getByRole("listitem").nth(9).waitFor();
    await click(page, "Trang trước");
    await page.getByLabel("Đối tượng", { exact: true }).selectOption("INVITEE");
    await page.getByText("Không có kết quả").waitFor();
    await click(page, "Xóa bộ lọc");
    await click(page, "Bản nháp");
    await page.getByLabel("Văn phòng", { exact: true }).selectOption({ label: "Hanoi" });
    const search = page.getByLabel("Tìm chính sách");
    await search.fill("Họp riêng");
    const meeting = page.getByRole("button", { name: /COM-901/ });
    await meeting.waitFor();
    await search.fill("COM-901");
    await meeting.click();
    const dialog = page.getByRole("dialog");
    await click(dialog, "Nguồn và FAQ");
    await dialog.getByText(items[0].faqs[0].question, { exact: true }).waitFor();
    await dialog.locator("summary").first().click();
    await dialog.getByText(/Clef · Dòng/).first().waitFor();
    await capture(page, "evidence");
    await page.keyboard.press("Escape");
    await dialog.waitFor({ state: "hidden" });
    await click(page, "Xóa bộ lọc");
    await click(page, "Giao diện tối");
    for (const width of [768, 360]) {
      await page.setViewportSize({ width, height: 880 });
      await page.getByRole("listitem").nth(9).waitFor();
      await capture(page, "library-dark-" + width);
    }
    await click(page, "Nhập tài liệu");
    const picker = dialog.locator("input[type=file]");
    await picker.setInputFiles(file("invalid.md", [255, 254]));
    await dialog.getByText(/Không đọc được/).waitFor();
    assert.ok(await button(dialog, "Nhập 0 bản nháp").isDisabled());
    await capture(page, "failed-upload");
    await page.setViewportSize({ width: 1440, height: 960 });
    const code = "IT-054";
    const title = "Bàn giao thiết bị";
    const raw = "# " + title + "\n\n<img src=x onerror=alert(1)>";
    await picker.setInputFiles([file(code + ".md", raw), file("COM-901.md", "# Trùng mã")]);
    await dialog.locator("summary").first().click();
    await dialog.getByText(/<img src/).waitFor();
    assert.equal(await dialog.locator("img").count(), 0);
    await dialog.getByRole("checkbox", { name: /Hanoi · Nhân viên/ }).check();
    // Lose a response after the server has committed, then retry the exact batch.
    let firstKey;
    const endpoint = "**/api/v1/hr/documents/import";
    await page.route(endpoint, async route => {
      firstKey = route.request().headers()["idempotency-key"];
      const response = await route.fetch();
      assert.ok(response.ok());
      await route.abort();
    }, { times: 1 });
    await click(dialog, "Nhập 2 bản nháp");
    await dialog.getByText(/Chưa nhận được kết quả/).waitFor();
    const retry = page.waitForRequest(endpoint);
    await click(dialog, "Nhập 2 bản nháp");
    assert.ok(firstKey && (await retry).headers()["idempotency-key"] === firstKey);
    await dialog.getByText("2 tệp đã xử lý · 1 tệp cần xem lại").waitFor();
    await dialog.getByText("Đã tạo bản nháp").waitFor();
    await capture(page, "results");
    await click(dialog, "Sửa và nhập lại tệp lỗi");
    await dialog.getByLabel("Mã chính sách").fill(code + "-FIX");
    await click(dialog, "Nhập 1 bản nháp");
    await dialog.getByText("1 tệp đã xử lý · 0 tệp cần xem lại").waitFor();
    await click(dialog, "Hoàn tất");
    await search.fill(code);
    await page.getByRole("button", { name: new RegExp(title + ".*" + code) }).click();
    await click(dialog, "Sửa phạm vi");
    await dialog.getByRole("checkbox", { name: /Hanoi · Người được mời/ }).check();
    const original = await (await page.request.get(portal + "/api/v1/hr/documents?search=" + code)).json();
    const other = original.items.find(item => item.code === code);
    await request(page, "document-versions/" + other.id, {
      document_version: other.document_version, audiences: other.audiences,
      valid_from_date: "2027-03-01", valid_to_date: null,
    }, "PATCH");
    await click(dialog, "Lưu phạm vi");
    await dialog.getByText(/Dữ liệu đã thay đổi/).waitFor();
    await dialog.getByText("Từ 01/03/2027").waitFor();
    assert.ok(await dialog.getByRole("checkbox", { name: /Hanoi · Người được mời/ }).isChecked());
    await dialog.getByLabel("Có hiệu lực từ").fill("2027-03-01");
    await click(dialog, "Lưu phạm vi");
    await dialog.getByText("Đã lưu thay đổi.").waitFor();
    await click(dialog, "Duyệt bản nháp");
    const data = await (await page.request.get(portal + "/api/v1/hr/documents?search=" + code)).json();
    const row = data.items.find(item => item.code === code);
    assert.equal(row.audiences.length, 2);
    assert.equal(row.status, "DRAFT");
    await request(page, "document-versions/" + row.id, {
      document_version: row.document_version, audiences: row.audiences,
      valid_from_date: "2027-04-01", valid_to_date: null,
    }, "PATCH");
    await click(dialog, "Xác nhận duyệt");
    await dialog.getByText(/Dữ liệu đã thay đổi/).waitFor();
    await dialog.getByText("Từ 01/04/2027").waitFor();
    assert.equal(await button(dialog, "Xác nhận duyệt").count(), 0);
    await click(dialog, "Duyệt bản nháp");
    await click(dialog, "Xác nhận duyệt");
    await dialog.getByText("Lập chỉ mục đang chờ").waitFor();
    await click(dialog, "Thêm phiên bản");
    assert.equal(await dialog.getByLabel("Có hiệu lực từ").inputValue(), "2027-04-01");
    await picker.setInputFiles(file("v2.md", "# " + "A".repeat(250) + "\n\nNhận tại quầy IT."));
    await click(dialog, "Tạo bản nháp");
    await dialog.getByText(code + " · Bản 2").waitFor();
    await dialog.getByRole("heading", { name: title }).waitFor();
    await dialog.getByText("Từ 01/04/2027").waitFor();
    await click(dialog, "Duyệt bản nháp");
    await dialog.getByLabel("Phiên bản cần thay thế").selectOption({ index: 1 });
    await capture(page, "replacement");
    await click(dialog, "Xác nhận thay thế");
    await dialog.getByText("Lập chỉ mục đang chờ").waitFor();
    await click(dialog, "Lịch sử");
    await dialog.getByText("Thay bằng bản 2").waitFor();
    await dialog.getByRole("button", { name: /Bản 1 .*Thay bằng bản 2/ }).click();
    await dialog.getByText(code + " · Bản 1").waitFor();
    await click(dialog, "Lịch sử");
    await dialog.getByRole("button", { name: /Bản 2 .*Đã duyệt/ }).click();
    await dialog.getByText(code + " · Bản 2").waitFor();
    await click(dialog, "Thu hồi");
    await click(dialog, "Quay lại");
    await click(dialog, "Thu hồi");
    await click(dialog, "Xác nhận thu hồi");
    await dialog.getByText("Gỡ chỉ mục đang chờ").waitFor();
    await click(dialog, "Lịch sử");
    assert.equal(await dialog.getByText("Đã thu hồi", { exact: true }).count(), 3);
    await page.keyboard.press("Escape");
    await dialog.waitFor({ state: "hidden" });

    const source = await browser.newPage();
    await source.setContent('<meta charset="UTF-8"><h1>Chính sách nghỉ phép</h1><p>Quy định của Công ty A</p>');
    const pdf = await source.pdf();
    await source.close();
    await click(page, "Nhập tài liệu");
    await picker.setInputFiles([
      { name: "HR-055.pdf", mimeType: "application/pdf", buffer: pdf },
      file("HR-056.md", "# Công tác"),
    ]);
    await dialog.getByRole("checkbox", { name: /Hanoi · Nhân viên/ }).check();
    await click(dialog, "Nhập 2 bản nháp");
    await dialog.getByText("2 tệp đã xử lý · 0 tệp cần xem lại").waitFor();
    await dialog.getByRole("listitem").filter({ hasText: "HR-055.pdf" }).getByRole("button").click();
    await dialog.getByText(/Chờ trích xuất nội dung/).waitFor();
    assert.equal(await button(dialog, "Duyệt bản nháp").count(), 0);
    const download = page.waitForEvent("download");
    await dialog.getByText("Tải tệp gốc").click();
    const saved = await download;
    assert.equal(saved.suggestedFilename(), "HR-055.pdf");
    assert.deepEqual(await readFile(await saved.path()), pdf);
    await capture(page, "pdf-pending");
  } catch (error) {
    if (page && process.env.POLICY_DEBUG) await page.screenshot({ path: process.env.POLICY_DEBUG });
    throw error;
  } finally {
    await browser.close();
  }
});

test("private URL redirects guests and denies a real invitee before loading policies", async () => {
  const browser = await chromium.launch();
  try {
    const page = await browser.newPage();
    page.setDefaultTimeout(10000);
    await page.goto(url);
    await page.waitForURL(portal + "/invitation");
    const mail = process.env.MAILPIT_URL + "/api/v1/";
    async function message(subject, previous) {
      for (let attempt = 0; attempt < 25; attempt++) {
        const { messages } = await (await fetch(mail + "messages")).json();
        const item = messages.find(m => m.To[0].Address === "an@example.test" &&
          m.Subject === subject && m.ID !== previous);
        if (item) return (await fetch(mail + "message/" + item.ID)).json();
        if (previous === undefined) return null;
        await delay(200);
      }
      throw new Error("No new local message");
    }
    const invite = await message("Thư mời nhận việc");
    const link = invite.Text.split("\n").find(line => line.startsWith(portal + "/invitation#token="));
    const subject = "Mã xác minh đăng nhập";
    const old = await message(subject);
    await page.goto(link).catch(() => { throw new Error("Invitation unavailable"); });
    await click(page, "Gửi mã xác minh");
    const otp = await message(subject, old?.ID ?? null);
    await page.getByLabel("Mã xác minh", { exact: true }).fill(otp.Text.match(/\b[0-9]{6}\b/)[0]);
    await page.keyboard.press("Enter");
    await page.waitForURL(portal + "/dashboard");
    await page.getByText("Xin chào, An!").waitFor();
    assert.equal(await page.locator('a[href="/hr/documents"]').count(), 0);
    let reads = 0;
    page.on("request", req => { if (req.url().includes("/api/v1/hr/doc")) reads++; });
    await page.goto(url);
    await page.getByText("Bạn không có quyền truy cập trang này.").waitFor();
    assert.equal(reads, 0);
    assert.ok([403, 404].includes((await page.request.get(portal + "/api/v1/hr/documents")).status()));
  } finally {
    await browser.close();
  }
});
