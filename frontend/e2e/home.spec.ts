import AxeBuilder from "@axe-core/playwright";
import { expect, test } from "@playwright/test";

test.describe("Página inicial pública (via nginx, mesmo origin)", () => {
  test("carrega sem erros de console/CSP, sem rolagem horizontal e com evidência visual", async ({ page }, testInfo) => {
    const consoleErrors: string[] = [];
    page.on("console", (msg) => msg.type() === "error" && consoleErrors.push(msg.text()));
    page.on("pageerror", (err) => consoleErrors.push(err.message));

    const response = await page.goto("/");
    expect(response?.status()).toBe(200);
    await expect(page.getByRole("heading", { level: 1 })).toHaveText("Sua saúde. Sua evolução. Sua vida.");
    await expect(page.getByText(/cadastro ainda não está disponível/i)).toBeVisible();
    await page.waitForLoadState("networkidle");

    const overflow = await page.evaluate(() => document.documentElement.scrollWidth - window.innerWidth);
    expect(overflow).toBeLessThanOrEqual(0);
    expect(consoleErrors).toEqual([]);

    await page.screenshot({ path: testInfo.outputPath(`home-${testInfo.project.name}.png`), fullPage: true });
  });

  test("não tem violações de acessibilidade WCAG 2.2 A/AA detectáveis (claro e escuro)", async ({ page }) => {
    for (const colorScheme of ["light", "dark"] as const) {
      await page.emulateMedia({ colorScheme });
      await page.goto("/");
      const results = await new AxeBuilder({ page })
        .withTags(["wcag2a", "wcag2aa", "wcag21a", "wcag21aa", "wcag22aa"])
        .analyze();
      expect(results.violations, `${colorScheme}: ${results.violations.map((v) => v.id).join(", ")}`).toEqual([]);
    }
  });

  test("envia CSP com nonce e cabeçalhos anti-framing", async ({ request }) => {
    const response = await request.get("/");
    const headers = response.headers();
    expect(headers["content-security-policy"]).toMatch(/script-src 'self' 'nonce-[^']+' 'strict-dynamic'/);
    expect(headers["content-security-policy"]).toContain("frame-ancestors 'none'");
    expect(headers["x-frame-options"]).toBe("DENY");
    expect(headers["x-powered-by"]).toBeUndefined();
  });
});

test.describe("Página não encontrada", () => {
  test("permite voltar ao início pelo teclado com foco visível", async ({ page }) => {
    const response = await page.goto("/rota-inexistente");
    expect(response?.status()).toBe(404);
    await page.keyboard.press("Tab");
    const link = page.getByRole("link", { name: "Voltar à página inicial" });
    await expect(link).toBeFocused();
    const outline = await link.evaluate((el) => getComputedStyle(el).outlineStyle);
    expect(outline).not.toBe("none");
    await page.keyboard.press("Enter");
    await expect(page).toHaveURL(/\/$/);
  });
});

test.describe("Health checks pela borda (AC-01.2)", () => {
  test("live e ready retornam 200 sem dados privados", async ({ request }) => {
    for (const path of ["/api/v1/health/live", "/api/v1/health/ready"]) {
      const response = await request.get(path);
      expect(response.status()).toBe(200);
      expect(await response.json()).toEqual({ status: "ok" });
      expect(response.headers()["cache-control"]).toBe("no-store");
    }
  });

  test("health interno do frontend não é exposto", async ({ request }) => {
    expect((await request.get("/healthz")).status()).toBe(404);
  });
});
