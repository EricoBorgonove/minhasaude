import { screen, within } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { afterEach, beforeEach, describe, expect, it, vi } from "vitest";

import { errorBody, mockApi, renderWithClient } from "@/test/api-mock";

import { contactsResource, heightsResource } from "../resources";
import { ResourceSection } from "./resource-section";

const HEIGHT = {
  id: "00000000-0000-4000-8000-0000000000a1",
  measured_at: "2024-03-05T15:00:00Z",
  height_cm: "175.0",
  version: 3,
  created_at: "2024-03-05T15:00:00Z",
  updated_at: "2024-03-05T15:00:00Z",
};
const page = (results: unknown[], next: string | null = null) => ({ status: 200, body: { results, next } });

beforeEach(() => {
  document.cookie = "csrftoken=token-sintetico";
});
afterEach(() => vi.unstubAllGlobals());

describe("ResourceSection", () => {
  it("mostra estado vazio e adiciona com Idempotency-Key, convertendo vírgula e data", async () => {
    let created = false;
    const api = mockApi({
      "GET /heights": () => page(created ? [HEIGHT] : []),
      "POST /heights": () => {
        created = true;
        return { status: 201, body: HEIGHT };
      },
    });
    renderWithClient(<ResourceSection config={heightsResource} />);
    expect(await screen.findByText("Nenhuma altura registrada.")).toBeInTheDocument();
    await userEvent.click(screen.getByText("Registrar altura"));
    await userEvent.type(screen.getByLabelText("Data da medição"), "2024-03-05");
    await userEvent.type(screen.getByLabelText("Altura (cm)"), "175,0");
    await userEvent.click(screen.getByRole("button", { name: "Adicionar" }));
    expect(await screen.findByText("175,0 cm")).toBeInTheDocument();
    const post = api.calls.find((c) => c.key === "POST /heights");
    expect(new Headers(post?.init.headers).get("Idempotency-Key")).toMatch(/^[0-9a-f-]{36}$/);
    const body = api.bodyOf("POST /heights");
    expect(body.height_cm).toBe("175.0");
    expect(new Date(body.measured_at).getDate()).toBe(5);
  });

  it("valida no cliente antes de enviar e mapeia erro do servidor para o campo", async () => {
    const api = mockApi({
      "GET /heights": page([]),
      "POST /heights": {
        status: 400,
        body: errorBody("validation_error", "x", { measured_at: ["A data da medição não pode ser anterior ao seu nascimento."] }),
      },
    });
    renderWithClient(<ResourceSection config={heightsResource} />);
    await userEvent.click(await screen.findByText("Registrar altura"));
    await userEvent.type(screen.getByLabelText("Altura (cm)"), "300");
    await userEvent.click(screen.getByRole("button", { name: "Adicionar" }));
    expect(await screen.findByText("A altura deve estar entre 50,0 e 272,0 cm.")).toBeInTheDocument();
    expect(api.calls.some((c) => c.key === "POST /heights")).toBe(false);

    await userEvent.clear(screen.getByLabelText("Altura (cm)"));
    await userEvent.type(screen.getByLabelText("Altura (cm)"), "170");
    await userEvent.type(screen.getByLabelText("Data da medição"), "1980-01-01");
    await userEvent.click(screen.getByRole("button", { name: "Adicionar" }));
    expect(await screen.findByText(/anterior ao seu nascimento/)).toBeInTheDocument();
    expect(screen.getByLabelText("Data da medição")).toHaveAttribute("aria-invalid", "true");
  });

  it("edita com If-Match e exclui somente após confirmação", async () => {
    let deleted = false;
    const api = mockApi({
      "GET /heights": () => page(deleted ? [] : [HEIGHT]),
      [`PATCH /heights/${HEIGHT.id}`]: { status: 200, body: { ...HEIGHT, height_cm: "176.0", version: 4 } },
      [`DELETE /heights/${HEIGHT.id}`]: () => {
        deleted = true;
        return { status: 204 };
      },
    });
    renderWithClient(<ResourceSection config={heightsResource} />);
    await userEvent.click(await screen.findByRole("button", { name: "Editar: 175,0 cm" }));
    const item = screen.getByRole("listitem");
    const field = within(item).getByLabelText("Altura (cm)");
    await userEvent.clear(field);
    await userEvent.type(field, "176");
    await userEvent.click(within(item).getByRole("button", { name: "Salvar" }));
    expect(await screen.findByText("Alterações salvas.")).toBeInTheDocument();
    const patch = api.calls.find((c) => c.key.startsWith("PATCH"));
    expect(new Headers(patch?.init.headers).get("If-Match")).toBe('"3"');

    await userEvent.click(screen.getByRole("button", { name: "Excluir: 175,0 cm" }));
    expect(api.calls.some((c) => c.key.startsWith("DELETE"))).toBe(false);
    await userEvent.click(screen.getByRole("button", { name: "Confirmar exclusão: 175,0 cm" }));
    expect(await screen.findByText("Nenhuma altura registrada.")).toBeInTheDocument();
    const del = api.calls.find((c) => c.key.startsWith("DELETE"));
    expect(new Headers(del?.init.headers).get("If-Match")).toBe('"3"');
  });

  it("carrega mais páginas pelo cursor", async () => {
    mockApi({ "GET /heights": page([HEIGHT], "c1") });
    const fetchMock = vi.mocked(fetch);
    renderWithClient(<ResourceSection config={heightsResource} />);
    await userEvent.click(await screen.findByRole("button", { name: "Carregar mais" }));
    await vi.waitFor(() =>
      expect(fetchMock.mock.calls.some(([url]) => String(url) === "/api/v1/heights?cursor=c1")).toBe(true),
    );
  });

  it("mostra o aviso de consentimento e bloqueia o 11º contato", async () => {
    const contacts = Array.from({ length: 10 }, (_, n) => ({
      id: `00000000-0000-4000-8000-0000000001${String(n).padStart(2, "0")}`,
      name: `Contato ${n}`,
      relationship: "Amiga",
      phone: "+55 11 90000-0000",
      version: 1,
      created_at: "2026-12-21T12:00:00Z",
      updated_at: "2026-12-21T12:00:00Z",
    }));
    mockApi({ "GET /emergency-contacts": page(contacts) });
    renderWithClient(<ResourceSection config={contactsResource} />);
    const section = await screen.findByRole("region", { name: "Contatos de emergência" });
    expect(within(section).getByText(/concordaram em ser seu contato/)).toBeInTheDocument();
    expect(await within(section).findByText("Você atingiu o limite de 10 contatos.")).toBeInTheDocument();
    expect(within(section).queryByText("Adicionar contato")).not.toBeInTheDocument();
  });

  it("explica conflito de versão ao excluir", async () => {
    mockApi({
      "GET /heights": page([HEIGHT]),
      [`DELETE /heights/${HEIGHT.id}`]: { status: 409, body: errorBody("version_conflict", "x") },
    });
    renderWithClient(<ResourceSection config={heightsResource} />);
    await userEvent.click(await screen.findByRole("button", { name: "Excluir: 175,0 cm" }));
    await userEvent.click(screen.getByRole("button", { name: "Confirmar exclusão: 175,0 cm" }));
    expect(await screen.findByText(/alterado em outro dispositivo/)).toBeInTheDocument();
  });
});
