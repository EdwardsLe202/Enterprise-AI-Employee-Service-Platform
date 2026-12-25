export type Readiness = "ready" | "unavailable" | "unreachable";

export async function checkReadiness(): Promise<Readiness> {
  try {
    const response = await fetch("/health/ready", {
      cache: "no-store",
      signal: AbortSignal.timeout(6000),
    });
    const body = await response.json();
    if (response.status === 200 && body.status === "ready") return "ready";
    if (response.status === 503 && body.status === "unavailable") return "unavailable";
  } catch {
    // The portal itself may also be offline.
  }
  return "unreachable";
}
