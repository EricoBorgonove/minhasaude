import { screen } from "@testing-library/react";
import { afterEach, describe, expect, it, vi } from "vitest";

import { errorBody, ME, mockApi, renderWithClient } from "@/test/api-mock";

import { AppShell } from "./app-shell";
import { RequireVerified } from "./require-verified";

const nav = vi.hoisted(() => ({ replace: vi.fn(), pathname: "/profile/history" }));
vi.mock("next/navigation", () => ({
  useRouter: () => ({ replace: nav.replace, push: nav.replace }),
  usePathname: () => nav.pathname,
}));

afterEach(() => {
  vi.unstubAllGlobals();
  nav.replace.mockReset();
});

describe("AppShell", () => {
  it("marca a página atual na navegação e só mostra o conteúdo com sessão", async () => {
    mockApi({ "GET /auth/me": { status: 200, body: ME } });
    renderWithClient(
      <AppShell>
        <p>conteúdo</p>
      </AppShell>,
    );
    expect(await screen.findByText("conteúdo")).toBeInTheDocument();
    expect(screen.getByRole("link", { name: "Histórico" })).toHaveAttribute("aria-current", "page");
    expect(screen.getByRole("link", { name: "Perfil" })).not.toHaveAttribute("aria-current");
    expect(screen.getByRole("button", { name: "Sair" })).toBeInTheDocument();
  });

  it("sem sessão volta ao login preservando a página", async () => {
    mockApi({ "GET /auth/me": { status: 401, body: errorBody("not_authenticated", "x") } });
    renderWithClient(
      <AppShell>
        <p>conteúdo</p>
      </AppShell>,
    );
    await vi.waitFor(() => expect(nav.replace).toHaveBeenCalledWith("/login?next=%2Fprofile%2Fhistory"));
    expect(screen.queryByText("conteúdo")).not.toBeInTheDocument();
  });
});

describe("RequireVerified", () => {
  it("bloqueia dados de saúde até confirmar o e-mail", async () => {
    mockApi({ "GET /auth/me": { status: 200, body: { ...ME, email_verified: false } } });
    renderWithClient(
      <RequireVerified>
        <p>dados de saúde</p>
      </RequireVerified>,
    );
    expect(await screen.findByText("Confirme seu e-mail")).toBeInTheDocument();
    expect(screen.queryByText("dados de saúde")).not.toBeInTheDocument();
  });
});
