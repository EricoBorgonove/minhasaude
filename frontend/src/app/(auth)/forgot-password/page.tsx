import type { Metadata } from "next";
import { Suspense } from "react";

import { AuthShell } from "@/features/accounts/components/auth-shell";
import { ForgotPasswordForm } from "@/features/accounts/components/forgot-password-form";
import { t } from "@/lib/i18n";

export const metadata: Metadata = { title: t("forgot.title"), robots: { index: false } };

export default function Page() {
  return (
    <AuthShell title={t("forgot.title")} subtitle={t("forgot.subtitle")}>
      <Suspense fallback={<p role="status">{t("common.loading")}</p>}>
        <ForgotPasswordForm />
      </Suspense>
    </AuthShell>
  );
}
