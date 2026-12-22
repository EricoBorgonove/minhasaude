"use client";

import { useMutation } from "@tanstack/react-query";

import { Alert } from "@/components/ui/alert";
import { Button } from "@/components/ui/button";
import { t } from "@/lib/i18n";

import { accountsApi } from "../api";
import { errorMessage } from "../errors";

export function UnverifiedNotice() {
  const resend = useMutation({ mutationFn: accountsApi.resendVerification });
  return (
    <Alert tone="warning">
      <p className="font-semibold">{t("unverified.title")}</p>
      <p className="mt-1">{t("unverified.body")}</p>
      {resend.isSuccess ? <p className="mt-2">{t("unverified.sent")}</p> : null}
      {resend.isError ? <p className="mt-2 text-danger">{errorMessage(resend.error)}</p> : null}
      <Button variant="link" className="mt-2" onClick={() => resend.mutate()} disabled={resend.isPending}>
        {resend.isPending ? t("unverified.resending") : t("unverified.resend")}
      </Button>
    </Alert>
  );
}

