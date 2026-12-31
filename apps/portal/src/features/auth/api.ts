import { request } from "../../lib/http";
import type { Profile } from "./types";
import { available, destinations } from "../../components/navigation/destinations";

function post(path: string, payload: Record<string, string>) {
  return request(path, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(payload),
  });
}

export async function startLocalAccount(token: string, role: "hr" | "manager") {
  const response = await post("/auth/local-" + role, { token });
  if (!response.ok) throw new Error();
}

export async function requestCode(token: string): Promise<string> {
  const response = await post("/auth/invitations/challenge", { token });
  if (response.status !== 202) throw new Error();
  return (await response.json()).challenge_id;
}

export async function verifyCode(challenge: string, otp: string) {
  const response = await post("/auth/invitations/verify", { challenge_id: challenge, otp });
  if (response.status === 401) return "invalid";
  if (!response.ok) throw new Error();
  return "verified";
}

export type SessionState = "loading" | "failed" | "denied" | Profile;

export async function verifySession(signal: AbortSignal): Promise<SessionState> {
  const response = await request("/me", { signal });
  if (response.status === 401) {
    if (!signal.aborted) location.replace("/invitation");
    return "loading";
  }
  if (response.status === 403) return "denied";
  if (!response.ok) return "failed";
  const profile = await response.json();
  if (!profile?.csrf_token || !available(destinations, profile.capabilities).length) return "denied";
  return profile;
}

export async function endSession(csrf: string) {
  const result = await request("/auth/session", {
    method: "DELETE",
    headers: { "X-CSRF-Token": csrf },
  });
  if (result.status === 403) return "stale";
  if (!result.ok && result.status !== 401) throw new Error();
  return "signed-out";
}
