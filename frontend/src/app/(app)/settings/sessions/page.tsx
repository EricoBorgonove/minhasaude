import type { Metadata } from "next";

import { PageHeader } from "@/components/app/app-shell";
import { SessionsPanel } from "@/features/accounts/components/sessions-panel";
import { t } from "@/lib/i18n";

export const metadata: Metadata = { title: t("sessions.title"), robots: { index: false } };

export default function Page() {
  return (
    <>
      <PageHeader title={t("sessions.title")} subtitle={t("sessions.subtitle")} />
      <SessionsPanel />
    </>
  );
}
