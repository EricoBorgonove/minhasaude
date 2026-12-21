"use client";

import { useMutation, useQueryClient } from "@tanstack/react-query";
import Link from "next/link";
import { useEffect, useRef } from "react";

import { Alert } from "@/components/ui/alert";
import { buttonClasses } from "@/components/ui/button";
import { ApiError } from "@/lib/http";
import { t } from "@/lib/i18n";

import { accountKeys, accountsApi } from "../api";
import { errorMessage } from "../errors";
import { useUrlToken } from "../use-url-token";

export function VerifyEmail() {
  const token = useUrlToken();
  const queryClient = useQueryClient();
  const started = useRef(false);
  const verify = useMutation({
    mutationFn: accountsApi.verifyEmail,
    onSuccess: () => queryClient.invalidateQueries({ queryKey: accountKeys.me }),
  });
  const { mutate } = verify;

  useEffect(() => {
    // Token de uso único: nunca enviar duas vezes (StrictMode executa efeitos em dobro em dev).
    if (token && !started.current) {
      started.current = true;
      mutate(token);
    }
  }, [token, mutate]);

  if (token === null) return <Alert tone="error">{t("verify.missing")}</Alert>;
  if (verify.isSuccess) {
    return (
      <div className="flex flex-col gap-4">
        <Alert tone="success">{t("verify.success")}</Alert>
        <Link href="/settings/sessions" className={buttonClasses("primary")}>
          {t("verify.continue")}
        </Link>
      </div>
    );
  }
  if (verify.isError) {
    const invalid = verify.error instanceof ApiError && verify.error.code === "invalid_token";
    return (
      <div className="flex flex-col gap-4">
        <Alert tone="error">{invalid ? t("verify.invalid") : errorMessage(verify.error)}</Alert>
        <p className="text-sm text-muted">{t("verify.resendHint")}</p>
        <Link href="/login" className="text-accent underline underline-offset-4">
          {t("common.backToLogin")}
        </Link>
      </div>
    );
  }
  return <p role="status">{t("verify.loading")}</p>;
}
