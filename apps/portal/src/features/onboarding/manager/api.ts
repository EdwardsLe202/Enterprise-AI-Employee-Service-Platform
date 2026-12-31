import { workspaceJson } from "../../../lib/http";
import type { Page, Task, Completion } from "./types";

export function reports(csrf: string, date: string, cursor: string, signal: AbortSignal) {
  const params = new URLSearchParams();
  if (date) params.set("date", date);
  if (cursor) params.set("cursor", cursor);
  return workspaceJson<Page>("/manager/onboarding" + (params.size ? "?" + params : ""), csrf, {
    signal,
  });
}

export function completeTask(csrf: string, { id, key }: Completion) {
  return workspaceJson<Task>(`/tasks/${id}/complete`, csrf, {
    method: "POST",
    headers: { "Content-Type": "application/json", "Idempotency-Key": key },
    body: "{}",
  });
}
