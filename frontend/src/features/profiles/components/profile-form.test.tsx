import { screen } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { afterEach, beforeEach, describe, expect, it, vi } from "vitest";

import { errorBody, mockApi, renderWithClient } from "@/test/api-mock";

import { ProfileForm } from "./profile-form";

const PROFILE = {
  id: "00000000-0000-4000-8000-0000000000f1",
  display_name: "",
  birth_date: "1990-05-17",
  blood_type: null,
  notes: null,
  current_height_cm: null,
  version: 1,
  created_at: "2026-12-21T12:00:00Z",
  updated_at: "2026-12-21T12:00:00Z",
};

beforeEach(() => {
  document.cookie = "csrftoken=token-sintetico";
});
afterEach(() => vi.unstubAllGlobals());

describe("ProfileForm", () => {
  it("mostra nascimento da conta e não inventa tipo sanguíneo nem altura", async () => {
    mockApi({ "GET /profile": { status: 200, body: PROFILE } });
    renderWithClient(<ProfileForm />);
    expect(await screen.findByText("17/05/1990")).toBeInTheDocument();
    expect(screen.getByLabelText("Tipo sanguíneo")).toHaveValue("");
    expect(screen.getByRole("option", { name: "Não informado" })).toBeInTheDocument();
    expect(screen.getAllByText("Não informado").length).toBeGreaterThan(0);
  });

  it("salva com If-Match da versão carregada e converte vazio em null", async () => {
    const api = mockApi({
      "GET /profile": { status: 200, body: PROFILE },
      "PATCH /profile": { status: 200, body: { ...PROFILE, display_name: "Pessoa", blood_type: "O-", version: 2 } },
    });
    renderWithClient(<ProfileForm />);
    await userEvent.type(await screen.findByLabelText(/Nome de exibição/), "Pessoa");
    await userEvent.selectOptions(screen.getByLabelText("Tipo sanguíneo"), "O-");
    await userEvent.click(screen.getByRole("button", { name: "Salvar" }));
    expect(await screen.findByText("Alterações salvas.")).toBeInTheDocument();
    const call = api.calls.find((c) => c.key === "PATCH /profile");
    expect(new Headers(call?.init.headers).get("If-Match")).toBe('"1"');
    expect(api.bodyOf("PATCH /profile")).toEqual({ display_name: "Pessoa", blood_type: "O-", notes: null });
  });

  it("explica conflito de versão e recarrega o perfil", async () => {
    let reads = 0;
    mockApi({
      "GET /profile": () => {
        reads += 1;
        return { status: 200, body: { ...PROFILE, version: reads } };
      },
      "PATCH /profile": { status: 409, body: errorBody("version_conflict", "x") },
    });
    renderWithClient(<ProfileForm />);
    await userEvent.type(await screen.findByLabelText(/Nome de exibição/), "Pessoa");
    await userEvent.click(screen.getByRole("button", { name: "Salvar" }));
    expect(await screen.findByText(/alterado em outro dispositivo/)).toBeInTheDocument();
    await vi.waitFor(() => expect(reads).toBe(2));
  });

  it("oferece nova tentativa quando o perfil não carrega", async () => {
    mockApi({ "GET /profile": { status: 500, body: errorBody("server_error", "x") } });
    renderWithClient(<ProfileForm />);
    expect(await screen.findByRole("alert")).toHaveTextContent("Não foi possível carregar seu perfil.");
    expect(screen.getByRole("button", { name: "Tentar novamente" })).toBeInTheDocument();
  });
});
