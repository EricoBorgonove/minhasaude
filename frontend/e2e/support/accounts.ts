import { expect, type Page, type TestInfo } from "@playwright/test";

import { waitForLink } from "./mailpit";

// Dados 100% sintéticos.
export const PASSWORD = "Sintetica-Forte-2026!";
// Passos que dependem do servidor (hash Argon2id de 100 MiB, e-mail via Celery) são lentos na VM.
export const SERVER = { timeout: 20_000 };

export function syntheticEmail(testInfo: TestInfo, tag: string) {
  return `e2e-${tag}-${testInfo.project.name}-${Date.now()}@example.test`;
}

export async function register(page: Page, email: string, password = PASSWORD) {
  await page.goto("/register");
  await page.getByLabel("E-mail").fill(email);
  await page.getByLabel("Senha", { exact: true }).fill(password);
  await page.getByLabel("Confirme a senha").fill(password);
  await page.getByLabel("Data de nascimento").fill("1990-05-17");
  await page.getByLabel(/Li e aceito o aviso de privacidade/).check();
  await page.getByLabel(/Autorizo o tratamento dos dados de saúde/).check();
  await page.getByRole("button", { name: "Criar conta" }).click();
  await expect(page.getByText("Verifique seu e-mail")).toBeVisible(SERVER);
}

export async function verifyByEmail(page: Page, email: string) {
  await page.goto(await waitForLink(email, /Confirme seu e-mail/, "/verify"));
  await expect(page.getByText(/E-mail confirmado/)).toBeVisible(SERVER);
}

/** Entra e chega ao destino padrão (/profile, D7/T03). */
export async function login(page: Page, email: string, password = PASSWORD) {
  await page.goto("/login");
  await page.getByLabel("E-mail").fill(email);
  await page.getByLabel("Senha", { exact: true }).fill(password);
  await page.getByRole("button", { name: "Entrar" }).click();
  await expect(page).toHaveURL(/\/profile$/, SERVER);
}

export async function createVerifiedAccount(page: Page, email: string) {
  await register(page, email);
  await verifyByEmail(page, email);
  await login(page, email);
}
