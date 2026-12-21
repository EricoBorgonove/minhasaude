import type { Metadata } from "next";
import { Suspense } from "react";

import { AuthShell } from "@/features/accounts/components/auth-shell";
import { SessionsPanel } from "@/features/accounts/components/sessions-panel";
import { t } from "@/lib/i18n";

export const metadata: Metadata = { title: t("sessions.title"), robots: { index: false } };

export default function Page() {
  return (
    <AuthShell title={t("sessions.title")} subtitle={t("sessions.subtitle")}>
      <Suspense fallback={<p role="status">{t("common.loading")}</p>}>
        <SessionsPanel />
      </Suspense>
    </AuthShell>
  );
}
