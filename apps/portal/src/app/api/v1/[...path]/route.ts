import type { NextRequest } from "next/server";

// Only these endpoints share the portal's origin. Never forward arbitrary headers or paths.
const allowed = new Set([
  "POST /api/v1/auth/local-hr",
  "POST /api/v1/auth/invitations/challenge",
  "POST /api/v1/auth/invitations/verify",
  "DELETE /api/v1/auth/session",
  "GET /api/v1/me",
  "GET /api/v1/me/schedule",
  "GET /api/v1/me/tasks",
]);

async function proxy(request: NextRequest) {
  const { pathname, search } = request.nextUrl;
  if (!allowed.has(`${request.method} ${pathname}`)) return new Response(null, { status: 404 });
  const headers = new Headers();
  for (const name of ["content-type", "origin", "x-csrf-token"]) {
    const value = request.headers.get(name);
    if (value) headers.set(name, value);
  }
  const session = request.cookies.get("portal_session");
  if (session) headers.set("cookie", `portal_session=${encodeURIComponent(session.value)}`);

  const output = new Headers({ "cache-control": "no-store" });
  try {
    const result = await fetch(new URL(pathname + search, process.env.API_INTERNAL_URL), {
      method: request.method,
      headers,
      body: request.method === "POST" ? await request.text() : undefined,
      redirect: "error",
      cache: "no-store",
      signal: AbortSignal.timeout(8000),
    });
    for (const name of ["content-type", "set-cookie", "x-request-id"]) {
      const value = result.headers.get(name);
      if (value) output.set(name, value);
    }
    return new Response(result.body, { status: result.status, headers: output });
  } catch {
    return new Response(null, { status: 503, headers: output });
  }
}

export { proxy as GET, proxy as POST, proxy as DELETE };
