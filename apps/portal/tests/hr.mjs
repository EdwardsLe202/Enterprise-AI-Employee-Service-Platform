// Exercise only the local stack with a fresh single-use HR link.
import assert from "node:assert/strict";
import { test } from "node:test";
import { chromium } from "playwright";

const portal = process.env.PORTAL_URL ?? "http://localhost:3000";
const mailpit = process.env.MAILPIT_URL ?? "http://127.0.0.1:8025";
for (const url of [portal, mailpit]) assert.match(url, /^http:\/\/(localhost|127\.0\.0\.1):\d+$/);

const button = (page, name) => page.getByRole("button", { name, exact: true });
const click = (page, name) => button(page, name).click();
async function capture(page, name) {
  await page.evaluate(() => document.fonts.ready);
  assert.ok(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth), name);
  if (process.env.HR_SCREENSHOTS)
    await page.screenshot({ path: `${process.env.HR_SCREENSHOTS}/${name}.png` });
}

async function openHR(page) {
  const list = await (await fetch(mailpit + "/api/v1/messages")).json();
  const item = list.messages.find(
    (m) => m.Subject === "Đăng nhập HR · Linh" && m.To[0].Address === "linh@example.test",
  );
  assert.ok(item, "Run make hr-login first");
  const message = await (await fetch(mailpit + "/api/v1/message/" + item.ID)).json();
  const url = message.Text.split("\n").find((line) => line.startsWith(portal + "/invitation#hr="));
  assert.ok(url);
  await page.goto(url).catch(() => {
    throw new Error("Cannot open local HR sign-in");
  });
  await button(page, "Vào trang nhân sự").waitFor();
  assert.ok(!new URL(page.url()).hash);
  await click(page, "Vào trang nhân sự");
  await page.waitForURL(portal + "/hr");
  await page.getByRole("link", { name: "Tiếp nhận" }).waitFor();
  await page.getByRole("table").waitFor();
}

test("HR directory, invitation and concurrent schedule editors", async () => {
  const browser = await chromium.launch();
  try {
    const context = await browser.newContext({
      viewport: { width: 1440, height: 980 },
      timezoneId: "America/New_York",
    });
    context.setDefaultTimeout(8000);
    const page = await context.newPage();
    await openHR(page);
    await capture(page, "directory");
    await click(page, "Dạng thẻ");
    await capture(page, "grid");
    await click(page, "Danh sách");
    await click(page, "Giao diện tối");
    for (const width of [1024, 768, 360]) {
      await page.setViewportSize({ width, height: 860 });
      await capture(page, "dark-" + width);
      const filters = page.getByRole("group", { name: "Lọc theo tiến độ" });
      assert.ok(
        await filters
          .getByRole("button")
          .evaluateAll((items) => items.every((item) => item.scrollWidth <= item.clientWidth + 1)),
        "Filter labels should fit at " + width,
      );
    }
    await click(page, "Giao diện tối");
    await click(page, "Thêm hồ sơ");
    await capture(page, "phone-form");
    await page.keyboard.press("Escape");
    await page.setViewportSize({ width: 1440, height: 980 });
    await page.getByLabel("Văn phòng", { exact: true }).selectOption({ index: 1 });
    await page.getByRole("table").waitFor();
    await page.getByLabel("Ngày nhận việc").fill("2027-01-04");
    await page.getByRole("table").waitFor();
    await page.getByLabel("Tìm hồ sơ").fill("EMP001");
    await page.getByRole("button", { name: /EMP001/ }).click();
    await page.getByText("Đón nhân viên", { exact: true }).waitFor();
    await capture(page, "profile");
    await click(page, "Đóng");
    await click(page, "Thêm hồ sơ");
    const dialog = page.getByRole("dialog");
    const number = "QA" + Date.now().toString().slice(-9);
    await dialog.getByLabel("Họ và tên").fill("Lê Hải Đăng");
    await dialog.getByLabel("Mã nhân viên").fill(number);
    await dialog.getByLabel("Ngày nhận việc").fill("2027-01-12");
    await dialog.getByLabel("Tìm người quản lý").fill("ha");
    await dialog.getByRole("radio", { name: /Hà/ }).check();
    await capture(page, "new-profile");
    await click(page, "Tạo hồ sơ");
    await dialog.getByText("Đã tạo hồ sơ.").waitFor();
    await click(page, "Gửi thư mời");
    await dialog.getByLabel("Email nhận thư").fill("qa-onboarding@example.test");
    await click(page, "Gửi thư mời");
    await dialog.getByText("Đã gửi thư mời.").waitFor();
    await click(page, "Gửi lại thư mời");
    await click(page, "Gửi thư mời");
    await dialog.getByText("Đã gửi thư mời.").waitFor();
    await click(page, "Thu hồi");
    await click(page, "Xác nhận thu hồi");
    await dialog.getByText("Đã thu hồi thư mời.").waitFor();
    await click(page, "Thêm lịch hẹn");
    await dialog.getByLabel("Loại lịch hẹn").selectOption("ORIENTATION");
    await dialog.getByLabel("Địa điểm").fill("Phòng họp A");
    await dialog.getByLabel("Kết thúc").fill("2027-01-12T08:30");
    await click(page, "Lưu lịch hẹn");
    await dialog.getByRole("alert").filter({ hasText: "Giờ kết thúc phải sau giờ bắt đầu." }).waitFor();
    assert.equal(await dialog.getByLabel("Địa điểm").inputValue(), "Phòng họp A");
    await dialog.getByLabel("Kết thúc").fill("2027-01-12T09:30");
    await click(page, "Lưu lịch hẹn");
    await dialog.getByText(/09:00 – 09:30/).waitFor();
    await click(page, "Sửa lịch Định hướng");

    const other = await context.newPage();
    await other.goto(portal + "/hr");
    await other.getByLabel("Tìm hồ sơ").fill(number);
    await other.getByRole("button", { name: new RegExp(number) }).click();
    await click(other, "Sửa lịch Định hướng");
    await other.getByLabel("Địa điểm").fill("Phòng họp B");
    await page.bringToFront();
    await page.getByLabel("Bắt đầu").fill("2027-01-12T09:15");
    await click(page, "Lưu lịch hẹn");
    await dialog.getByText(/09:15 – 09:30/).waitFor();
    await other.bringToFront();
    const stale = other.waitForResponse((r) => r.request().method() === "PATCH");
    await click(other, "Lưu lịch hẹn");
    assert.equal((await stale).status(), 409);
    await other.getByRole("alert").filter({ hasText: "Lịch đã thay đổi" }).waitFor();
    assert.ok(await other.getByLabel("Địa điểm").isDisabled());
    await capture(other, "conflict");
    await click(other, "Tải lại hồ sơ");
    await other.getByText(/09:15 – 09:30/).waitFor();
    await other.getByText("Phòng họp A", { exact: true }).waitFor();
    await click(other, "Sửa lịch Định hướng");
    await other.getByLabel("Địa điểm").fill("Phòng họp B");
    await click(other, "Lưu lịch hẹn");
    await other.getByText("Phòng họp B", { exact: true }).waitFor();
  } finally {
    await browser.close();
  }
});
