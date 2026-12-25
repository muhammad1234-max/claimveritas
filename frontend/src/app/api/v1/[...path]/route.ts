const allowed = /^(ready|domains|karachi\/zoning\/(options|lookup|sources|(?:rules|sources)\/[a-z0-9][a-z0-9.-]{0,79}))$/;

// Forwards only the public routes. Cookies and visitor headers stay here.
async function proxy(request: Request, context: { params: Promise<{ path: string[] }> }) {
  const path = (await context.params).path.join("/");
  if (!allowed.test(path)) return new Response(null, { status: 404 });
  if (request.method !== (path === "karachi/zoning/lookup" ? "POST" : "GET")) return new Response(null, { status: 405 });
  const origin = request.headers.get("origin");
  if (
    request.method === "POST" && origin &&
    !["http://localhost:3000", "http://127.0.0.1:3000", process.env.NEXT_PUBLIC_WORKSPACE_ORIGIN].includes(origin)
  ) return new Response(null, { status: 403 });
  try {
    const body = request.method === "POST" ? await request.text() : undefined;
    if (body && body.length > 12000) return new Response(null, { status: 413 });
    const response = await fetch(`${process.env.BACKEND_URL ?? "http://127.0.0.1:8000"}/api/v1/${path}`, {
      method: request.method,
      body,
      headers: { "Content-Type": "application/json" },
      signal: AbortSignal.any([request.signal, AbortSignal.timeout(30000)]),
      cache: "no-store",
    });
    const headers = new Headers({ "Content-Type": "application/json", "Cache-Control": "no-store" });
    const retryAfter = response.headers.get("retry-after");
    if (retryAfter && /^\d{1,6}$/.test(retryAfter)) headers.set("Retry-After", retryAfter);
    return new Response(await response.text(), { status: response.status, headers });
  } catch {
    return Response.json({ error: { message: "The rules service could not be reached." } }, { status: 503 });
  }
}
export const GET = proxy;
export const POST = proxy;
