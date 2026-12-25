import { explorerEnabled } from "@/lib/dev-retrieval";

const allowed = /^(status|search|provisions\/[a-z0-9][A-Za-z0-9.:~>_-]{0,199})$/;
const local = ["http://localhost:3000", "http://127.0.0.1:3000"];

async function proxy(request: Request, context: { params: Promise<{ path: string[] }> }) {
  const path = (await context.params).path.map(decodeURIComponent).join("/");
  if (!explorerEnabled() || !allowed.test(path)) return new Response(null, { status: 404 });
  if (request.method !== (path === "search" ? "POST" : "GET")) return new Response(null, { status: 405 });
  const origin = request.headers.get("origin");
  if (origin && !local.includes(origin)) return new Response(null, { status: 403 });
  try {
    const body = request.method === "POST" ? await request.text() : undefined;
    if (body && body.length > 4000) return new Response(null, { status: 413 });
    const response = await fetch(`${process.env.BACKEND_URL ?? "http://127.0.0.1:8000"}/api/v1/dev/retrieval/${path}`, {
      method: request.method,
      body,
      headers: { "Content-Type": "application/json" },
      // The first request loads the models.
      signal: AbortSignal.any([request.signal, AbortSignal.timeout(90000)]),
      cache: "no-store",
    });
    return new Response(await response.text(), {
      status: response.status,
      headers: { "Content-Type": "application/json", "Cache-Control": "no-store" },
    });
  } catch {
    return Response.json({ error: { message: "The local search service could not be reached." } }, { status: 503 });
  }
}
export const GET = proxy;
export const POST = proxy;
