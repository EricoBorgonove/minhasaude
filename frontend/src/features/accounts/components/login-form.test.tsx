import { screen } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { afterEach, beforeEach, describe, expect, it, vi } from "vitest";

import { errorBody, ME, mockApi, PROVIDERS_OPEN, renderWithClient } from "@/test/api-mock";

import { LoginForm } from "./login-form";

const nav = vi.hoisted(() => ({ replace: vi.fn(), params: new URLSearchParams() }));
vi.mock("next/navigation", () => ({
  useRouter: () => ({ replace: nav.replace, push: nav.replace }),
  useSearchParams: () => nav.params,
}));

beforeEach(() => {
  document.cookie = "csrftoken=token-sintetico";
  nav.params = new URLSearchParams();
});
afterEach(() => {
  vi.unstubAllGlobals();
  nav.replace.mockReset();
});

describe("LoginForm", () => {
  it("valida no cliente sem chamar a API", async () => {
    const api = mockApi({ "GET /auth/providers": PROVIDERS_OPEN });
    renderWithClient(<LoginForm />);
    await userEvent.click(screen.getByRole("button", { name: "Entrar" }));
    expect((await screen.findAllByText("Campo obrigatório.")).length).toBe(2);
    expect(screen.getByLabelText("E-mail")).toHaveAttribute("aria-invalid", "true");
    expect(api.calls.some((c) => c.key === "POST /auth/login")).toBe(false);
  });

  it("entra e vai para o destino interno informado em next", async () => {
    nav.params = new URLSearchParams({ next: "/settings/sessions" });
    const api = mockApi({ "GET /auth/providers": PROVIDERS_OPEN, "POST /auth/login": { status: 200, body: ME } });
    renderWithClient(<LoginForm />);
    await userEvent.type(screen.getByLabelText("E-mail"), "pessoa@example.test");
    await userEvent.type(screen.getByLabelText("Senha"), "Sintetica-Forte-2026!");
    await userEvent.click(screen.getByRole("button", { name: "Entrar" }));
    await vi.waitFor(() => expect(nav.replace).toHaveBeenCalledWith("/settings/sessions"));
    expect(api.bodyOf("POST /auth/login")).toEqual({ email: "pessoa@example.test", password: "Sintetica-Forte-2026!" });
  });

  it("mostra erro genérico de credenciais e preserva o e-mail digitado", async () => {
    mockApi({
      "GET /auth/providers": PROVIDERS_OPEN,
      "POST /auth/login": { status: 400, body: errorBody("invalid_credentials", "E-mail ou senha inválidos.") },
    });
    renderWithClient(<LoginForm />);
    await userEvent.type(screen.getByLabelText("E-mail"), "pessoa@example.test");
    await userEvent.type(screen.getByLabelText("Senha"), "errada-sintetica");
    await userEvent.click(screen.getByRole("button", { name: "Entrar" }));
    expect(await screen.findByRole("alert")).toHaveTextContent("E-mail ou senha inválidos.");
    expect(screen.getByLabelText("E-mail")).toHaveValue("pessoa@example.test");
    expect(nav.replace).not.toHaveBeenCalled();
  });

  it("mostra só provedores disponíveis e o erro de retorno do OAuth", async () => {
    nav.params = new URLSearchParams({ oauth_error: "account_exists_unverified" });
    mockApi({ "GET /auth/providers": PROVIDERS_OPEN });
    renderWithClient(<LoginForm />);
    expect(screen.getByRole("alert")).toHaveTextContent(/conta com este e-mail ainda não confirmada/);
    const google = await screen.findByRole("link", { name: "Continuar com Google" });
    expect(google).toHaveAttribute("href", "/api/v1/auth/oauth/google/start?next=%2Fsettings%2Fsessions");
    expect(screen.queryByRole("link", { name: "Continuar com Apple" })).not.toBeInTheDocument();
  });
});
