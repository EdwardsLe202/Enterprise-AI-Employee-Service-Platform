// Run after make invite against the synthetic local stack. Never print links or codes.
import assert from "node:assert/strict";
import { test } from "node:test";
import { setTimeout as delay } from "node:timers/promises";
import { chromium } from "playwright";
import { checkNavigation } from "./navigation.mjs";

const portal = process.env.PORTAL_URL ?? "http://localhost:3000";
const mailpit = process.env.MAILPIT_URL ?? "http://127.0.0.1:8025";
for (const base of [portal, mailpit]) {
  assert.match(base, /^http:\/\/(localhost|127\.0\.0\.1):\d+$/);
}

async function latest(subject, skip, recipient = "an@example.test") {
  for (let attempt = 0; attempt < 25; attempt++) {
    const result = await fetch(`${mailpit}/api/v1/messages`);
    const message = (await result.json()).messages.find(item =>
      item.Subject === subject && item.To[0].Address === recipient && item.ID !== skip);
    if (message) return message.ID;
    if (skip === undefined) return null;
    await delay(200);
  }
  throw new Error("Expected a new local verification message");
}

async function content(id) {
  const response = await fetch(`${mailpit}/api/v1/message/${id}`);
  return (await response.json()).Text;
}

test("Mailpit invitation, keyboard correction, protected schedule and sign-out", async () => {
  const id = await latest("Thư mời nhận việc");
  assert.ok(id, "Run make invite first");
  const link = (await content(id)).split("\n").find(line => line.startsWith(`${portal}/invitation#token=`));
  assert.ok(link, "Check the configured local portal origin");
  const previous = await latest("Mã xác minh đăng nhập");
  const browser = await chromium.launch();
  try {
    const context = await browser.newContext({ viewport: { width: 360, height: 860 }, reducedMotion: "reduce" });
    const page = await context.newPage();
    const capture = async name => {
      if (!process.env.NAV_SCREENSHOTS) return;
      await page.evaluate(() => window.scrollTo(0, 0));
      await page.screenshot({ path: `${process.env.NAV_SCREENSHOTS}/${name}.png` });
    };
    page.setDefaultTimeout(8000);
    const button = name => page.getByRole("button", { name, exact: true });
    const main = page.getByRole("main");
    const press = key => page.keyboard.press(key);
    const assertFit = async () => {
      await page.evaluate(() => document.fonts.ready);
      assert.ok(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth));
    };
    await page.goto(link).catch(() => { throw new Error("Local invitation failed to load"); });
    await button("Gửi mã xác minh").waitFor();
    assert.ok(!new URL(page.url()).hash);
    await button("Giao diện tối").click();
    await button("Gửi mã xác minh").click();
    const field = page.getByLabel("Mã xác minh", { exact: true });
    await field.waitFor();
    const mail = await latest("Mã xác minh đăng nhập", previous);
    const code = (await content(mail)).match(/\b[0-9]{6}\b/)?.[0];
    assert.ok(code);
    const wrong = String((Number(code) + 1) % 1000000).padStart(6, "0");
    const enlarged = await page.addStyleTag({ content: "html { font-size: 200% }" });
    await field.fill(wrong);
    await assertFit();
    assert.ok(await field.evaluate(el => el.scrollWidth <= el.clientWidth));
    await enlarged.evaluate(el => el.remove());
    await press("Enter");
    await main.getByRole("alert").filter({ hasText: /chưa đúng/ }).waitFor();
    assert.ok(await field.evaluate(el => el === document.activeElement));
    await page.keyboard.type(code);
    await press("Enter");
    await page.waitForURL(`${portal}/dashboard`);
    await main.getByRole("heading", { name: "Xin chào, An!" }).waitFor();
    assert.equal(await button("Giao diện tối").getAttribute("aria-pressed"), "true");
    const cookies = await page.context().cookies();
    const session = cookies.find(c => c.name === "portal_session");
    assert.ok(session?.secure && session.httpOnly && session.sameSite === "Lax");
    const date = page.getByLabel("Ngày xem lịch");
    await date.fill("2027-01-04");
    await main.getByText("09:00 – 09:30").waitFor();
    await main.getByText("Sảnh lễ tân tầng 1").waitFor();
    await main.getByText("Hà", { exact: true }).waitFor();
    await main.getByText("Đón nhân viên mới").waitFor();
    assert.doesNotMatch(await main.innerText(), /Bình|Phòng họp B/);
    const menu = button("Menu");
    await button("Giao diện tối").focus();
    await press("Tab");
    assert.ok(await menu.evaluate(el => el.matches(":focus-visible")));
    await press("Enter");
    await press("Tab");
    await press("Escape");
    assert.ok(await menu.evaluate(el => el.matches(":focus-visible")));
    assert.equal(await menu.getAttribute("aria-expanded"), "false");
    await menu.click();
    await capture("menu-360-dark");
    await page.getByText("Trợ giúp", { exact: true }).click();
    await page.waitForURL("**/dashboard#support");
    await page.locator("summary").first().click();
    assert.equal(await page.locator("details[open]").count(), 1);
    for (const width of [360, 768, 1440]) {
      await page.setViewportSize({ width, height: 900 });
      for (const theme of ["dark", "light"]) {
        if ((await button("Giao diện tối").getAttribute("aria-pressed") === "true") !== (theme === "dark")) {
          await button("Giao diện tối").click();
        }
        await assertFit();
        if (width > 360) {
          const header = await page.locator("header").boundingBox();
          assert.ok(header.height < 100, "Navigation should fit on a single row");
          await capture(`dashboard-${width}-${theme}`);
        }
      }
    }
    await date.fill("2027-01-05");
    await main.getByText(/không có cuộc hẹn/).waitFor();
    await page.route("**/api/v1/me/schedule?*", route => route.fulfill({ status: 503 }), { times: 1 });
    await date.fill("2027-01-04");
    await main.getByRole("alert").waitFor();
    await button("Thử lại").click();
    await main.getByText("09:00 – 09:30").waitFor();
    await checkNavigation(page, portal);
    const sibling = await page.context().newPage();
    let hrReads = 0;
    sibling.on("request", req => {
      if (new URL(req.url()).pathname.startsWith("/api/v1/hr/")) hrReads++;
    });
    await sibling.goto(`${portal}/hr`);
    await sibling.getByText("Bạn không có quyền truy cập trang này.").waitFor();
    assert.equal(hrReads, 0);
    assert.equal(await sibling.locator('a[href="/hr"]').count(), 0);
    assert.equal((await sibling.request.get(`${portal}/api/v1/hr/employees`)).status(), 403);
    await sibling.goto(`${portal}/dashboard`);
    await sibling.getByRole("heading", { name: "Xin chào, An!" }).waitFor();
    await button("Đăng xuất").click();
    await sibling.waitForURL(`${portal}/invitation`, { timeout: 5000 });
    await sibling.close();
    await page.waitForURL(`${portal}/invitation`);
    assert.ok(!(await page.context().cookies()).some(c => c.name === "portal_session"));
    await page.goto(`${portal}/dashboard`);
    await page.waitForURL(`${portal}/invitation`);
    assert.equal((await page.request.get(`${portal}/api/v1/me/schedule`)).status(), 401);

    if (process.env.TEST_SECOND_PROFILE === "1") {
      const recipient = "binh@example.test";
      const id = await latest("Thư mời nhận việc", undefined, recipient);
      assert.ok(id, "Issue the second invitation through make test-login");
      const next = (await content(id)).split("\n").find(line => line.startsWith(`${portal}/invitation#token=`));
      const prior = await latest("Mã xác minh đăng nhập", undefined, recipient);
      assert.ok(next);
      await page.goto(next).catch(() => { throw new Error("Second invitation failed to load"); });
      await button("Gửi mã xác minh").click();
      await field.waitFor();
      const verification = await latest("Mã xác minh đăng nhập", prior, recipient);
      const digits = (await content(verification)).match(/\b[0-9]{6}\b/)?.[0];
      assert.ok(digits);
      await field.fill(digits);
      await press("Enter");
      await page.waitForURL(`${portal}/dashboard`);
      await main.getByRole("heading", { name: "Xin chào, Bình!" }).waitFor();
      await date.fill("2027-01-04");
      await main.getByText("10:00 – 10:30").waitFor();
      await main.getByText("Phòng họp B").waitFor();
      assert.doesNotMatch(await main.innerText(), /Xin chào, An|Sảnh lễ tân tầng 1|09:00/);
      // Revoke the session outside this tab, without a broadcast. The active
      // workspace must eventually discover the change through its own /me check.
      const me = await (await page.request.get(`${portal}/api/v1/me`)).json();
      const other = await browser.newContext({ storageState: await context.storageState() });
      const revoked = await other.request.delete(`${portal}/api/v1/auth/session`, {
        headers: { Origin: portal, "X-CSRF-Token": me.csrf_token },
      });
      assert.equal(revoked.status(), 204);
      await other.close();
      assert.ok((await context.cookies()).some(cookie => cookie.name === "portal_session"));
      await page.waitForURL(`${portal}/invitation`, { timeout: 40000 });
    }
  } finally {
    await browser.close();
  }
});
