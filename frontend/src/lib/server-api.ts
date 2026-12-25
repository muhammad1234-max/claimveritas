import "server-only";

export async function readBackend(path: string): Promise<unknown> {
  try {
    const response = await fetch((process.env.BACKEND_URL ?? "http://127.0.0.1:8000") + "/api/v1/" + path, {
      cache: "no-store",
      signal: AbortSignal.timeout(6500),
    });
    return response.ok ? await response.json() : undefined;
  } catch {
    return undefined;
  }
}
