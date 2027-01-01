export async function request(path: string, options: RequestInit = {}) {
  const timeout = AbortSignal.timeout(path.startsWith("/hr/documents") && options.method === "POST" ? 95000 : 10000);
  return fetch(`/api/v1${path}`, {
    ...options,
    cache: "no-store",
    redirect: "error",
    signal: options.signal ? AbortSignal.any([options.signal, timeout]) : timeout,
  });
}

export class ApiError extends Error {
  constructor(
    readonly status: number,
    readonly code: string,
    message: string,
  ) {
    super(message);
  }
}

export async function workspaceJson<T>(
  path: string,
  csrf: string,
  options: RequestInit = {},
): Promise<T> {
  const headers = new Headers(options.headers);
  headers.set("X-CSRF-Token", csrf);
  const result = await request(path, { ...options, headers });
  if (!result.ok) {
    const error = (await result.json().catch(() => null))?.error;
    throw new ApiError(
      result.status,
      error?.type ?? "unknown",
      error?.message ?? "Chưa thể kết nối. Vui lòng thử lại.",
    );
  }
  return result.json();
}
