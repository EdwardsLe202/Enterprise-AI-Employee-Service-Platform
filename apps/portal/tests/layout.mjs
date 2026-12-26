import assert from "node:assert/strict";
import { after, before, test } from "node:test";
import { chromium } from "playwright";

const url = process.env.PORTAL_URL ?? "http://127.0.0.1:3000";
const captures = process.env.LAYOUT_SCREENSHOTS;
let browser;
before(async () => { browser = await chromium.launch(); });
after(async () => { await browser?.close(); });

async function checkLayout(page, name) {
  await page.evaluate(() => document.fonts.ready);
  assert.ok(await page.evaluate(() => document.documentElement.scrollWidth <= window.innerWidth), name);
  assert.equal(await page.locator("h1").count(), 1);
  assert.equal(await page.locator("main").count(), 1);
  if (captures) await page.screenshot({ path: `${captures}/${name}.png`, fullPage: true });
}

for (const width of [360, 768, 1440]) {
  for (const theme of ["light", "dark"]) {
    test(`${width} px · ${theme} · direct routes and keyboard journey`, async () => {
      const page = await browser.newPage({ viewport: { width, height: 900 }, reducedMotion: "reduce" });
      const errors = [];
      page.on("pageerror", error => errors.push(error.message));
      page.setDefaultTimeout(5000);
      const button = name => page.getByRole("button", { name, exact: true });
      const toggle = button("Giao diện tối");
      const press = key => page.keyboard.press(key);
      const suffix = `${width}-${theme}`;
      try {
        for (const route of ["dashboard", "invitation"]) {
          const response = await page.goto(`${url}/${route}`);
          assert.equal(response.status(), 200);
          assert.equal(new URL(page.url()).pathname, `/${route}`);
          assert.equal(await page.locator("html").getAttribute("lang"), "vi");
          if (theme === "dark") await toggle.click();
          await checkLayout(page, `${route}-${suffix}`);
        }

        await button("Nhận mã mẫu").click();
        await press("Tab");
        const field = page.getByLabel("Mã xác minh", { exact: true });
        assert.ok(await field.evaluate(el => el === document.activeElement));
        await page.keyboard.type("111111");
        await press("Enter");
        await page.getByRole("alert").filter({ hasText: /chưa đúng/ }).waitFor();
        assert.ok(await field.evaluate(el => el === document.activeElement));
        await checkLayout(page, `incorrect-${suffix}`);
        await page.keyboard.type("042715");
        await press("Enter");
        await page.waitForURL(`${url}/dashboard`);
        await page.getByText("09:00 – 09:30").waitFor();
        await page.locator(`button[aria-label="Giao diện tối"][aria-pressed="${theme === "dark"}"]`).waitFor();
        const menu = button("Menu");
        const nav = page.getByRole("navigation");
        if (width === 360) {
          assert.ok(await nav.isHidden());
          await toggle.focus();
          await press("Tab");
          assert.ok(await menu.evaluate(el => el.matches(":focus-visible")));
          await press("Enter");
          await nav.waitFor();
          await press("Tab");
          assert.ok(await nav.getByRole("link").first().evaluate(el => el === document.activeElement));
          await press("Escape");
          assert.ok(await menu.evaluate(el => el.matches(":focus-visible")));
          assert.equal(await menu.getAttribute("aria-expanded"), "false");
          await menu.click();
        } else {
          assert.ok(await menu.isHidden());
        }
        await nav.getByText("Trợ giúp").click();
        await page.waitForURL("**/dashboard#support");
        if (width === 360) assert.ok(await nav.isHidden());
        const question = page.locator("summary").first();
        await question.click();
        assert.equal(await page.locator("details[open]").count(), 1);

        const fixture = page.getByRole("combobox");
        for (const state of ["loading", "empty", "denied", "error"]) {
          await fixture.selectOption(state);
          const main = page.getByRole("main");
          await main.getByRole(state === "error" ? "alert" : "status").waitFor();
          assert.doesNotMatch(await main.innerText(), /Chị Hà|Xin chào|Sảnh lễ tân|Đón nhân viên mới/);
          await checkLayout(page, `${state}-${suffix}`);
        }
        await button("Thử lại").click();
        await page.getByText("Đang tải lịch đón…").waitFor();
        await page.getByText("09:00 – 09:30").waitFor();
        await button("Làm mới").click();
        await page.getByText("Đang tải lịch đón…").waitFor();
        await page.getByText("Sảnh lễ tân tầng 1").waitFor();
        assert.deepEqual(errors, []);
      } finally {
        await page.close();
      }
    });
  }
}

test("public and workspace layouts reflow at 360 px with doubled text", async () => {
  const page = await browser.newPage({ viewport: { width: 360, height: 800 } });
  try {
    for (const route of ["invitation", "dashboard"]) {
      await page.goto(`${url}/${route}`);
      await page.addStyleTag({ content: "html { font-size: 200% }" });
      await checkLayout(page, `${route}-360-enlarged`);
      if (route === "invitation") {
        await page.getByText("Nhận mã mẫu").click();
        const input = page.getByRole("textbox");
        await input.fill("042715");
        assert.ok(await input.evaluate(el => el.scrollWidth <= el.clientWidth), "All six digits fit");
        await checkLayout(page, "code-360-enlarged");
      }
    }
  } finally {
    await page.close();
  }
});
