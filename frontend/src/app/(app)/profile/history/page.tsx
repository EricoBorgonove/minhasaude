import type { Metadata } from "next";

import { PageHeader } from "@/components/app/app-shell";
import { RequireVerified } from "@/components/app/require-verified";
import { ResourceSection } from "@/features/profiles/components/resource-section";
import { allergiesResource, clinicalResource, conditionsResource } from "@/features/profiles/resources";
import { t } from "@/lib/i18n";

export const metadata: Metadata = { title: t("history.title"), robots: { index: false } };

export default function Page() {
  return (
    <>
      <PageHeader title={t("history.title")} subtitle={t("history.subtitle")} />
      <RequireVerified>
        <ResourceSection config={conditionsResource} />
        <ResourceSection config={allergiesResource} />
        <ResourceSection config={clinicalResource} />
      </RequireVerified>
    </>
  );
}
