import { afterEach, expect, it, vi } from "vitest";
import { cleanup, render, screen } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { CodeForm } from "./code-form";

afterEach(cleanup);

it("announces an invalid code, keeps focus and accepts a replacement with a leading zero", async () => {
  const user = userEvent.setup();
  const verify = vi.fn().mockResolvedValueOnce("invalid").mockResolvedValueOnce("verified");
  render(<CodeForm hint="6 chữ số" submitLabel="Xác minh" onVerify={verify} />);
  const input = screen.getByLabelText("Mã xác minh");
  await user.tab();
  await user.keyboard("123456{Enter}");
  const alert = screen.getByRole("alert");
  expect(alert.textContent).toContain("chưa đúng");
  expect(input.getAttribute("aria-describedby")?.split(" ")).toContain(alert.id);
  expect(input.getAttribute("aria-invalid")).toBe("true");
  expect(document.activeElement).toBe(input);
  await user.keyboard("012345{Enter}");
  expect(verify).toHaveBeenLastCalledWith("012345");
  expect(alert.textContent).toBe("");
  expect(screen.getByText("Đã xác minh")).toBeTruthy();
});

it("blocks repeated keyboard and pointer submits until the request settles", async () => {
  const user = userEvent.setup();
  let finish!: (result: "expired") => void;
  const verify = vi.fn(() => new Promise<"expired">((resolve) => { finish = resolve; }));
  render(<CodeForm hint="6 chữ số" submitLabel="Xác minh" onVerify={verify} />);
  await user.tab();
  await user.keyboard("123456{Enter}{Enter}");
  const button = screen.getByRole("button");
  expect(button.getAttribute("aria-disabled")).toBe("true");
  await user.click(button);
  expect(verify).toHaveBeenCalledTimes(1);
  finish("expired");
  await screen.findByText(/hết hạn/);
  expect(document.activeElement).toBe(screen.getByRole("textbox"));
  expect(button.getAttribute("aria-disabled")).toBe("false");
});

it("rejects malformed input locally and allows retry after a network failure", async () => {
  const user = userEvent.setup();
  const verify = vi.fn().mockRejectedValueOnce(new Error()).mockResolvedValueOnce("verified");
  render(<CodeForm hint="6 chữ số" submitLabel="Xác minh" onVerify={verify} />);
  await user.tab();
  await user.keyboard("abc{Enter}");
  expect(verify).not.toHaveBeenCalled();
  await user.keyboard("123456{Enter}");
  expect(screen.getByRole("alert").textContent).toContain("thử lại");
  await user.keyboard("{Enter}");
  expect(screen.getByText("Đã xác minh")).toBeTruthy();
});
