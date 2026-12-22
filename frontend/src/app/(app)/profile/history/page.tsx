import type { Metadata } from "next";

import { PageHeader } from "@/components/app/app-shell";
import { RequireVerified } from "@/components/app/require-verified";
import { AllergiesSection, ClinicalHistorySection, ConditionsSection } from "@/features/profiles/components/sections";
import { t } from "@/lib/i18n";

export const metadata: Metadata = { title: t("history.title"), robots: { index: false } };

export default function Page() {
  return (
    <>
      <PageHeader title={t("history.title")} subtitle={t("history.subtitle")} />
      <RequireVerified>
        <ConditionsSection />
        <AllergiesSection />
        <ClinicalHistorySection />
      </RequireVerified>
    </>
  );
}
