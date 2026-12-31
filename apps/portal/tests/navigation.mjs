import assert from "node:assert/strict";

async function changed(page) {
  await page.evaluate(() => {
    const channel = new BroadcastChannel("portal-session");
    channel.postMessage("changed");
    channel.close();
  });
}

export async function checkNavigation(page, portal) {
  const main = page.getByRole("main");
  const nav = page.getByRole("navigation");
  const taskLink = nav.getByRole("link", { name: "Công việc" });
  const tasks = main.getByRole("heading", { name: "Việc cần làm khi nhận việc" });
  await taskLink.click();
  await page.waitForURL("**/dashboard#tasks");
  await page.locator('a[href="/dashboard#tasks"][aria-current="location"]').waitFor();
  assert.ok(await page.locator("#tasks").evaluate(element => element === document.activeElement));

  const me = await (await page.request.get(`${portal}/api/v1/me`)).json();
  const original = "**/api/v1/me";
  let reads = 0;
  page.on("request", req => {
    if (new URL(req.url()).pathname === "/api/v1/me/tasks") reads++;
  });

  // Hold the next session response and verify that the previous workspace unmounts first.
  let resume;
  const wait = new Promise(resolve => { resume = resolve; });
  const mock = async (display_name, capabilities) => {
    await page.route(original, async route => {
      await wait;
      await route.fulfill({ json: { ...me, display_name, session_type: "account", capabilities } });
    }, { times: 1 });
    await changed(page);
  };
  await mock("HR", ["view_own_schedule", "issue_invitations"]);
  await main.getByText("Đang kiểm tra quyền truy cập…").waitFor();
  assert.ok(await nav.isHidden());
  assert.doesNotMatch(await main.innerText(), /Xin chào|Đón nhân viên mới|Hà/);
  resume();
  await main.getByText("Xin chào, HR!").waitFor();
  await main.getByRole("alert").filter({ hasText: /không có quyền/ }).waitFor();
  assert.ok(await taskLink.isHidden() && await tasks.isHidden());
  assert.equal(reads, 0);
  assert.deepEqual((await nav.getByRole("link").allTextContents()).map(text => text.trim()), ["Lịch đón", "Trợ giúp"]);

  await mock("Quản lý", ["view_own_schedule", "view_own_tasks", "view_reports"]);
  await main.getByText("Xin chào, Quản lý!").waitFor();
  await tasks.waitFor();
  assert.deepEqual((await nav.getByRole("link").allTextContents()).map(text => text.trim()), ["Lịch đón", "Công việc", "Trợ giúp", "Nhóm của tôi"]);
  assert.equal(reads, 1);

  await mock("HR", undefined);
  await page.getByText("Bạn không có quyền truy cập trang này.").waitFor();
  assert.ok(await nav.isHidden() && await tasks.isHidden());

  await page.route(original, route => route.fulfill({ status: 503 }), { times: 1 });
  await page.getByText("Kiểm tra lại").click();
  await main.getByRole("alert").waitFor();
  assert.ok(await nav.isHidden());
  await page.getByText("Thử lại", { exact: true }).click();
  await main.getByText("Xin chào, An!").waitFor();

  await page.route("**/api/v1/me/tasks", route => route.fulfill({ status: 403 }), { times: 1 });
  await page.getByRole("button", { name: "Làm mới" }).click();
  await page.getByText("Bạn không có quyền truy cập trang này.").waitFor();
  assert.ok(await nav.isHidden() && await tasks.isHidden());
  await page.getByText("Kiểm tra lại").click();
  await main.getByText("Xin chào, An!").waitFor();
}
