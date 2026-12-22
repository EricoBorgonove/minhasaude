import type { Metadata } from "next";

import { PageHeader } from "@/components/app/app-shell";
import { RequireVerified } from "@/components/app/require-verified";
import { ProfileForm } from "@/features/profiles/components/profile-form";
import { HeightsSection } from "@/features/profiles/components/sections";
import { t } from "@/lib/i18n";

export const metadata: Metadata = { title: t("profile.title"), robots: { index: false } };

export default function Page() {
  return (
    <>
      <PageHeader title={t("profile.title")} subtitle={t("profile.subtitle")} />
      <RequireVerified>
        <ProfileForm />
        <HeightsSection />
      </RequireVerified>
    </>
  );
}
