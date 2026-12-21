/** Contrato T02 (docs/api/openapi.json, tag T02). Sem dados de saúde; nada é persistido no navegador. */
import { apiFetch } from "@/lib/http";

export type OAuthProviderId = "google" | "apple";
export type ProviderId = "password" | OAuthProviderId;

export interface ProvidersResponse {
  providers: { id: ProviderId; available: boolean }[];
  registration_open: boolean;
  privacy_version: string;
}

export interface Me {
  id: string;
  email: string;
  email_verified: boolean;
  birth_date: string;
  locale: string;
  timezone: string;
  role: string;
  has_password: boolean;
  providers: OAuthProviderId[];
}

export interface UserSession {
  id: string;
  device_label: string;
  created_at: string;
  last_seen_at: string;
  expires_at: string;
  current: boolean;
}

export interface SessionPage {
  results: UserSession[];
  next: string | null;
}

export interface StatusResponse {
  status: string;
  message?: string;
}

export interface RegisterPayload {
  email?: string;
  password?: string;
  birth_date: string;
  privacy_version: string;
  health_data_consent: boolean;
}

export const accountKeys = {
  providers: ["auth", "providers"] as const,
  me: ["auth", "me"] as const,
  sessions: ["auth", "sessions"] as const,
  oauthPending: ["auth", "oauth", "pending"] as const,
};

export const accountsApi = {
  providers: () => apiFetch<ProvidersResponse>("/auth/providers"),
  me: () => apiFetch<Me>("/auth/me"),
  register: (payload: RegisterPayload) => apiFetch<StatusResponse>("/auth/register", { method: "POST", json: payload }),
  verifyEmail: (token: string) => apiFetch<StatusResponse>("/auth/verify-email", { method: "POST", json: { token } }),
  resendVerification: () => apiFetch<StatusResponse>("/auth/verify-email/resend", { method: "POST" }),
  login: (email: string, password: string) =>
    apiFetch<Me>("/auth/login", { method: "POST", json: { email, password } }),
  logout: () => apiFetch<void>("/auth/logout", { method: "POST" }),
  forgotPassword: (email: string) =>
    apiFetch<StatusResponse>("/auth/password/forgot", { method: "POST", json: { email } }),
  resetPassword: (token: string, newPassword: string) =>
    apiFetch<StatusResponse>("/auth/password/reset", { method: "POST", json: { token, new_password: newPassword } }),
  sessions: () => apiFetch<SessionPage>("/auth/sessions"),
  revokeSession: (id: string) =>
    apiFetch<{ id: string; revoked_at: string }>(`/auth/sessions/${encodeURIComponent(id)}/revoke`, { method: "POST" }),
  oauthPending: () => apiFetch<{ provider: OAuthProviderId; email: string }>("/auth/oauth/pending"),
};

/** Navegação de página inteira (redirect 302 para o provedor); não é chamada fetch. */
export function oauthStartUrl(provider: OAuthProviderId, next?: string): string {
  const query = next ? `?${new URLSearchParams({ next })}` : "";
  return `/api/v1/auth/oauth/${provider}/start${query}`;
}

/** Aceita apenas caminhos internos ("/x"), recusando "//host" e URLs absolutas (open redirect). */
export function safeNextPath(value: string | null | undefined, fallback = "/settings/sessions"): string {
  if (!value || !value.startsWith("/") || value.startsWith("//") || value.startsWith("/\\")) return fallback;
  return value;
}
