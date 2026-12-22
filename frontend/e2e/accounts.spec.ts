import AxeBuilder from "@axe-core/playwright";
import { expect, test, type Page } from "@playwright/test";

import { login, PASSWORD, register, SERVER, syntheticEmail, verifyByEmail } from "./support/accounts";
import { waitForLink } from "./support/mailpit";

const NEW_PASSWORD = "Sintetica-Nova-2026!";

async function openSessions(page: Page) {
  await page.goto("/settings/sessions");
  await expect(page.getByText("Esta sessão")).toBeVisible(SERVER);
}

test.describe("Contas (T02): fluxo completo via nginx", () => {
  test("cadastro, verificação, sessões revogáveis, logout e redefinição de senha", async ({ page, browser }, testInfo) => {
    test.slow(); // fluxo longo com e-mails assíncronos (Celery + Mailpit)
    const consoleErrors: string[] = [];
    page.on("pageerror", (err) => consoleErrors.push(err.message));
    const email = syntheticEmail(testInfo, "contas");

    // Cadastro 18+ com aceite do aviso e consentimento de dados de saúde;
    // link de verificação chega por e-mail e o token sai da barra de endereço.
    await register(page, email);
    await verifyByEmail(page, email);
    expect(new URL(page.url()).search).toBe("");

    // Duas sessões: a primeira encerra a segunda, que perde acesso imediatamente (AC-02.4).
    await login(page, email, PASSWORD);
    const other = await browser.newContext();
    const otherPage = await other.newPage();
    await login(otherPage, email, PASSWORD);

    await openSessions(page);
    await expect(page.getByRole("main").getByRole("listitem")).toHaveCount(2);
    await page.getByRole("button", { name: /^Encerrar sessão:/ }).click();
    await page.getByRole("button", { name: /^Confirmar encerramento:/ }).click();
    await expect(page.getByText("Sessão encerrada.")).toBeVisible(SERVER);
    await expect(page.getByRole("main").getByRole("listitem")).toHaveCount(1);

    await otherPage.reload();
    await expect(otherPage).toHaveURL(/\/login\?next=/, SERVER);
    expect((await otherPage.request.get("/api/v1/auth/me")).status()).toBe(401);
    await other.close();

    await page.screenshot({ path: testInfo.outputPath(`sessions-${testInfo.project.name}.png`), fullPage: true });

    // Logout encerra a sessão atual.
    await page.getByRole("button", { name: "Sair desta conta" }).click();
    await expect(page).toHaveURL(/\/login$/, SERVER);
    expect((await page.request.get("/api/v1/auth/me")).status()).toBe(401);

    // Redefinição: resposta genérica, link por e-mail, nova senha funciona.
    await page.goto("/forgot-password");
    await page.getByLabel("E-mail").fill(email);
    await page.getByRole("button", { name: "Enviar link" }).click();
    await expect(page.getByText(/Se houver uma conta com este e-mail/)).toBeVisible(SERVER);
    await page.goto(await waitForLink(email, /Redefinição de senha/, "/reset-password"));
    // O token sai da barra de endereço assim que a página hidrata (antes do formulário aparecer).
    await expect(page.getByLabel("Nova senha")).toBeVisible(SERVER);
    await expect.poll(() => new URL(page.url()).search).toBe("");
    await page.getByLabel("Nova senha").fill(NEW_PASSWORD);
    await page.getByLabel("Confirme a senha").fill(NEW_PASSWORD);
    await page.getByRole("button", { name: "Salvar nova senha" }).click();
    await expect(page.getByText(/todas as sessões foram encerradas/)).toBeVisible(SERVER);
    await login(page, email, NEW_PASSWORD);

    const overflow = await page.evaluate(() => document.documentElement.scrollWidth - window.innerWidth);
    expect(overflow).toBeLessThanOrEqual(0);
    expect(consoleErrors).toEqual([]);
  });

  test("telas de conta sem violações WCAG 2.2 A/AA detectáveis (claro e escuro)", async ({ page }) => {
    test.slow(); // 4 telas × 2 temas de análise axe
    for (const path of ["/login", "/register", "/forgot-password", "/privacidade"]) {
      for (const colorScheme of ["light", "dark"] as const) {
        await page.emulateMedia({ colorScheme });
        await page.goto(path);
        await expect(page.getByRole("heading", { level: 1 })).toBeVisible();
        await page.waitForLoadState("networkidle");
        const results = await new AxeBuilder({ page })
          .withTags(["wcag2a", "wcag2aa", "wcag21a", "wcag21aa", "wcag22aa"])
          .analyze();
        expect(results.violations, `${path} ${colorScheme}: ${results.violations.map((v) => v.id).join(", ")}`).toEqual(
          [],
        );
      }
    }
  });

  test("rotas protegidas redirecionam ao login sem sessão", async ({ page }) => {
    await page.goto("/settings/sessions");
    await expect(page).toHaveURL(/\/login\?next=%2Fsettings%2Fsessions|\/login\?next=\/settings\/sessions/);
  });
});
