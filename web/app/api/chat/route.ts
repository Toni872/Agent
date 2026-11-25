import { NextResponse } from "next/server";

export const maxDuration = 30;

// Refuses cross-origin browser requests so another origin cannot spend the
// operator's backend or drive its tooling. Real authentication lives in the
// backend; this proxy only relays server-side Basic credentials.
function isAllowedRequestContext(req: Request) {
  const fetchSite = req.headers.get("sec-fetch-site");
  if (fetchSite !== null) {
    return fetchSite === "same-origin" || fetchSite === "none";
  }

  const origin = req.headers.get("origin");
  if (origin === null) return true;

  try {
    return new URL(origin).origin === new URL(req.url).origin;
  } catch {
    return false;
  }
}

export async function POST(req: Request) {
  if (!isAllowedRequestContext(req)) {
    return NextResponse.json(
      { error: "Cross-origin requests are not allowed." },
      { status: 403 },
    );
  }

  const backendUrl = process.env.AGENT_BACKEND_URL;
  const user = process.env.AGENT_BASIC_AUTH_USER;
  const password = process.env.AGENT_BASIC_AUTH_PASSWORD;

  if (!backendUrl || !user || !password) {
    return NextResponse.json(
      { error: "Backend is not configured." },
      { status: 503 },
    );
  }

  let body: { session_id?: string; message?: string };
  try {
    body = (await req.json()) as { session_id?: string; message?: string };
  } catch {
    return NextResponse.json({ error: "Invalid JSON body." }, { status: 400 });
  }

  const message = body.message?.trim();
  if (!message) {
    return NextResponse.json(
      { error: "message is required." },
      { status: 400 },
    );
  }

  const auth = Buffer.from(`${user}:${password}`).toString("base64");

  let upstream: Response;
  try {
    upstream = await fetch(`${backendUrl}/chat`, {
      method: "POST",
      headers: {
        "Content-Type": "application/json",
        Authorization: `Basic ${auth}`,
      },
      body: JSON.stringify({
        session_id: body.session_id ?? "web",
        message,
      }),
    });
  } catch {
    return NextResponse.json(
      { error: "Backend unreachable." },
      { status: 502 },
    );
  }

  const payload = (await upstream.json().catch(() => null)) as {
    reply?: string;
  } | null;

  if (!upstream.ok || !payload?.reply) {
    const detail =
      (payload as { detail?: string } | null)?.detail ??
      `Backend responded ${upstream.status}`;
    return NextResponse.json({ error: detail }, { status: upstream.status });
  }

  return NextResponse.json(payload);
}
