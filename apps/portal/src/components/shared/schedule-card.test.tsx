import { afterEach, expect, it, vi } from "vitest";
import { cleanup, render, screen } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { ScheduleCard } from "./schedule-card";

afterEach(cleanup);

const appointment = {
  date: "Thứ Hai", time: "09:00", location: "Sảnh", office: "Hà Nội",
  host: "Hà", role: "Quản lý",
};

it("displays the supplied appointment and removes it on refresh or expiry", () => {
  const ready = <ScheduleCard title="Lịch" state="ready" appointment={appointment} />;
  const { rerender } = render(ready);
  for (const value of Object.values(appointment)) expect(screen.getByText(value)).toBeTruthy();
  for (const state of ["loading", "denied", "empty"] as const) {
    rerender(ready);
    rerender(<ScheduleCard title="Lịch" state={state} message={state} />);
    expect(screen.getByRole("status").textContent).toBe(state);
    expect(screen.queryByText(appointment.host)).toBeNull();
    expect(screen.queryByRole("button")).toBeNull();
  }
});

it("offers keyboard retry only for a recoverable error", async () => {
  const retry = vi.fn();
  const user = userEvent.setup();
  render(<ScheduleCard title="Lịch" state="error" message="Mất kết nối" onRetry={retry} />);
  expect(screen.getByRole("alert").textContent).toBe("Mất kết nối");
  await user.tab();
  await user.keyboard("{Enter}");
  expect(retry).toHaveBeenCalledTimes(1);
});
