import { NextResponse } from "next/server";

const API_URL = process.env.API_URL ?? "http://localhost:8000";

// Allow this route handler up to 5 minutes on Vercel; local dev is uncapped
export const maxDuration = 300;

export async function POST(request: Request) {
  const body = await request.json();

  let backendRes: Response;
  try {
    backendRes = await fetch(`${API_URL}/generate/stream`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(body),
      // 10-minute hard ceiling — the backend sends keepalives every 15 s so
      // this only fires if the backend itself goes completely silent
      signal: AbortSignal.timeout(600_000),
    });
  } catch (err) {
    const message = err instanceof Error ? err.message : "Backend unreachable";
    return NextResponse.json({ error: message }, { status: 502 });
  }

  if (!backendRes.ok || !backendRes.body) {
    return NextResponse.json({ error: "Stream failed" }, { status: 502 });
  }

  return new Response(backendRes.body, {
    headers: {
      "Content-Type": "text/event-stream",
      "Cache-Control": "no-cache",
      "Connection": "keep-alive",
    },
  });
}
