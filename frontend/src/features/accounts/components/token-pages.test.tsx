import { screen } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { StrictMode } from "react";
import { afterEach, beforeEach, describe, expect, it, vi } from "vitest";

import { errorBody, mockApi, renderWithClient } from "@/test/api-mock";

import { ResetPasswordForm } from "./reset-password-form";
import { VerifyEmail } from "./verify-email";

beforeEach(() => {
  document.cookie = "csrftoken=token-sintetico";
});
afterEach(() => {
  vi.unstubAllGlobals();
  window.history.replaceState(null, "", "/");
});

describe("VerifyEmail", () => {
  it("remove o token da URL e o envia uma única vez, mesmo em StrictMode", async () => {
    window.history.replaceState(null, "", "/verify?token=token-sintetico-123");
    const api = mockApi({ "POST /auth/verify-email": { status: 200, body: { status: "verified" } } });
    renderWithClient(
      <StrictMode>
        <VerifyEmail />
      </StrictMode>,
    );
    expect(await screen.findByText(/E-mail confirmado/)).toBeInTheDocument();
    expect(window.location.search).toBe("");
    expect(api.calls.filter((c) => c.key === "POST /auth/verify-email")).toHaveLength(1);
    expect(api.bodyOf("POST /auth/verify-email")).toEqual({ token: "token-sintetico-123" });
  });

  it("explica link inválido ou ausente", async () => {
    window.history.replaceState(null, "", "/verify?token=expirado");
    mockApi({ "POST /auth/verify-email": { status: 400, body: errorBody("invalid_token", "x") } });
    renderWithClient(<VerifyEmail />);
    expect(await screen.findByText(/inválido ou expirou/)).toBeInTheDocument();
  });

  it("avisa quando o link chega sem token", async () => {
    window.history.replaceState(null, "", "/verify");
    mockApi({});
    renderWithClient(<VerifyEmail />);
    expect(await screen.findByText(/Link de confirmação incompleto/)).toBeInTheDocument();
  });
});

describe("ResetPasswordForm", () => {
  it("redefine a senha com o token removido da URL", async () => {
    window.history.replaceState(null, "", "/reset-password?token=token-reset-sintetico");
    const api = mockApi({ "POST /auth/password/reset": { status: 200, body: { status: "password_changed" } } });
    renderWithClient(<ResetPasswordForm />);
    await userEvent.type(await screen.findByLabelText("Nova senha"), "Sintetica-Nova-2026!");
    expect(window.location.search).toBe("");
    await userEvent.type(screen.getByLabelText("Confirme a senha"), "Sintetica-Nova-2026!");
    await userEvent.click(screen.getByRole("button", { name: "Salvar nova senha" }));
    expect(await screen.findByText(/todas as sessões foram encerradas/)).toBeInTheDocument();
    expect(api.bodyOf("POST /auth/password/reset")).toEqual({
      token: "token-reset-sintetico",
      new_password: "Sintetica-Nova-2026!",
    });
  });

  it("oferece novo link quando o token é inválido", async () => {
    window.history.replaceState(null, "", "/reset-password?token=usado");
    mockApi({ "POST /auth/password/reset": { status: 400, body: errorBody("invalid_token", "x") } });
    renderWithClient(<ResetPasswordForm />);
    await userEvent.type(await screen.findByLabelText("Nova senha"), "Sintetica-Nova-2026!");
    await userEvent.type(screen.getByLabelText("Confirme a senha"), "Sintetica-Nova-2026!");
    await userEvent.click(screen.getByRole("button", { name: "Salvar nova senha" }));
    expect(await screen.findByRole("link", { name: "Pedir novo link" })).toHaveAttribute("href", "/forgot-password");
  });
});
