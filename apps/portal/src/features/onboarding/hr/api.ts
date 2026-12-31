import { workspaceJson } from "../../../lib/http";
import type { Directory, Employee, Detail } from "./types";
import type { Change } from "./changes";

export function getDirectory(csrf: string, signal: AbortSignal) {
  return workspaceJson<Directory>("/hr/directory", csrf, { signal });
}

export async function getEmployees(
  csrf: string,
  office: string,
  date: string,
  signal: AbortSignal,
) {
  const params = new URLSearchParams();
  if (office) params.set("office_id", office);
  if (date) params.set("start_date", date);
  const result = await workspaceJson<{ employees: Employee[] }>("/hr/employees?" + params, csrf, {
    signal,
  });
  return result.employees;
}

export function getEmployee(csrf: string, id: string, signal: AbortSignal) {
  return workspaceJson<Detail>("/hr/employees/" + id, csrf, { signal });
}

export function saveChange(csrf: string, change: Change) {
  return workspaceJson<{ id: string }>(change.path, csrf, {
    method: change.method,
    headers: { "Content-Type": "application/json", "Idempotency-Key": change.key },
    body: JSON.stringify(change.data),
  });
}
