"use client";

import { useQuery } from "@tanstack/react-query";
import Link from "next/link";
import { usePathname, useRouter } from "next/navigation";
import { useEffect } from "react";

import { Button } from "@/components/ui/button";
import { accountKeys, accountsApi } from "@/features/accounts/api";
import { isLeaving, resetLeaving, useLogout } from "@/features/accounts/logout";
import { ApiError } from "@/lib/http";
import { t } from "@/lib/i18n";
import { cn } from "@/lib/utils";
import type { MessageKey } from "@/messages/pt-BR";

const LINKS: { href: string; label: MessageKey }[] = [
  { href: "/profile", label: "nav.profile" },
  { href: "/profile/history", label: "nav.history" },
  { href: "/profile/emergency-contacts", label: "nav.contacts" },
  { href: "/settings/sessions", label: "nav.sessions" },
];

/** Moldura mínima da área logada (D7/ADR-013); a T04 a substitui pelo AppShell completo. */
export function AppShell({ children }: { children: React.ReactNode }) {
  const pathname = usePathname();
  const router = useRouter();
  const me = useQuery({ queryKey: accountKeys.me, queryFn: accountsApi.me, retry: false });
  const logout = useLogout();
  const unauthorized = me.error instanceof ApiError && me.error.status === 401;

  useEffect(() => resetLeaving(), []);
  useEffect(() => {
    if (unauthorized && !isLeaving()) router.replace(`/login?next=${encodeURIComponent(pathname)}`);
  }, [unauthorized, pathname, router]);

  return (
    <div className="flex min-h-dvh flex-col">
      <header className="border-b border-border">
        <div className="mx-auto flex max-w-5xl flex-wrap items-center justify-between gap-x-6 gap-y-2 px-6 py-3">
          <Link href="/profile" className="text-lg font-semibold tracking-tight">
            {t("brand.name")}
          </Link>
          <nav aria-label={t("nav.main")}>
            <ul className="flex flex-wrap items-center gap-x-4 gap-y-1">
              {LINKS.map((link) => {
                const active = pathname === link.href;
                return (
                  <li key={link.href}>
                    <Link
                      href={link.href}
                      aria-current={active ? "page" : undefined}
                      className={cn(
                        "inline-flex min-h-11 items-center underline-offset-4 hover:underline",
                        active ? "font-semibold text-foreground underline" : "text-accent",
                      )}
                    >
                      {t(link.label)}
                    </Link>
                  </li>
                );
              })}
              <li>
                <Button variant="link" className="min-h-11" onClick={() => logout.mutate()} disabled={logout.isPending}>
                  {t("nav.logout")}
                </Button>
              </li>
            </ul>
          </nav>
        </div>
      </header>
      <main className="mx-auto flex w-full max-w-3xl flex-1 flex-col gap-6 px-6 py-8">
        {me.isSuccess ? children : <p role="status">{t("common.loading")}</p>}
      </main>
      <footer className="border-t border-border">
        <div className="mx-auto flex max-w-5xl flex-col gap-2 px-6 py-4 text-sm text-muted">
          <p>{t("home.disclaimer")}</p>
          <Link href="/privacidade" className="w-fit text-accent underline underline-offset-4">
            {t("nav.privacy")}
          </Link>
        </div>
      </footer>
    </div>
  );
}

export function PageHeader({ title, subtitle }: { title: string; subtitle?: string }) {
  return (
    <div className="flex flex-col gap-2">
      <h1 className="text-2xl font-semibold">{title}</h1>
      {subtitle ? <p className="text-muted">{subtitle}</p> : null}
    </div>
  );
}
