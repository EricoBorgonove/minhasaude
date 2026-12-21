import type { FieldValues, Path, UseFormSetError } from "react-hook-form";

import { ApiError } from "@/lib/http";
import { t } from "@/lib/i18n";
import { ptBR, type MessageKey } from "@/messages/pt-BR";

/** Mensagem geral para um erro da API; field_errors vão para os campos via applyFieldErrors. */
export function errorMessage(error: unknown): string {
  if (!(error instanceof ApiError)) return t("common.unexpectedError");
  if (error.code === "network_error") return t("common.networkError");
  if (error.status === 429) return t("common.tooManyRequests");
  if (error.status >= 500 || error.code === "unknown_error") return t("common.unexpectedError");
  if (Object.keys(error.fieldErrors).length > 0 && error.code === "validation_error") return t("common.reviewFields");
  return error.message;
}

/** Copia erros de campo do envelope para o formulário; retorna os campos não mapeados. */
export function applyFieldErrors<T extends FieldValues>(
  error: unknown,
  setError: UseFormSetError<T>,
  fieldMap: Record<string, Path<T>>,
): string[] {
  if (!(error instanceof ApiError)) return [];
  const unmapped: string[] = [];
  for (const [field, messages] of Object.entries(error.fieldErrors)) {
    const target = fieldMap[field];
    if (target) setError(target, { type: "server", message: messages.join(" ") });
    else unmapped.push(...messages);
  }
  return unmapped;
}

export function oauthErrorMessage(code: string | null): string | null {
  if (!code) return null;
  const key = `oauthError.${code}` as MessageKey;
  return key in ptBR ? t(key) : t("oauthError.unknown");
}
