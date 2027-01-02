import { workspaceJson } from "@/lib/http";
import type { Action, Draft, Filters, ImportResults, Page, Preview, Revision, Scope } from "./types";

export function list(csrf: string, filters: Filters, cursor: string, signal: AbortSignal) {
  const params = new URLSearchParams({ limit: "10" });
  for (const [key, value] of Object.entries({ ...filters, cursor })) {
    if (value.trim()) params.set(key, value.trim());
  }
  return workspaceJson<Page>("/hr/documents?" + params, csrf, { signal });
}

export async function inspect(csrf: string, id: string, signal: AbortSignal) {
  const current = await workspaceJson<Preview>("/hr/document-versions/" + id, csrf, { signal });
  const history: Revision[] = [];
  let cursor: string | null = null;
  do {
    const path: string = "/hr/documents/" + current.document_id + "/versions" + (cursor ? "?cursor=" + cursor : "");
    const page: Page = await workspaceJson<Page>(path, csrf, { signal });
    history.push(...page.items);
    cursor = page.next_cursor;
  } while (cursor);
  if (!history.some(row => row.id === id) || history.some(row => row.document_version !== current.document_version)) {
    throw new Error("Inconsistent revision history");
  }
  return { current, history: history.sort((a, b) => b.revision - a.revision) };
}

function json(key: string, data: unknown, method = "POST") {
  return {
    method, headers: { "Content-Type": "application/json", "Idempotency-Key": key },
    body: JSON.stringify(data),
  };
}

export function importDrafts(csrf: string, key: string, rows: Draft[], scope: Scope) {
  if (rows.some(row => row.file)) {
    const body = new FormData();
    body.set("metadata", JSON.stringify(rows.map(({ code, title }) => ({ code, title, ...scope, revision: 1 }))));
    for (const row of rows) {
      body.append("files", row.file ?? new File([row.markdown], row.filename, { type: "text/markdown" }));
    }
    return workspaceJson<ImportResults>("/hr/documents/uploads", csrf, {
      method: "POST", headers: { "Idempotency-Key": key }, body,
    });
  }
  const items = rows.map(row => ({ ...row, ...scope, revision: 1 }));
  const options = json(key, { items });
  if (new Blob([options.body]).size > 4 * 1024 * 1024) {
    throw new RangeError("Tổng dữ liệu vượt 4 MiB. Hãy chia thành nhiều lần nhập.");
  }
  return workspaceJson<ImportResults>("/hr/documents/import", csrf, options);
}

export function save(csrf: string, key: string, row: Revision, action: Action) {
  const version = { document_version: row.document_version };
  if (action.kind === "upload") {
    const body = new FormData();
    body.set("file", action.file);
    body.set("metadata", JSON.stringify({ ...version, ...action.scope, revision: action.revision }));
    return workspaceJson<Revision>("/hr/documents/" + row.document_id + "/versions", csrf, {
      method: "POST", headers: { "Idempotency-Key": key }, body,
    });
  }
  const path = "/hr/document-versions/" + row.id;
  if (action.kind === "edit") {
    return workspaceJson<Revision>(path, csrf, json(key, { ...version, ...action.scope }, "PATCH"));
  }
  const replace_version_id = action.kind === "approve" ? action.replace_version_id : undefined;
  return workspaceJson<Revision>(path + "/" + action.kind, csrf, json(key, { ...version, replace_version_id }));
}
