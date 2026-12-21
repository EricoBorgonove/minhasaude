import type { Metadata } from "next";
import { Suspense } from "react";

import { AuthShell } from "@/features/accounts/components/auth-shell";
import { ResetPasswordForm } from "@/features/accounts/components/reset-password-form";
import { t } from "@/lib/i18n";

export const metadata: Metadata = { title: t("reset.title"), robots: { index: false } };

export default function Page() {
  return (
    <AuthShell title={t("reset.title")}>
      <Suspense fallback={<p role="status">{t("common.loading")}</p>}>
        <ResetPasswordForm />
      </Suspense>
    </AuthShell>
  );
}
