import { ptBR, type MessageKey } from "@/messages/pt-BR";

/** Idioma único na V1 (pt-BR); textos sempre por chave para permitir novas traduções. */
export const locale = "pt-BR";

export function t(key: MessageKey): string {
  return ptBR[key];
}

export function formatDecimal(value: number, maximumFractionDigits = 2): string {
  return new Intl.NumberFormat(locale, { maximumFractionDigits }).format(value);
}

/** Data e hora curtas no fuso do navegador (ex.: 21/12/2026, 14:05). */
export function formatDateTime(iso: string): string {
  return new Intl.DateTimeFormat(locale, { dateStyle: "short", timeStyle: "short" }).format(new Date(iso));
}
