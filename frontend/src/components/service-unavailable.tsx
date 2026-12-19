"use client";

import { t } from "@/lib/i18n";

type Props = { onRetry?: () => void };

/** Estado de indisponibilidade sem detalhes técnicos (US-01). */
export function ServiceUnavailable({ onRetry }: Props) {
  return (
    <main className="mx-auto flex min-h-dvh max-w-xl flex-col items-center justify-center gap-4 px-6 text-center">
      <div role="alert" className="flex flex-col gap-3">
        <h1 className="text-2xl font-semibold">{t("unavailable.title")}</h1>
        <p className="text-muted">{t("unavailable.body")}</p>
      </div>
      {onRetry ? (
        <button
          type="button"
          onClick={onRetry}
          className="min-h-11 rounded-md bg-primary px-5 font-medium text-primary-foreground hover:opacity-90"
        >
          {t("unavailable.retry")}
        </button>
      ) : null}
    </main>
  );
}
