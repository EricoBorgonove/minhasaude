"use client";

import { useQuery } from "@tanstack/react-query";

import { buttonClasses } from "@/components/ui/button";
import { t } from "@/lib/i18n";

import { accountKeys, accountsApi, oauthStartUrl, type OAuthProviderId } from "../api";

const LABELS: Record<OAuthProviderId, "auth.provider.google" | "auth.provider.apple"> = {
  google: "auth.provider.google",
  apple: "auth.provider.apple",
};

/** Botões apenas para provedores configurados no servidor; ausentes não aparecem (sem login simulado). */
export function ProviderButtons({ next }: { next?: string }) {
  const { data } = useQuery({ queryKey: accountKeys.providers, queryFn: accountsApi.providers, staleTime: 5 * 60_000 });
  const available = (data?.providers ?? []).filter(
    (p): p is { id: OAuthProviderId; available: true } => p.id !== "password" && p.available,
  );
  if (available.length === 0) return null;
  return (
    <div className="flex flex-col gap-3">
      <div className="flex items-center gap-3 text-sm text-muted" aria-hidden="true">
        <span className="h-px flex-1 bg-border" />
        {t("auth.or")}
        <span className="h-px flex-1 bg-border" />
      </div>
      {available.map((provider) => (
        <a key={provider.id} href={oauthStartUrl(provider.id, next)} className={buttonClasses("secondary")}>
          {t(LABELS[provider.id])}
        </a>
      ))}
    </div>
  );
}
