import { screen, within } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { afterEach, beforeEach, describe, expect, it, vi } from "vitest";

import { errorBody, ME, mockApi, renderWithClient } from "@/test/api-mock";

import { SessionsPanel } from "./sessions-panel";

const nav = vi.hoisted(() => ({ replace: vi.fn() }));
vi.mock("next/navigation", () => ({ useRouter: () => ({ replace: nav.replace, push: nav.replace }) }));

const CURRENT = {
  id: "11111111-1111-4111-8111-111111111111",
  device_label: "Chrome em macOS",
  created_at: "2026-12-20T12:00:00Z",
  last_seen_at: "2026-12-21T12:00:00Z",
  expires_at: "2026-12-27T12:00:00Z",
  current: true,
};
const OTHER = { ...CURRENT, id: "22222222-2222-4222-8222-222222222222", device_label: "Safari em iOS", current: false };

beforeEach(() => {
  document.cookie = "csrftoken=token-sintetico";
});
afterEach(() => {
  vi.unstubAllGlobals();
  nav.replace.mockReset();
});

describe("SessionsPanel", () => {
  it("lista sessões, marca a atual e não permite encerrá-la pela lista", async () => {
    mockApi({
      "GET /auth/me": { status: 200, body: ME },
      "GET /auth/sessions": { status: 200, body: { results: [CURRENT, OTHER], next: null } },
    });
    renderWithClient(<SessionsPanel />);
    const items = await screen.findAllByRole("listitem");
    expect(items).toHaveLength(2);
    expect(within(items[0]).getByText("Esta sessão")).toBeInTheDocument();
    expect(within(items[0]).queryByRole("button")).not.toBeInTheDocument();
    expect(within(items[1]).getByRole("button", { name: "Encerrar sessão: Safari em iOS" })).toBeInTheDocument();
  });

  it("encerra outra sessão somente após confirmação", async () => {
    let revoked = false;
    const api = mockApi({
      "GET /auth/me": { status: 200, body: ME },
      "GET /auth/sessions": () => ({ status: 200, body: { results: revoked ? [CURRENT] : [CURRENT, OTHER], next: null } }),
      [`POST /auth/sessions/${OTHER.id}/revoke`]: () => {
        revoked = true;
        return { status: 200, body: { id: OTHER.id, revoked_at: "2026-12-21T13:00:00Z" } };
      },
    });
    renderWithClient(<SessionsPanel />);
    await userEvent.click(await screen.findByRole("button", { name: "Encerrar sessão: Safari em iOS" }));
    expect(api.calls.some((c) => c.key.endsWith("/revoke"))).toBe(false);
    await userEvent.click(screen.getByRole("button", { name: "Confirmar encerramento: Safari em iOS" }));
    expect(await screen.findByText("Sessão encerrada.")).toBeInTheDocument();
    expect(await screen.findByText("Nenhuma outra sessão ativa.")).toBeInTheDocument();
  });

  it("volta ao login quando a sessão não existe ou foi revogada", async () => {
    mockApi({ "GET /auth/me": { status: 401, body: errorBody("not_authenticated", "x") } });
    renderWithClient(<SessionsPanel />);
    await vi.waitFor(() => expect(nav.replace).toHaveBeenCalledWith("/login?next=/settings/sessions"));
  });

  it("mostra aviso de e-mail não confirmado com reenvio", async () => {
    const api = mockApi({
      "GET /auth/me": { status: 200, body: { ...ME, email_verified: false } },
      "GET /auth/sessions": { status: 200, body: { results: [CURRENT], next: null } },
      "POST /auth/verify-email/resend": { status: 200, body: { status: "sent" } },
    });
    renderWithClient(<SessionsPanel />);
    await userEvent.click(await screen.findByRole("button", { name: "Reenviar link de confirmação" }));
    expect(await screen.findByText(/Enviamos um novo link/)).toBeInTheDocument();
    expect(api.calls.filter((c) => c.key === "POST /auth/verify-email/resend")).toHaveLength(1);
  });

  it("sai da conta e vai para /login sem corrida com o redirecionamento de sessão perdida", async () => {
    let loggedOut = false;
    const api = mockApi({
      "GET /auth/me": () =>
        loggedOut ? { status: 401, body: errorBody("not_authenticated", "x") } : { status: 200, body: ME },
      "GET /auth/sessions": { status: 200, body: { results: [CURRENT], next: null } },
      "POST /auth/logout": () => {
        loggedOut = true;
        return { status: 204 };
      },
    });
    renderWithClient(<SessionsPanel />);
    await userEvent.click(await screen.findByRole("button", { name: "Sair desta conta" }));
    await vi.waitFor(() => expect(nav.replace).toHaveBeenCalledWith("/login"));
    await new Promise((resolve) => setTimeout(resolve, 50));
    expect(nav.replace).not.toHaveBeenCalledWith("/login?next=/settings/sessions");
    expect(new Headers(api.calls.find((c) => c.key === "POST /auth/logout")?.init.headers).get("X-CSRFToken")).toBe(
      "token-sintetico",
    );
  });
});
