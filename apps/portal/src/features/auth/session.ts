export type Profile = {
  display_name: string;
  start_date: string;
  today: string;
  csrf_token: string;
  capabilities: string[];
  office: { name: string; timezone: string };
};

export async function request(path: string, options: RequestInit = {}) {
  return fetch(`/api/v1${path}`, {
    ...options,
    cache: "no-store",
    redirect: "error",
    signal: options.signal ?? AbortSignal.timeout(10000),
  });
}

export function post(path: string, payload: Record<string, string>) {
  return request(path, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(payload),
  });
}

// Notify other tabs without sending any identity, token or personal data.
export function sessionChannel() {
  return typeof BroadcastChannel === "undefined" ? null : new BroadcastChannel("portal-session");
}

export function notifySessionChange() {
  const channel = sessionChannel();
  channel?.postMessage("changed");
  channel?.close();
}
