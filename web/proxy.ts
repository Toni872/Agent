import { timingSafeEqual } from "node:crypto";
import { NextRequest, NextResponse } from "next/server";

function safeEqual(provided: string, expected: string): boolean {
  const providedBuffer = Buffer.from(provided);
  const expectedBuffer = Buffer.from(expected);
  return (
    providedBuffer.length === expectedBuffer.length &&
    timingSafeEqual(providedBuffer, expectedBuffer)
  );
}

function isAuthorized(request: NextRequest): boolean {
  const expectedUser = process.env.AGENT_BASIC_AUTH_USER;
  const expectedPassword = process.env.AGENT_BASIC_AUTH_PASSWORD;
  const authorization = request.headers.get("authorization");
  if (!expectedUser || !expectedPassword || !authorization) return false;

  const [scheme, encoded] = authorization.split(/\s+/, 2);
  if (scheme?.toLowerCase() !== "basic" || !encoded) return false;

  const decoded = Buffer.from(encoded, "base64").toString("utf8");
  const separator = decoded.indexOf(":");
  if (separator < 0) return false;

  return (
    safeEqual(decoded.slice(0, separator), expectedUser) &&
    safeEqual(decoded.slice(separator + 1), expectedPassword)
  );
}

export function proxy(request: NextRequest) {
  // Local/dev convenience: this Next.js app is a local-only operator tool and is
  // excluded from the deployed artifact (.vercelignore excludes web/). Skip the
  // Basic Auth prompt outside production builds; a production build still enforces it.
  if (process.env.NODE_ENV !== "production") {
    const response = NextResponse.next();
    response.headers.set("Cache-Control", "private, no-store");
    return response;
  }

  if (
    !process.env.AGENT_BASIC_AUTH_USER ||
    !process.env.AGENT_BASIC_AUTH_PASSWORD
  ) {
    return new NextResponse("Operator authentication is not configured.", {
      status: 503,
      headers: { "Cache-Control": "private, no-store" },
    });
  }

  if (!isAuthorized(request)) {
    return new NextResponse("Authentication required.", {
      status: 401,
      headers: {
        "WWW-Authenticate":
          'Basic realm="Script9 Agent Leads", charset="UTF-8"',
        "Cache-Control": "private, no-store",
      },
    });
  }

  const response = NextResponse.next();
  response.headers.set("Cache-Control", "private, no-store");
  return response;
}

export const config = {
  matcher: ["/leads/:path*", "/api/leads/:path*"],
};
