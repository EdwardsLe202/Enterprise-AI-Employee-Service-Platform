import assert from "node:assert/strict";

export const portal = process.env.PORTAL_URL ?? "http://localhost:3000";
const mailpit = process.env.MAILPIT_URL ?? "http://127.0.0.1:8025";
for (const url of [portal, mailpit]) assert.match(url, /^http:\/\/(localhost|127\.0\.0\.1):\d+$/);

export async function signIn(browser, person) {
  const { messages } = await (await fetch(mailpit + "/api/v1/messages")).json();
  const item = messages.find(
    (m) => m.Subject.startsWith("Đăng nhập ") && m.To[0].Address === person + "@example.test",
  );
  assert.ok(item, "Issue the local account handoff first");
  const message = await (await fetch(mailpit + "/api/v1/message/" + item.ID)).json();
  const hr = person === "linh";
  const link = message.Text.split("\n").find((line) =>
    line.startsWith(portal + "/invitation#" + (hr ? "hr" : "manager") + "="),
  );
  assert.ok(link);
  const page = await browser.newPage({
    viewport: { width: 1440, height: 960 },
    timezoneId: "America/New_York",
  });
  page.setDefaultTimeout(12000);
  await page.goto(link).catch(() => {
    throw new Error("Local handoff could not open");
  });
  const login = page.getByRole("button", { name: hr ? "Vào trang nhân sự" : "Vào trang quản lý" });
  await login.waitFor();
  assert.ok(!new URL(page.url()).hash);
  await login.click();
  await page.waitForURL(portal + (hr ? "/hr" : "/manager"));
  await page.getByRole("heading", { name: hr ? "Tiếp nhận nhân viên" : "Nhóm của tôi" }).waitFor();
  return page;
}
