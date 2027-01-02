import type { NextRequest } from "next/server";

// Only these endpoints share the portal's origin. Never forward arbitrary headers or paths.
const allowed = new Set([
  "POST /api/v1/auth/local-hr",
  "POST /api/v1/auth/local-manager",
  "GET /api/v1/manager/onboarding",
  "POST /api/v1/auth/invitations/challenge",
  "POST /api/v1/auth/invitations/verify",
  "DELETE /api/v1/auth/session",
  "GET /api/v1/hr/directory",
  "GET /api/v1/hr/documents",
  "POST /api/v1/hr/documents/import",
  "POST /api/v1/hr/documents/uploads",
  "GET /api/v1/hr/employees",
  "POST /api/v1/hr/employees",
  "GET /api/v1/me",
  "GET /api/v1/me/schedule",
  "GET /api/v1/me/tasks",
]);

const uuid = "[0-9a-f]{8}-(?:[0-9a-f]{4}-){3}[0-9a-f]{12}";
const scoped = [
  new RegExp(`^(GET|POST) /api/v1/hr/documents/${uuid}/versions$`),
  new RegExp(`^GET /api/v1/(?:hr/)?document-versions/${uuid}/file$`),
  new RegExp(`^(GET|PATCH) /api/v1/hr/document-versions/${uuid}$`),
  new RegExp(`^POST /api/v1/hr/document-versions/${uuid}/(approve|revoke)$`),
  new RegExp(`^GET /api/v1/employees/${uuid}/onboarding$`),
  new RegExp(`^POST /api/v1/tasks/${uuid}/complete$`),
  new RegExp(`^GET /api/v1/hr/employees/${uuid}$`),
  new RegExp(`^POST /api/v1/hr/employees/${uuid}/(appointments|invitations|assignments)$`),
  new RegExp(`^POST /api/v1/hr/invitations/${uuid}/revoke$`),
  new RegExp(`^PATCH /api/v1/hr/appointments/${uuid}$`),
];

async function proxy(request: NextRequest) {
  const { pathname, search } = request.nextUrl;
  const route = `${request.method} ${pathname}`;
  if (!allowed.has(route) && !scoped.some(pattern => pattern.test(route))) return new Response(null, { status: 404 });
  const headers = new Headers();
  for (const name of ["content-type", "origin", "x-csrf-token", "idempotency-key"]) {
    const value = request.headers.get(name);
    if (value) headers.set(name, value);
  }
  const session = request.cookies.get("portal_session");
  if (session) headers.set("cookie", `portal_session=${encodeURIComponent(session.value)}`);

  const output = new Headers({ "cache-control": "no-store" });
  try {
    const upload = request.method === "POST" && pathname.startsWith("/api/v1/hr/documents/");
    if (upload) {
      const length = Number(request.headers.get("content-length"));
      const maxBytes = pathname.endsWith("/uploads") ? 21 * 1024 * 1024
        : pathname.endsWith("/import") ? 4 * 1024 * 1024 : 10 * 1024 * 1024 + 65536;
      if (!Number.isSafeInteger(length) || length <= 0 || length > maxBytes) {
        return Response.json({ error: { message: "Kiểm tra dung lượng hoặc chia thành nhiều lần nhập." } }, { status: 413 });
      }
    }
    const result = await fetch(new URL(pathname + search, process.env.API_INTERNAL_URL), {
      method: request.method,
      headers,
      body: ["POST", "PATCH"].includes(request.method) ? await request.arrayBuffer() : undefined,
      redirect: "error",
      cache: "no-store",
      signal: AbortSignal.timeout(upload ? 90000 : 8000),
    });
    for (const name of ["content-type", "set-cookie", "x-request-id", "content-disposition", "x-content-type-options"]) {
      const value = result.headers.get(name);
      if (value) output.set(name, value);
    }
    return new Response(result.body, { status: result.status, headers: output });
  } catch {
    return new Response(null, { status: 503, headers: output });
  }
}

export { proxy as GET, proxy as POST, proxy as PATCH, proxy as DELETE };
