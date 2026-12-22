import { expect } from "@playwright/test";

/** Caixa de saída de TESTE (Mailpit, compose.e2e.yaml). Nunca aponta para o SMTP real. */
const MAILPIT_URL = process.env.MAILPIT_URL ?? "http://localhost:8025";

interface Summary {
  ID: string;
  Subject: string;
}

/** Aguarda o e-mail com o assunto para o destinatário e devolve o primeiro link do caminho indicado. */
export async function waitForLink(to: string, subject: RegExp, path: string): Promise<string> {
  let link: string | undefined;
  await expect
    .poll(
      async () => {
        const query = encodeURIComponent(`to:"${to}"`);
        const search = await fetch(`${MAILPIT_URL}/api/v1/search?query=${query}`).then((r) => r.json());
        const message = (search.messages as Summary[]).find((m) => subject.test(m.Subject));
        if (!message) return undefined;
        const full = await fetch(`${MAILPIT_URL}/api/v1/message/${message.ID}`).then((r) => r.json());
        link = (full.Text as string).match(new RegExp(`https?://\\S+${path}\\?token=\\S+`))?.[0];
        return link;
      },
      { message: `e-mail "${subject}" para ${to}`, timeout: 20_000 },
    )
    .toBeTruthy();
  // O link aponta para PUBLIC_BASE_URL; o navegador de teste usa o mesmo origin via baseURL.
  const url = new URL(link as string);
  return `${url.pathname}${url.search}`;
}
