import { NextRequest } from "next/server";
async function proxy(
  request: NextRequest,
  context: { params: Promise<{ path: string[] }> },
) {
  const path = (await context.params).path.join("/");
  if (
    !/^(verify|ready|mode|presentation\/art11|runs\/[0-9a-f-]+(?:\/(?:evidence|accounting))?|results\/[0-9a-f-]+\/reviews)$/.test(
      path,
    )
  )
    return new Response(null, { status: 404 });
  if (path === "presentation/art11" && request.method !== "GET")
    return new Response(null, { status: 405 });
  if (
    request.method === "POST" &&
    request.headers.get("origin") &&
    !["http://localhost:3000", "http://127.0.0.1:3000"].includes(
      request.headers.get("origin")!,
    )
  )
    return new Response(null, { status: 403 });
  try {
    const body = request.method === "POST" ? await request.text() : undefined;
    if (body && body.length > 12000) return new Response(null, { status: 413 });
    const response = await fetch(
      `${process.env.BACKEND_URL ?? "http://127.0.0.1:8000"}/api/v1/${path}`,
      {
        method: request.method,
        body,
        headers: {
          "Content-Type": "application/json",
          ...(request.headers.get("origin")
            ? { Origin: request.headers.get("origin")! }
            : {}),
        },
        signal: AbortSignal.timeout(120000),
        cache: "no-store",
      },
    );
    return new Response(await response.text(), {
      status: response.status,
      headers: {
        "Content-Type": "application/json",
        "Cache-Control": "no-store",
      },
    });
  } catch {
    return Response.json(
      { error: { message: "Local API unavailable or timed out." } },
      { status: 503 },
    );
  }
}
export const GET = proxy;
export const POST = proxy;
