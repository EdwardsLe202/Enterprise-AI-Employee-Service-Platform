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
    test(`${width} px · ${theme} · public invitation and protected workspace`, async () => {
      const page = await browser.newPage({ viewport: { width, height: 900 } });
      try {
        await page.goto(`${url}/dashboard`);
        await page.waitForURL(`${url}/invitation`);
        assert.equal(await page.locator("html").getAttribute("lang"), "vi");
        if (theme === "dark") await page.getByRole("button", { name: "Giao diện tối" }).click();
        await page.getByText(/Hãy mở liên kết/).waitFor();
        assert.equal(await page.locator("input").count(), 0);
        await checkLayout(page, `public-${width}-${theme}`);
      } finally {
        await page.close();
      }
    });
  }
}

test("the invitation reflows at 360 px with doubled text", async () => {
  const page = await browser.newPage({ viewport: { width: 360, height: 800 } });
  try {
    await page.goto(`${url}/invitation`);
    await page.addStyleTag({ content: "html { font-size: 200% }" });
    await page.getByText(/Hãy mở liên kết/).waitFor();
    await checkLayout(page, "invitation-360-enlarged");
  } finally {
    await page.close();
  }
});
