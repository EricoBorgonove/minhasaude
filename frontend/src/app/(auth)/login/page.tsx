import type { Metadata } from "next";
import { Suspense } from "react";

import { AuthShell } from "@/features/accounts/components/auth-shell";
import { LoginForm } from "@/features/accounts/components/login-form";
import { t } from "@/lib/i18n";

export const metadata: Metadata = { title: t("login.title"), robots: { index: false } };

export default function Page() {
  return (
    <AuthShell title={t("login.title")} subtitle={t("login.subtitle")}>
      <Suspense fallback={<p role="status">{t("common.loading")}</p>}>
        <LoginForm />
      </Suspense>
    </AuthShell>
  );
}
