import type { Metadata } from "next";
import { Suspense } from "react";

import { AuthShell } from "@/features/accounts/components/auth-shell";
import { RegisterForm } from "@/features/accounts/components/register-form";
import { t } from "@/lib/i18n";

export const metadata: Metadata = { title: t("register.title"), robots: { index: false } };

export default function Page() {
  return (
    <AuthShell title={t("register.title")} subtitle={t("register.subtitle")}>
      <Suspense fallback={<p role="status">{t("common.loading")}</p>}>
        <RegisterForm />
      </Suspense>
    </AuthShell>
  );
}
