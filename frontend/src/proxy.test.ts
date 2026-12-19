// @vitest-environment node
import { NextRequest } from "next/server";
import { afterEach, describe, expect, it, vi } from "vitest";

import { proxy } from "./proxy";

afterEach(() => vi.unstubAllEnvs());

describe("proxy (CSP)", () => {
  it("gera CSP com nonce único e sem script inline permissivo em produção", () => {
    vi.stubEnv("NODE_ENV", "production");
    const first = proxy(new NextRequest("http://localhost/")).headers.get("Content-Security-Policy")!;
    const second = proxy(new NextRequest("http://localhost/")).headers.get("Content-Security-Policy")!;
    const nonce = /'nonce-([^']+)'/.exec(first)?.[1];
    expect(nonce).toBeTruthy();
    expect(second).not.toContain(nonce);
    expect(first).toContain("frame-ancestors 'none'");
    expect(first).toContain("object-src 'none'");
    expect(first).not.toMatch(/script-src[^;]*'unsafe-inline'/);
    expect(first).not.toMatch(/'unsafe-eval'/);
  });

  it("permite unsafe-eval apenas em desenvolvimento (React Refresh)", () => {
    vi.stubEnv("NODE_ENV", "development");
    const csp = proxy(new NextRequest("http://localhost/")).headers.get("Content-Security-Policy")!;
    expect(csp).toMatch(/script-src[^;]*'unsafe-eval'/);
  });
});
