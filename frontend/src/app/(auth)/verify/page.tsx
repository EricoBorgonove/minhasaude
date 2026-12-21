import type { Metadata } from "next";
import { Suspense } from "react";

import { AuthShell } from "@/features/accounts/components/auth-shell";
import { VerifyEmail } from "@/features/accounts/components/verify-email";
import { t } from "@/lib/i18n";

export const metadata: Metadata = { title: t("verify.title"), robots: { index: false } };

export default function Page() {
  return (
    <AuthShell title={t("verify.title")}>
      <Suspense fallback={<p role="status">{t("common.loading")}</p>}>
        <VerifyEmail />
      </Suspense>
    </AuthShell>
  );
}
