import type { Metadata } from "next";

import { PageHeader } from "@/components/app/app-shell";
import { RequireVerified } from "@/components/app/require-verified";
import { ProfileForm } from "@/features/profiles/components/profile-form";
import { ResourceSection } from "@/features/profiles/components/resource-section";
import { heightsResource } from "@/features/profiles/resources";
import { t } from "@/lib/i18n";

export const metadata: Metadata = { title: t("profile.title"), robots: { index: false } };

export default function Page() {
  return (
    <>
      <PageHeader title={t("profile.title")} subtitle={t("profile.subtitle")} />
      <RequireVerified>
        <ProfileForm />
        <ResourceSection config={heightsResource} />
      </RequireVerified>
    </>
  );
}
