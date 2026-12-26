import assert from "node:assert/strict";
import { after, before, test } from "node:test";
import { chromium } from "playwright";

const url = process.env.PORTAL_URL ?? "http://127.0.0.1:3000";
const captures = process.env.STATUS_SCREENSHOTS;
let browser;
before(async () => { browser = await chromium.launch(); });
after(async () => { await browser?.close(); });

async function expectFocus(button) {
  assert.ok(await button.evaluate((el) => {
    const style = getComputedStyle(el);
    return el.matches(":focus-visible") && style.outlineStyle !== "none" &&
      parseFloat(style.outlineWidth) >= 2;
  }), "keyboard focus should be visible");
}

// Read the active CSS properties rather than maintaining a second palette here.
async function checkContrast(page) {
  const colors = await page.evaluate(() => {
    const root = getComputedStyle(document.documentElement);
    const roles = [
      "page", "surface", "raised", "ink", "muted", "info", "success", "warning",
      "error", "action", "action-hover", "on-action", "field", "focus",
    ];
    return Object.fromEntries(roles.map(role => [role, root.getPropertyValue("--" + role).trim()]));
  });
  function luminance(role) {
    const hex = colors[role].replace(/^#([a-f0-9])([a-f0-9])([a-f0-9])$/i, "#$1$1$2$2$3$3");
    assert.match(hex, /^#[a-f0-9]{6}$/i, role);
    const [r, g, b] = hex.slice(1).match(/../g).map(byte => {
      const v = parseInt(byte, 16) / 255;
      return v <= 0.04045 ? v / 12.92 : ((v + 0.055) / 1.055) ** 2.4;
    });
    return r * 0.2126 + g * 0.7152 + b * 0.0722;
  }
  function check(fg, bg, minimum) {
    const [low, high] = [luminance(fg), luminance(bg)].sort((a, b) => a - b);
    const ratio = (high + 0.05) / (low + 0.05);
    assert.ok(ratio >= minimum, `${fg} on ${bg} has contrast ${ratio.toFixed(2)}`);
  }
  for (const bg of ["page", "surface", "raised"]) {
    for (const fg of ["ink", "muted", "info", "success", "warning", "error"]) check(fg, bg, 4.5);
    for (const fg of ["field", "focus"]) check(fg, bg, 3);
  }
  check("on-action", "action", 4.5);
  check("on-action", "action-hover", 4.5);
}

async function checkScreen(page, status, title, name) {
  const panel = page.locator(`section[data-status="${status}"]`);
  await panel.waitFor();
  await page.evaluate(() => document.fonts.ready);
  const heading = panel.getByRole("heading");
  assert.equal(await heading.innerText(), title);
  assert.ok(await heading.evaluate(el =>
    getComputedStyle(el).fontFamily.includes("Be Vietnam Pro") &&
    document.fonts.check('600 16px "Be Vietnam Pro"', el.textContent)
  ));
  assert.equal(await panel.getByRole("status").getAttribute("aria-atomic"), "true");
  assert.ok(await page.evaluate(() =>
    document.documentElement.scrollWidth <= innerWidth &&
    [...document.querySelectorAll("button")].every((el) =>
      el.offsetHeight >= 44 && el.offsetWidth >= 44 && el.scrollWidth <= el.clientWidth + 1)
  ), "the layout must reflow and keep both buttons usable");
  if (captures) {
    await page.screenshot({ path: `${captures}/${name}-${status}.png`, fullPage: true });
  }
}

for (const dark of [false, true]) {
  for (const [width, scale] of [[1440, 100], [360, 100], [360, 200], [320, 200]]) {
    const name = `${dark ? "dark" : "light"}-${width}-${scale}`;
    test(name, { timeout: 25000 }, async (t) => {
      const page = await browser.newPage({
        viewport: { width, height: width === 360 ? 800 : 900 },
        timezoneId: "Asia/Ho_Chi_Minh",
        reducedMotion: "reduce",
      });
      t.after(() => page.close());
      page.setDefaultTimeout(5000);
      await page.clock.setFixedTime(new Date("2027-01-04T02:00:00Z"));
      const errors = [];
      page.on("pageerror", (error) => errors.push(error.message));

      // Keep the first response pending until keyboard and loading checks finish.
      const first = Promise.withResolvers();
      const responses = [first.promise, 503, 502, 200];
      let requests = 0;
      await page.route("**/health/ready", async (route) => {
        const status = await responses[requests++];
        const states = { 200: "ready", 503: "unavailable", 502: "unreachable" };
        await route.fulfill({ status, json: { status: states[status] } });
      });
      const initialRequest = page.waitForRequest("**/health/ready");
      await page.goto(url);
      await initialRequest;
      await page.evaluate((percent) => {
        document.documentElement.style.fontSize = percent + "%";
      }, scale);
      assert.equal(await page.locator("html").getAttribute("lang"), "vi");
      const toggle = page.getByRole("button", { name: "Giao diện tối" });
      const retry = page.locator("footer button");
      await page.keyboard.press("Tab");
      await expectFocus(toggle);
      if (dark) await page.keyboard.press("Space");
      assert.equal(await toggle.getAttribute("aria-pressed"), String(dark));
      await checkContrast(page);
      await page.keyboard.press("Tab");
      await expectFocus(retry);
      assert.equal(await retry.getAttribute("aria-disabled"), "true");
      await page.keyboard.press("Enter");
      await checkScreen(page, "checking", "Đang kiểm tra…", name);
      assert.equal(requests, 1);
      first.resolve(200);
      await checkScreen(page, "ready", "Hệ thống sẵn sàng", name);
      assert.equal(await retry.getAttribute("aria-disabled"), "false");
      for (const [status, title] of [["unavailable", "Tạm gián đoạn"], ["unreachable", "Mất kết nối"]]) {
        await expectFocus(retry);
        await page.keyboard.press("Enter");
        await checkScreen(page, status, title, name);
      }
      await page.keyboard.press("Space");
      await page.locator('[data-status="ready"]').waitFor();
      await expectFocus(retry);
      assert.equal(requests, 4);
      assert.deepEqual(errors, []);
    });
  }
}
