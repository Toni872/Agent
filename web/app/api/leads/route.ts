import { NextResponse } from "next/server";
import { isAllowedRequestContext } from "@/lib/request-context";

function isRecord(value: unknown): value is Record<string, unknown> {
  return typeof value === "object" && value !== null;
}

export async function GET(req: Request) {
  if (!isAllowedRequestContext(req)) {
    return NextResponse.json(
      { error: "Cross-origin requests are not allowed." },
      { status: 403, headers: { "Cache-Control": "private, no-store" } },
    );
  }

  const backendUrl = process.env.AGENT_BACKEND_URL;
  if (!backendUrl) {
    return NextResponse.json(
      { error: "Backend is not configured." },
      { status: 503, headers: { "Cache-Control": "private, no-store" } },
    );
  }

  let authorization = req.headers.get("authorization");
  if (!authorization) {
    const user = process.env.AGENT_BASIC_AUTH_USER;
    const password = process.env.AGENT_BASIC_AUTH_PASSWORD;
    // Local/dev convenience: the dev proxy issues no Basic Auth challenge, so
    // synthesize the operator credentials from the environment. A production
    // build keeps enforcing inbound authentication.
    if (process.env.NODE_ENV !== "production" && user && password) {
      authorization = `Basic ${Buffer.from(`${user}:${password}`).toString("base64")}`;
    } else {
      return NextResponse.json(
        { error: "Authentication required." },
        {
          status: 401,
          headers: {
            "WWW-Authenticate":
              'Basic realm="Script9 Agent Leads", charset="UTF-8"',
            "Cache-Control": "private, no-store",
          },
        },
      );
    }
  }

  let upstream: Response;
  try {
    upstream = await fetch(`${backendUrl}/leads`, {
      headers: { Authorization: authorization },
      cache: "no-store",
    });
  } catch {
    return NextResponse.json(
      { error: "Backend unreachable." },
      { status: 502, headers: { "Cache-Control": "private, no-store" } },
    );
  }

  const payload: unknown = await upstream.json().catch(() => null);
  if (!upstream.ok) {
    const challenge = upstream.headers.get("www-authenticate");
    const headers = new Headers({ "Cache-Control": "private, no-store" });
    if (challenge) headers.set("WWW-Authenticate", challenge);
    return NextResponse.json(
      {
        error:
          (isRecord(payload) && typeof payload.detail === "string"
            ? payload.detail
            : null) ?? `Backend responded ${upstream.status}`,
      },
      {
        status: upstream.status,
        headers,
      },
    );
  }

  if (!isRecord(payload) || !Array.isArray(payload.items)) {
    return NextResponse.json(
      { error: "Backend returned an invalid lead response." },
      { status: 502, headers: { "Cache-Control": "private, no-store" } },
    );
  }

  return NextResponse.json(payload, {
    headers: { "Cache-Control": "private, no-store" },
  });
}
