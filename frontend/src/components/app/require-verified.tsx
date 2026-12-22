"use client";

import { useQuery } from "@tanstack/react-query";
import Link from "next/link";

import { accountKeys, accountsApi } from "@/features/accounts/api";
import { UnverifiedNotice } from "@/features/accounts/components/unverified-notice";
import { t } from "@/lib/i18n";

/** Dados de saúde só com e-mail confirmado (AC-02.2); o servidor também bloqueia (403). */
export function RequireVerified({ children }: { children: React.ReactNode }) {
  const me = useQuery({ queryKey: accountKeys.me, queryFn: accountsApi.me, retry: false });
  if (!me.data) return null;
  if (!me.data.email_verified) {
    return (
      <div className="flex flex-col gap-3">
        <UnverifiedNotice />
        <Link href="/settings/sessions" className="w-fit text-accent underline underline-offset-4">
          {t("nav.sessions")}
        </Link>
      </div>
    );
  }
  return children;
}
