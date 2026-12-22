import type { Metadata } from "next";

import { PageHeader } from "@/components/app/app-shell";
import { RequireVerified } from "@/components/app/require-verified";
import { EmergencyContactsSection } from "@/features/profiles/components/sections";
import { t } from "@/lib/i18n";

export const metadata: Metadata = { title: t("contacts.title"), robots: { index: false } };

export default function Page() {
  return (
    <>
      <PageHeader title={t("contacts.title")} subtitle={t("contacts.subtitle")} />
      <RequireVerified>
        <EmergencyContactsSection />
      </RequireVerified>
    </>
  );
}
