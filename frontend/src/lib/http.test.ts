import { afterEach, describe, expect, it, vi } from "vitest";

import { ApiError, apiFetch } from "./http";

function mockFetch(response: Response | Error) {
  const fn = vi.fn(() => (response instanceof Error ? Promise.reject(response) : Promise.resolve(response)));
  vi.stubGlobal("fetch", fn);
  return fn;
}

const json = (body: unknown, status = 200) =>
  new Response(JSON.stringify(body), { status, headers: { "Content-Type": "application/json" } });

afterEach(() => {
  vi.unstubAllGlobals();
  document.cookie = "csrftoken=; expires=Thu, 01 Jan 1970 00:00:00 GMT";
});

describe("apiFetch", () => {
  it("usa mesmo origin, credenciais same-origin e sem cache", async () => {
    const fetchMock = mockFetch(json({ status: "ok" }));
    await expect(apiFetch("/health/live")).resolves.toEqual({ status: "ok" });
    const [url, init] = fetchMock.mock.calls[0] as unknown as [string, RequestInit];
    expect(url).toBe("/api/v1/health/live");
    expect(init.credentials).toBe("same-origin");
    expect(init.cache).toBe("no-store");
  });

  it("envia X-CSRFToken somente em métodos mutáveis", async () => {
    document.cookie = "csrftoken=token-sintetico";
    const fetchMock = mockFetch(json({}, 200));
    await apiFetch("/x", { method: "POST", json: { a: 1 } });
    const post = fetchMock.mock.calls[0] as unknown as [string, RequestInit];
    const headers = new Headers(post[1].headers);
    expect(headers.get("X-CSRFToken")).toBe("token-sintetico");
    expect(headers.get("Content-Type")).toBe("application/json");
    expect(post[1].body).toBe('{"a":1}');

    fetchMock.mockResolvedValueOnce(json({}));
    await apiFetch("/x");
    const get = fetchMock.mock.calls[1] as unknown as [string, RequestInit];
    expect(new Headers(get[1].headers).has("X-CSRFToken")).toBe(false);
  });

  it("converte o envelope de erro padrão em ApiError", async () => {
    mockFetch(
      json(
        { code: "validation_error", message: "Revise os campos.", field_errors: { email: ["Inválido"] }, request_id: "rid" },
        400,
      ),
    );
    const error = await apiFetch("/x").catch((e: unknown) => e);
    expect(error).toBeInstanceOf(ApiError);
    expect(error).toMatchObject({
      status: 400,
      code: "validation_error",
      message: "Revise os campos.",
      fieldErrors: { email: ["Inválido"] },
      requestId: "rid",
    });
  });

  it("mapeia falha de rede para ApiError sem perder a causa", async () => {
    mockFetch(new TypeError("Failed to fetch"));
    await expect(apiFetch("/x")).rejects.toMatchObject({ status: 0, code: "network_error" });
  });

  it("trata resposta não JSON como erro desconhecido", async () => {
    mockFetch(new Response("<html>502</html>", { status: 502 }));
    await expect(apiFetch("/x")).rejects.toMatchObject({ status: 502, code: "unknown_error" });
  });

  it("retorna undefined em 204", async () => {
    mockFetch(new Response(null, { status: 204 }));
    await expect(apiFetch("/x", { method: "DELETE" })).resolves.toBeUndefined();
  });

  it.each(["https://evil.example/x", "//evil.example/x", "health"])("recusa caminho fora da API: %s", async (path) => {
    const fetchMock = mockFetch(json({}));
    await expect(apiFetch(path)).rejects.toThrow();
    expect(fetchMock).not.toHaveBeenCalled();
  });

  it("obtém o cookie CSRF antes da primeira mutação quando ainda não existe", async () => {
    const fetchMock = vi.fn(async (url: string) => {
      if (url === "/api/v1/auth/providers") document.cookie = "csrftoken=token-novo";
      return json({});
    });
    vi.stubGlobal("fetch", fetchMock);
    await apiFetch("/auth/login", { method: "POST", json: {} });
    const [first, second] = fetchMock.mock.calls as unknown as [string, RequestInit][];
    expect(first[0]).toBe("/api/v1/auth/providers");
    expect(second[0]).toBe("/api/v1/auth/login");
    expect(new Headers(second[1].headers).get("X-CSRFToken")).toBe("token-novo");
  });
});
