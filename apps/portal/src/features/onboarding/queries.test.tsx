import type { ReactNode } from "react";
import { useQueryClient } from "@tanstack/react-query";
import { act, cleanup, renderHook, waitFor } from "@testing-library/react";
import { afterEach, expect, it, vi } from "vitest";
import { WorkspaceQueries } from "../../providers/workspace-queries";
import { Session } from "../auth/workspace-context";
import { useDashboard } from "./dashboard/use-dashboard";
import { useBoard, useEmployee, useSaveChange } from "./hr/queries";

const deny = vi.fn();
function workspace(name: string, canReadTasks = true) {
  const profile = {
    display_name: name,
    csrf_token: "synthetic-" + name,
    start_date: "2027-01-04",
    today: "2027-01-01",
    capabilities: canReadTasks ? ["view_own_schedule", "view_own_tasks"] : ["view_own_schedule"],
    office: { name: "Hanoi", timezone: "Asia/Ho_Chi_Minh" },
  };
  return function Wrapper({ children }: { children: ReactNode }) {
    return (
      <Session.Provider value={profile}>
        <WorkspaceQueries deny={deny}>{children}</WorkspaceQueries>
      </Session.Provider>
    );
  };
}

afterEach(() => {
  cleanup();
  vi.unstubAllGlobals();
  deny.mockClear();
});

it("cancels pending reads and isolates identical keys across sessions", async () => {
  const late = Promise.withResolvers<Response>();
  const fetcher = vi
    .fn()
    .mockReturnValueOnce(late.promise)
    .mockResolvedValueOnce(Response.json({ date: "2027-01-04", appointments: [{ id: "second" }] }));
  vi.stubGlobal("fetch", fetcher);
  const first = renderHook(() => ({ view: useDashboard(""), client: useQueryClient() }), {
    wrapper: workspace("An", false),
  });
  await waitFor(() => expect(fetcher).toHaveBeenCalledTimes(1));
  const old = first.result.current.client;
  const [url, init] = fetcher.mock.calls[0];
  expect(url).toBe("/api/v1/me/schedule?date=2027-01-04");
  expect(init.headers.get("X-CSRF-Token")).toBe("synthetic-An");
  expect(
    JSON.stringify(
      old
        .getQueryCache()
        .getAll()
        .map((q) => q.queryKey),
    ),
  ).not.toContain("synthetic-An");
  first.unmount();
  expect(init.signal.aborted).toBe(true);
  expect(old.getQueryCache().getAll()).toHaveLength(0);
  const second = renderHook(() => useDashboard(""), { wrapper: workspace("Bình", false) });
  await waitFor(() => expect(second.result.current.schedule?.appointments[0].id).toBe("second"));
  await act(async () => late.resolve(Response.json({ appointments: [{ id: "first" }] })));
  expect(second.result.current.schedule?.appointments[0].id).toBe("second");
  expect(second.result.current.tasks).toBeNull();
  expect(fetcher).toHaveBeenCalledTimes(2);
});

it("refetches only the date-dependent schedule until an explicit refresh", async () => {
  const fetcher = vi.fn(async (url: string) =>
    Response.json(url.endsWith("/tasks") ? { tasks: [] } : { appointments: [] }),
  );
  vi.stubGlobal("fetch", fetcher);
  const { result, rerender } = renderHook((day: string) => useDashboard(day), {
    wrapper: workspace("An"),
    initialProps: "",
  });
  await waitFor(() => expect(result.current.tasks).toEqual([]));
  rerender("2027-01-05");
  await waitFor(() => expect(result.current.loading).toBe(false));
  expect(fetcher.mock.calls.map(([url]) => url)).toEqual([
    "/api/v1/me/schedule?date=2027-01-04",
    "/api/v1/me/tasks",
    "/api/v1/me/schedule?date=2027-01-05",
  ]);
  act(() => result.current.reload());
  await waitFor(() => expect(fetcher).toHaveBeenCalledTimes(5));
});

it("refreshes HR detail and filtered lists after a write without reloading the directory", async () => {
  let count = 0;
  const fetcher = vi.fn(async (url: string, init: RequestInit) => {
    if (init.method === "POST") {
      count++;
      return Response.json({ id: "meeting" });
    }
    if (url.endsWith("/directory")) return Response.json({ offices: [] });
    const row = { id: "person", appointment_count: count };
    return Response.json(url.endsWith("/person") ? row : { employees: [row] });
  });
  vi.stubGlobal("fetch", fetcher);
  const { result } = renderHook(
    () => ({
      board: useBoard("hn", ""),
      detail: useEmployee("person"),
      save: useSaveChange(),
    }),
    { wrapper: workspace("Linh") },
  );
  await waitFor(() => expect(result.current.detail.data?.appointment_count).toBe(0));
  await act(async () => {
    await result.current.save.mutateAsync({
      method: "POST",
      path: "/hr/employees/person/appointments",
      key: "test-key",
      employeeId: "person",
      data: {},
    });
  });
  await waitFor(() => expect(result.current.board.employees?.[0].appointment_count).toBe(1));
  expect(result.current.detail.data?.appointment_count).toBe(1);
  const writes = fetcher.mock.calls.filter(([, init]) => init.method === "POST");
  expect(writes).toHaveLength(1);
  const headers = new Headers(writes[0][1].headers);
  expect(headers.get("Idempotency-Key")).toBe("test-key");
  expect(headers.get("X-CSRF-Token")).toBe("synthetic-Linh");
  expect(fetcher.mock.calls.filter(([url]) => url.endsWith("/directory"))).toHaveLength(1);
});

it("denies a forbidden read without retrying it", async () => {
  const fetcher = vi.fn(async () => new Response(null, { status: 403 }));
  vi.stubGlobal("fetch", fetcher);
  renderHook(() => useDashboard(""), { wrapper: workspace("An", false) });
  await waitFor(() => expect(deny).toHaveBeenCalledTimes(1));
  expect(fetcher).toHaveBeenCalledTimes(1);
});

it("loads the workspace when React replays effects in development", async () => {
  vi.stubGlobal("fetch", vi.fn(async () => Response.json({ appointments: [] })));
  const { result } = renderHook(() => useDashboard(""), {
    wrapper: workspace("An", false),
    reactStrictMode: true,
  });
  await waitFor(() => expect(result.current.schedule?.appointments).toEqual([]));
});
