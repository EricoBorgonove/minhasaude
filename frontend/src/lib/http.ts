/**
 * Cliente HTTP central da API (mesmo origin, cookie de sessão, CSRF).
 * Nunca armazena tokens ou dados de saúde em localStorage.
 */

const API_BASE = "/api/v1";
const UNSAFE_METHODS = new Set(["POST", "PUT", "PATCH", "DELETE"]);

export class ApiError extends Error {
  constructor(
    readonly status: number,
    readonly code: string,
    message: string,
    readonly fieldErrors: Record<string, string[]> = {},
    readonly requestId?: string,
    options?: { cause?: unknown },
  ) {
    super(message, options);
    this.name = "ApiError";
  }
}

type ApiInit = Omit<RequestInit, "body" | "credentials" | "cache"> & { json?: unknown };

export function readCookie(name: string, source: string = typeof document === "undefined" ? "" : document.cookie) {
  const match = source.split("; ").find((part) => part.startsWith(`${name}=`));
  return match ? decodeURIComponent(match.slice(name.length + 1)) : undefined;
}

/**
 * Garante o cookie csrftoken antes de uma mutação: GET /auth/providers é público e o define.
 * Necessário no primeiro POST (login/cadastro) de uma aba que ainda não chamou a API.
 */
async function ensureCsrfCookie(): Promise<string | undefined> {
  const existing = readCookie("csrftoken");
  if (existing) return existing;
  await fetch(`${API_BASE}/auth/providers`, { credentials: "same-origin", cache: "no-store" }).catch(() => undefined);
  return readCookie("csrftoken");
}

export async function apiFetch<T>(path: string, init: ApiInit = {}): Promise<T> {
  if (!path.startsWith("/") || path.startsWith("//")) {
    throw new Error("apiFetch aceita apenas caminhos relativos da API (ex.: /health/live).");
  }
  const { json, ...rest } = init;
  const method = (rest.method ?? "GET").toUpperCase();
  const headers = new Headers(rest.headers);
  headers.set("Accept", "application/json");
  if (json !== undefined) headers.set("Content-Type", "application/json");
  if (UNSAFE_METHODS.has(method)) {
    const csrf = await ensureCsrfCookie();
    if (csrf) headers.set("X-CSRFToken", csrf);
  }

  let response: Response;
  try {
    response = await fetch(`${API_BASE}${path}`, {
      ...rest,
      method,
      headers,
      body: json === undefined ? undefined : JSON.stringify(json),
      credentials: "same-origin",
      cache: "no-store",
    });
  } catch (cause) {
    throw new ApiError(0, "network_error", "Sem conexão com o servidor.", {}, undefined, { cause });
  }

  if (response.status === 204) return undefined as T;

  const body: unknown = await response.json().catch(() => undefined);
  if (response.ok) return body as T;

  if (body && typeof body === "object" && "code" in body && "message" in body) {
    const envelope = body as { code: string; message: string; field_errors?: Record<string, string[]>; request_id?: string };
    throw new ApiError(response.status, envelope.code, envelope.message, envelope.field_errors ?? {}, envelope.request_id);
  }
  throw new ApiError(response.status, "unknown_error", "Erro inesperado. Tente novamente.");
}
