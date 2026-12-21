import { QueryClient, QueryClientProvider } from "@tanstack/react-query";
import { render } from "@testing-library/react";
import type * as React from "react";
import { vi } from "vitest";

type Handler = (init: RequestInit) => { status: number; body?: unknown };

/** Substitui fetch por rotas sintéticas "MÉTODO /caminho"; registra chamadas para asserções. */
export function mockApi(routes: Record<string, Handler | { status: number; body?: unknown }>) {
  const calls: { key: string; init: RequestInit }[] = [];
  const fn = vi.fn(async (url: string, init: RequestInit = {}) => {
    const path = url.replace("/api/v1", "").split("?")[0];
    const key = `${(init.method ?? "GET").toUpperCase()} ${path}`;
    calls.push({ key, init });
    const route = routes[key];
    if (!route) throw new Error(`rota não mockada: ${key}`);
    const { status, body } = typeof route === "function" ? route(init) : route;
    return new Response(status === 204 ? null : JSON.stringify(body ?? {}), {
      status,
      headers: { "Content-Type": "application/json" },
    });
  });
  vi.stubGlobal("fetch", fn);
  return { calls, fn, bodyOf: (key: string) => JSON.parse(String(calls.find((c) => c.key === key)?.init.body)) };
}

export function renderWithClient(ui: React.ReactElement) {
  const client = new QueryClient({ defaultOptions: { queries: { retry: false }, mutations: { retry: false } } });
  return { client, ...render(<QueryClientProvider client={client}>{ui}</QueryClientProvider>) };
}

export const PROVIDERS_OPEN = {
  status: 200,
  body: {
    providers: [
      { id: "password", available: true },
      { id: "google", available: true },
      { id: "apple", available: false },
    ],
    registration_open: true,
    privacy_version: "2026-12-21-preliminar",
  },
};

export const ME = {
  id: "00000000-0000-4000-8000-000000000001",
  email: "pessoa@example.test",
  email_verified: true,
  birth_date: "1990-05-17",
  locale: "pt-BR",
  timezone: "America/Sao_Paulo",
  role: "user",
  has_password: true,
  providers: [],
};

export function errorBody(code: string, message: string, field_errors?: Record<string, string[]>) {
  return { code, message, field_errors, request_id: "00000000-0000-4000-8000-0000000000aa" };
}
