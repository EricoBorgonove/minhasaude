import AxeBuilder from "@axe-core/playwright";
import { expect, test, type Page } from "@playwright/test";

import { createVerifiedAccount, SERVER, syntheticEmail } from "./support/accounts";

// Dados clínicos 100% sintéticos.
const section = (page: Page, name: string) => page.getByRole("region", { name, exact: true });

async function addRecord(page: Page, region: string, addLabel: string, fill: () => Promise<void>) {
  const box = section(page, region);
  const details = box.locator("details");
  if (!(await details.evaluate((el) => (el as HTMLDetailsElement).open))) {
    await box.getByText(addLabel, { exact: true }).click();
  }
  // Cada registro listado tem um botão "Excluir: …"; a mensagem de sucesso pode ser de um envio anterior.
  const items = box.getByRole("button", { name: /^Excluir:/ });
  const before = await items.count();
  await fill();
  await box.getByRole("button", { name: "Adicionar", exact: true }).click();
  await expect(items).toHaveCount(before + 1, SERVER);
  await expect(box.getByText("Registro adicionado.")).toBeVisible();
}

async function expectAccessible(page: Page, label: string) {
  for (const colorScheme of ["light", "dark"] as const) {
    await page.emulateMedia({ colorScheme });
    await page.waitForLoadState("networkidle");
    const results = await new AxeBuilder({ page })
      .withTags(["wcag2a", "wcag2aa", "wcag21a", "wcag21aa", "wcag22aa"])
      .analyze();
    expect(results.violations, `${label} ${colorScheme}: ${results.violations.map((v) => v.id).join(", ")}`).toEqual([]);
  }
  const overflow = await page.evaluate(() => document.documentElement.scrollWidth - window.innerWidth);
  expect(overflow, `${label}: rolagem horizontal`).toBeLessThanOrEqual(0);
}

test.describe("Perfil de saúde (T03): fluxo completo via nginx", () => {
  test("perfil, altura histórica, histórico clínico e contatos de emergência", async ({ page }, testInfo) => {
    test.slow(); // cadastro + verificação por e-mail + 3 telas × 2 temas de análise axe
    const pageErrors: string[] = [];
    page.on("pageerror", (err) => pageErrors.push(err.message));
    await createVerifiedAccount(page, syntheticEmail(testInfo, "perfil"));

    // Perfil: começa vazio; tipo sanguíneo só se o titular souber.
    const bloodType = page.getByLabel("Tipo sanguíneo");
    await expect(bloodType).toHaveValue("", SERVER);
    await expect(page.getByText("Altura atual").locator("xpath=following-sibling::dd[1]")).toHaveText("Não informado");
    await page.getByLabel("Nome de exibição (opcional)").fill("Pessoa Sintética");
    await bloodType.selectOption("O-");
    await page.getByRole("button", { name: "Salvar", exact: true }).click();
    await expect(page.getByText("Alterações salvas.")).toBeVisible(SERVER);
    await page.reload();
    await expect(page.getByLabel("Tipo sanguíneo")).toHaveValue("O-", SERVER);
    await expect(page.getByLabel("Nome de exibição (opcional)")).toHaveValue("Pessoa Sintética");

    // Altura histórica (AC-03.2): a altura atual é a medição mais recente, não a última digitada.
    const heights = section(page, "Altura");
    await addRecord(page, "Altura", "Registrar altura", async () => {
      await heights.getByLabel("Data da medição").fill("2024-03-05");
      await heights.getByLabel("Altura (cm)").fill("175,0");
    });
    await addRecord(page, "Altura", "Registrar altura", async () => {
      await heights.getByLabel("Data da medição").fill("2020-01-10");
      await heights.getByLabel("Altura (cm)").fill("170");
    });
    await expect(heights.getByRole("listitem").filter({ hasText: " cm" })).toHaveText([/175,0 cm/, /170,0 cm/]);
    await expect(page.getByText("Altura atual").locator("xpath=following-sibling::dd[1]")).toHaveText("175,0 cm");
    await expectAccessible(page, "/profile");

    // Histórico: condição, alergia (com aviso) e cirurgia; editar e excluir com confirmação.
    await page.getByRole("link", { name: "Histórico" }).click();
    await expect(page).toHaveURL(/\/profile\/history$/);
    const conditions = section(page, "Condições de saúde");
    await addRecord(page, "Condições de saúde", "Adicionar condição", async () => {
      await conditions.getByLabel("Nome da condição").fill("Condição sintética A");
      await conditions.getByLabel("Situação").selectOption("controlled");
    });
    await expect(conditions.getByRole("listitem").getByText("Controlada")).toBeVisible();

    await conditions.getByRole("button", { name: "Editar: Condição sintética A" }).click();
    const editing = conditions.getByRole("listitem").filter({ has: page.getByRole("button", { name: "Cancelar" }) });
    await editing.getByLabel("Nome da condição").fill("Condição sintética B");
    await editing.getByRole("button", { name: "Salvar", exact: true }).click();
    await expect(conditions.getByText("Alterações salvas.")).toBeVisible(SERVER);
    await expect(conditions.getByText("Condição sintética B")).toBeVisible();

    const allergies = section(page, "Alergias");
    await expect(allergies.getByText(/SAMU 192/)).toBeVisible();
    await addRecord(page, "Alergias", "Adicionar alergia", async () => {
      await allergies.getByLabel("Alergia a").fill("Substância sintética");
      await allergies.getByLabel("Gravidade").selectOption("moderate");
    });
    await expect(allergies.getByText("Gravidade: Moderada")).toBeVisible();

    const clinical = section(page, "Cirurgias e histórico");
    await addRecord(page, "Cirurgias e histórico", "Adicionar evento", async () => {
      await clinical.getByLabel("Tipo").selectOption("surgery");
      await clinical.getByLabel("Descrição").fill("Procedimento sintético");
      await clinical.getByLabel("Data (opcional)").fill("2015-06-20");
    });
    await expect(clinical.getByText("20/06/2015")).toBeVisible();
    await expectAccessible(page, "/profile/history");

    await clinical.getByRole("button", { name: "Excluir: Cirurgia" }).click();
    await clinical.getByRole("button", { name: "Confirmar exclusão: Cirurgia" }).click();
    await expect(clinical.getByText("Registro excluído.")).toBeVisible(SERVER);
    await expect(clinical.getByText("Nenhum evento registrado.")).toBeVisible();

    // Contatos de emergência com aviso de consentimento do contato.
    await page.getByRole("link", { name: "Contatos" }).click();
    await expect(page).toHaveURL(/\/profile\/emergency-contacts$/);
    const contacts = section(page, "Contatos de emergência");
    await expect(contacts.getByText(/concordaram em ser seu contato de emergência/)).toBeVisible(SERVER);
    await addRecord(page, "Contatos de emergência", "Adicionar contato", async () => {
      await contacts.getByLabel("Nome").fill("Contato Sintético");
      await contacts.getByLabel("Relação").fill("Irmão");
      await contacts.getByLabel(/^Telefone/).fill("+55 11 90000-0000");
    });
    await expect(contacts.getByText("+55 11 90000-0000")).toBeVisible();
    await expectAccessible(page, "/profile/emergency-contacts");

    await page.screenshot({ path: testInfo.outputPath(`contacts-${testInfo.project.name}.png`), fullPage: true });
    expect(pageErrors).toEqual([]);
  });

  test("telas do perfil exigem sessão", async ({ page }) => {
    for (const path of ["/profile", "/profile/history", "/profile/emergency-contacts"]) {
      await page.goto(path);
      await expect(page).toHaveURL(new RegExp(`/login\\?next=${encodeURIComponent(path)}$`), SERVER);
    }
  });
});
