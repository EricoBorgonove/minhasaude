import AxeBuilder from "@axe-core/playwright";
import { expect, test, type Page } from "@playwright/test";

import { waitForLink } from "./support/mailpit";

// Dados 100% sintéticos. Cada projeto (360/768/1440) usa um e-mail próprio.
const PASSWORD = "Sintetica-Forte-2026!";
const NEW_PASSWORD = "Sintetica-Nova-2026!";
// Passos que dependem do servidor (hash Argon2id de 100 MiB, e-mail via Celery) são lentos na VM de CI/dev.
const SERVER = { timeout: 20_000 };

async function login(page: Page, email: string, password: string) {
  await page.goto("/login");
  await page.getByLabel("E-mail").fill(email);
  await page.getByLabel("Senha", { exact: true }).fill(password);
  await page.getByRole("button", { name: "Entrar" }).click();
  await expect(page).toHaveURL(/\/settings\/sessions$/, SERVER);
  await expect(page.getByText("Esta sessão")).toBeVisible();
}

test.describe("Contas (T02): fluxo completo via nginx", () => {
  test("cadastro, verificação, sessões revogáveis, logout e redefinição de senha", async ({ page, browser }, testInfo) => {
    test.slow(); // fluxo longo com e-mails assíncronos (Celery + Mailpit)
    const consoleErrors: string[] = [];
    page.on("pageerror", (err) => consoleErrors.push(err.message));
    const email = `e2e-${testInfo.project.name}-${Date.now()}@example.test`;

    // Cadastro 18+ com aceite do aviso e consentimento de dados de saúde.
    await page.goto("/register");
    await page.getByLabel("E-mail").fill(email);
    await page.getByLabel("Senha", { exact: true }).fill(PASSWORD);
    await page.getByLabel("Confirme a senha").fill(PASSWORD);
    await page.getByLabel("Data de nascimento").fill("1990-05-17");
    await page.getByLabel(/Li e aceito o aviso de privacidade/).check();
    await page.getByLabel(/Autorizo o tratamento dos dados de saúde/).check();
    await page.getByRole("button", { name: "Criar conta" }).click();
    await expect(page.getByText("Verifique seu e-mail")).toBeVisible(SERVER);

    // Link de verificação chega por e-mail; o token sai da barra de endereço.
    await page.goto(await waitForLink(email, /Confirme seu e-mail/, "/verify"));
    await expect(page.getByText(/E-mail confirmado/)).toBeVisible(SERVER);
    expect(new URL(page.url()).search).toBe("");

    // Duas sessões: a primeira encerra a segunda, que perde acesso imediatamente (AC-02.4).
    await login(page, email, PASSWORD);
    const other = await browser.newContext();
    const otherPage = await other.newPage();
    await login(otherPage, email, PASSWORD);

    await page.reload();
    await expect(page.getByRole("listitem")).toHaveCount(2);
    await page.getByRole("button", { name: /^Encerrar sessão:/ }).click();
    await page.getByRole("button", { name: /^Confirmar encerramento:/ }).click();
    await expect(page.getByText("Sessão encerrada.")).toBeVisible(SERVER);
    await expect(page.getByRole("listitem")).toHaveCount(1);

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
