export const dynamic = "force-dynamic";

function result(status: string, code: number) {
  return Response.json({ status }, {
    status: code,
    headers: { "Cache-Control": "no-store" },
  });
}

export async function GET() {
  try {
    const url = new URL("/health/ready", process.env.API_INTERNAL_URL);
    const response = await fetch(url, {
      cache: "no-store",
      redirect: "error",
      signal: AbortSignal.timeout(4000),
    });
    const body = await response.json();
    if (response.status === 200 && body.status === "ready") {
      return result("ready", 200);
    }
    if (response.status === 503 && body.status === "unavailable") {
      return result("unavailable", 503);
    }
  } catch {
    // Do not forward internal fetch errors or upstream response bodies.
  }
  return result("unreachable", 502);
}
