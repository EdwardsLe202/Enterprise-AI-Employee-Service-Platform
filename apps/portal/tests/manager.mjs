import assert from "node:assert/strict";
import { test } from "node:test";
import { chromium } from "playwright";
import { portal, signIn } from "./local-account.mjs";

const button = (page, name) => page.getByRole("button", { name, exact: true });
async function snapshot(page, name) {
  await page.evaluate(() => document.fonts.ready);
  assert.ok(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth));
  if (process.env.MANAGER_SCREENSHOTS)
    await page.screenshot({
      path: `${process.env.MANAGER_SCREENSHOTS}/${name}.png`,
      fullPage: true,
    });
}

test("HR transfers An while both manager pages stay open", async () => {
  const browser = await chromium.launch();
  try {
    const ha = await signIn(browser, "ha");
    const mai = await signIn(browser, "mai");
    const hr = await signIn(browser, "linh");
    assert.equal(await ha.locator('a[href="/hr"]').count(), 0);
    assert.equal(await hr.locator('a[href="/manager"]').count(), 0);
    await mai.getByText("Chưa có nhân viên được phân công.").waitFor();
    await ha.getByRole("button", { name: /EMP001/ }).click();
    await ha.getByText("Sảnh lễ tân tầng 1").waitFor();
    await ha.getByText(/09:00.*09:30/).waitFor();
    assert.equal(await button(ha, "Hoàn thành").count(), 1);
    assert.equal(await ha.getByText("Chỉ xem").count(), 2);
    await snapshot(ha, "manager");
    await ha.setViewportSize({ width: 360, height: 820 });
    await button(ha, "Giao diện tối").click();
    await snapshot(ha, "manager-mobile");
    await ha.getByLabel("Ngày hẹn").fill("2027-01-05");
    await ha.getByText("Không có cuộc hẹn trong ngày này.").waitFor();
    await button(ha, "Tất cả ngày").click();
    await ha.getByText("Sảnh lễ tân tầng 1").waitFor();
    const response = await ha.request.get(portal + "/api/v1/manager/onboarding");
    const an = (await response.json()).items.find((row) => row.employee_no === "EMP001");
    const detail = portal + "/api/v1/employees/" + an.id + "/onboarding";
    assert.equal((await mai.request.get(detail)).status(), 404);
    await hr.getByLabel("Tìm hồ sơ").fill("EMP001");
    await hr.getByRole("button", { name: /EMP001/ }).click();
    await button(hr, "Đổi quản lý").click();
    await hr.getByLabel("Quản lý mới").selectOption({ label: "Mai · MGR03" });
    await snapshot(hr, "transfer");
    await button(hr, "Xác nhận đổi quản lý").click();
    await hr.getByText("Đã lưu phân công quản lý.").waitFor();
    assert.equal((await ha.request.get(detail)).status(), 404);
    assert.equal((await mai.request.get(detail)).status(), 200);
    await ha.getByText(/Phân công đã thay đổi/).waitFor();
    assert.doesNotMatch(await ha.getByRole("main").innerText(), /EMP001|Sảnh lễ tân|Nhận thiết bị/);
    await snapshot(ha, "previous-manager");
    await mai.getByRole("button", { name: /EMP001/ }).click();
    await button(mai, "Hoàn thành").click();
    await button(mai, "Xác nhận hoàn thành").click();
    await mai.getByText("Đã hoàn thành", { exact: true }).waitFor();
    assert.equal(await button(mai, "Hoàn thành").count(), 0);
    await snapshot(mai, "completed");
    await ha.reload();
    await ha.getByRole("button", { name: /EMP002/ }).waitFor();
    assert.doesNotMatch(await ha.getByRole("main").innerText(), /EMP001|Sảnh lễ tân/);
    await hr.goto(portal + "/manager");
    await hr.getByText("Bạn không có quyền truy cập trang này.").waitFor();
  } finally {
    await browser.close();
  }
});
