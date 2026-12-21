import Link from "next/link";
import type * as React from "react";

import { t } from "@/lib/i18n";

/** Moldura das telas públicas de conta: um único h1, conteúdo centralizado e aviso de privacidade. */
export function AuthShell({ title, subtitle, children }: { title: string; subtitle?: string; children: React.ReactNode }) {
  return (
    <div className="flex min-h-dvh flex-col">
      <header className="border-b border-border">
        <div className="mx-auto flex max-w-5xl items-center px-6 py-4">
          <Link href="/" className="text-lg font-semibold tracking-tight">
            {t("brand.name")}
          </Link>
        </div>
      </header>
      <main className="mx-auto flex w-full max-w-md flex-1 flex-col gap-6 px-6 py-10">
        <div className="flex flex-col gap-2">
          <h1 className="text-2xl font-semibold">{title}</h1>
          {subtitle ? <p className="text-muted">{subtitle}</p> : null}
        </div>
        {children}
      </main>
      <footer className="border-t border-border">
        <div className="mx-auto flex max-w-5xl px-6 py-4 text-sm">
          <Link href="/privacidade" className="text-accent underline underline-offset-4">
            {t("nav.privacy")}
          </Link>
        </div>
      </footer>
    </div>
  );
}
