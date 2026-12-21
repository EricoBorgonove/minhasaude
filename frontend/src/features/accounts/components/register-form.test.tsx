import { screen } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { afterEach, beforeEach, describe, expect, it, vi } from "vitest";

import { errorBody, mockApi, PROVIDERS_OPEN, renderWithClient } from "@/test/api-mock";

import { RegisterForm } from "./register-form";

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

async function fillPasswordForm(birthDate = "1990-05-17") {
  await userEvent.type(await screen.findByLabelText("E-mail"), "nova@example.test");
  await userEvent.type(screen.getByLabelText("Senha"), "Sintetica-Forte-2026!");
  await userEvent.type(screen.getByLabelText("Confirme a senha"), "Sintetica-Forte-2026!");
  await userEvent.type(screen.getByLabelText("Data de nascimento"), birthDate);
  await userEvent.click(screen.getByLabelText(/Li e aceito o aviso de privacidade/));
  await userEvent.click(screen.getByLabelText(/Autorizo o tratamento dos dados de saúde/));
}

describe("RegisterForm", () => {
  it("informa quando o cadastro está fechado", async () => {
    mockApi({ "GET /auth/providers": { status: 200, body: { ...PROVIDERS_OPEN.body, registration_open: false } } });
    renderWithClient(<RegisterForm />);
    expect(await screen.findByText(/cadastro de novas contas está temporariamente fechado/)).toBeInTheDocument();
    expect(screen.queryByRole("button", { name: "Criar conta" })).not.toBeInTheDocument();
  });

  it("bloqueia menor de 18 anos antes de enviar", async () => {
    const api = mockApi({ "GET /auth/providers": PROVIDERS_OPEN });
    renderWithClient(<RegisterForm />);
    await fillPasswordForm("2015-01-01");
    await userEvent.click(screen.getByRole("button", { name: "Criar conta" }));
    expect(await screen.findByText("O cadastro é permitido apenas para maiores de 18 anos.")).toBeInTheDocument();
    expect(api.calls.some((c) => c.key === "POST /auth/register")).toBe(false);
  });

  it("envia versão do aviso e consentimento e mostra confirmação genérica", async () => {
    const api = mockApi({
      "GET /auth/providers": PROVIDERS_OPEN,
      "POST /auth/register": { status: 200, body: { status: "pending_verification" } },
    });
    renderWithClient(<RegisterForm />);
    await fillPasswordForm();
    await userEvent.click(screen.getByRole("button", { name: "Criar conta" }));
    expect(await screen.findByText("Verifique seu e-mail")).toBeInTheDocument();
    expect(api.bodyOf("POST /auth/register")).toEqual({
      email: "nova@example.test",
      password: "Sintetica-Forte-2026!",
      birth_date: "1990-05-17",
      privacy_version: "2026-12-21-preliminar",
      health_data_consent: true,
    });
  });

  it("exibe erros de campo do servidor no campo correspondente", async () => {
    mockApi({
      "GET /auth/providers": PROVIDERS_OPEN,
      "POST /auth/register": {
        status: 400,
        body: errorBody("validation_error", "Revise os campos informados.", { password: ["Esta senha é muito comum."] }),
      },
    });
    renderWithClient(<RegisterForm />);
    await fillPasswordForm();
    await userEvent.click(screen.getByRole("button", { name: "Criar conta" }));
    expect(await screen.findByText("Esta senha é muito comum.")).toBeInTheDocument();
    expect(screen.getByLabelText("Senha")).toHaveAttribute("aria-invalid", "true");
  });

  it("conclui cadastro iniciado no Google sem pedir senha", async () => {
    nav.params = new URLSearchParams({ oauth: "google" });
    const api = mockApi({
      "GET /auth/providers": PROVIDERS_OPEN,
      "GET /auth/oauth/pending": { status: 200, body: { provider: "google", email: "social@example.test" } },
      "POST /auth/register": { status: 200, body: { status: "logged_in" } },
      "GET /auth/me": { status: 401, body: errorBody("not_authenticated", "x") },
    });
    renderWithClient(<RegisterForm />);
    expect(await screen.findByDisplayValue("social@example.test")).toHaveAttribute("readonly");
    expect(screen.queryByLabelText("Senha")).not.toBeInTheDocument();
    await userEvent.type(screen.getByLabelText("Data de nascimento"), "1990-05-17");
    await userEvent.click(screen.getByLabelText(/Li e aceito o aviso de privacidade/));
    await userEvent.click(screen.getByLabelText(/Autorizo o tratamento dos dados de saúde/));
    await userEvent.click(screen.getByRole("button", { name: "Criar conta" }));
    await vi.waitFor(() => expect(nav.replace).toHaveBeenCalledWith("/settings/sessions"));
    expect(api.bodyOf("POST /auth/register")).toEqual({
      birth_date: "1990-05-17",
      privacy_version: "2026-12-21-preliminar",
      health_data_consent: true,
    });
  });

  it("orienta a recomeçar quando a autorização do provedor expirou", async () => {
    nav.params = new URLSearchParams({ oauth: "apple" });
    mockApi({
      "GET /auth/providers": PROVIDERS_OPEN,
      "GET /auth/oauth/pending": { status: 404, body: errorBody("not_found", "x") },
    });
    renderWithClient(<RegisterForm />);
    expect(await screen.findByText(/confirmação com o provedor expirou/)).toBeInTheDocument();
  });
});
