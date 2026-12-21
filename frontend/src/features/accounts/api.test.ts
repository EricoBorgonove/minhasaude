import { describe, expect, it } from "vitest";

import { oauthStartUrl, safeNextPath } from "./api";
import { errorMessage, oauthErrorMessage } from "./errors";
import { ApiError } from "@/lib/http";

describe("navegação segura de contas", () => {
  it("aceita só caminhos internos em next (evita open redirect)", () => {
    expect(safeNextPath("/settings/sessions")).toBe("/settings/sessions");
    expect(safeNextPath("//evil.example")).toBe("/settings/sessions");
    expect(safeNextPath("/\\evil.example")).toBe("/settings/sessions");
    expect(safeNextPath("https://evil.example")).toBe("/settings/sessions");
    expect(safeNextPath(null)).toBe("/settings/sessions");
  });

  it("monta a URL de início OAuth no mesmo origin", () => {
    expect(oauthStartUrl("google")).toBe("/api/v1/auth/oauth/google/start");
    expect(oauthStartUrl("apple", "/settings/sessions")).toBe(
      "/api/v1/auth/oauth/apple/start?next=%2Fsettings%2Fsessions",
    );
  });
});

describe("mensagens de erro", () => {
  it("traduz códigos de erro OAuth conhecidos e usa mensagem genérica para desconhecidos", () => {
    expect(oauthErrorMessage("email_not_verified")).toMatch(/não confirmou seu e-mail/);
    expect(oauthErrorMessage("codigo_qualquer")).toMatch(/Não foi possível entrar com o provedor/);
    expect(oauthErrorMessage(null)).toBeNull();
  });

  it("não exibe detalhes internos em 5xx e orienta em 429 e falta de rede", () => {
    expect(errorMessage(new ApiError(500, "server_error", "stack interna"))).toMatch(/Tente novamente em instantes/);
    expect(errorMessage(new ApiError(429, "throttled", "x"))).toMatch(/Muitas tentativas/);
    expect(errorMessage(new ApiError(0, "network_error", "x"))).toMatch(/Sem conexão/);
    expect(errorMessage(new ApiError(400, "invalid_credentials", "E-mail ou senha inválidos."))).toBe(
      "E-mail ou senha inválidos.",
    );
  });
});
