import { workspaceJson } from "../../../lib/http";
import type { Schedule, Task } from "./types";

export function getSchedule(csrf: string, date: string, signal: AbortSignal) {
  return workspaceJson<Schedule>(`/me/schedule?date=${encodeURIComponent(date)}`, csrf, { signal });
}

export async function getTasks(csrf: string, signal: AbortSignal) {
  const result = await workspaceJson<{ tasks: Task[] }>("/me/tasks", csrf, { signal });
  return result.tasks;
}
