"use client";

import { zodResolver } from "@hookform/resolvers/zod";
import { useMutation, useQueryClient } from "@tanstack/react-query";
import Link from "next/link";
import { useForm } from "react-hook-form";

import { Alert } from "@/components/ui/alert";
import { Button, buttonClasses } from "@/components/ui/button";
import { FormField } from "@/components/ui/form-field";
import { ApiError } from "@/lib/http";
import { t } from "@/lib/i18n";

import { accountsApi } from "../api";
import { applyFieldErrors, errorMessage } from "../errors";
import { resetSchema, type ResetValues } from "../schemas";
import { useUrlToken } from "../use-url-token";

function InvalidLink() {
  return (
    <div className="flex flex-col gap-4">
      <Alert tone="error">{t("reset.invalid")}</Alert>
      <Link href="/forgot-password" className="text-accent underline underline-offset-4">
        {t("reset.requestNew")}
      </Link>
    </div>
  );
}

export function ResetPasswordForm() {
  const token = useUrlToken();
  const queryClient = useQueryClient();
  const form = useForm<ResetValues>({
    resolver: zodResolver(resetSchema),
    defaultValues: { new_password: "", password_confirm: "" },
  });
  const { errors } = form.formState;
  const reset = useMutation({
    mutationFn: (v: ResetValues) => accountsApi.resetPassword(token ?? "", v.new_password),
    // Todas as sessões são revogadas no servidor; descarta qualquer estado de conta em memória.
    onSuccess: () => queryClient.clear(),
    onError: (error) => applyFieldErrors(error, form.setError, { new_password: "new_password" }),
  });

  if (token === undefined) return <p role="status">{t("common.loading")}</p>;
  if (token === null) return <InvalidLink />;
  if (reset.error instanceof ApiError && reset.error.code === "invalid_token") return <InvalidLink />;
  if (reset.isSuccess) {
    return (
      <div className="flex flex-col gap-4">
        <Alert tone="success">{t("reset.success")}</Alert>
        <Link href="/login" className={buttonClasses("primary")}>
          {t("login.submit")}
        </Link>
      </div>
    );
  }

  return (
    <div className="flex flex-col gap-6">
      {reset.isError ? <Alert tone="error">{errorMessage(reset.error)}</Alert> : null}
      <form noValidate className="flex flex-col gap-4" onSubmit={form.handleSubmit((v) => reset.mutate(v))}>
        <FormField
          label={t("reset.newPassword")}
          type="password"
          autoComplete="new-password"
          hint={t("auth.passwordHint")}
          error={errors.new_password?.message}
          {...form.register("new_password")}
        />
        <FormField
          label={t("auth.passwordConfirm")}
          type="password"
          autoComplete="new-password"
          error={errors.password_confirm?.message}
          {...form.register("password_confirm")}
        />
        <Button type="submit" disabled={reset.isPending}>
          {reset.isPending ? t("reset.submitting") : t("reset.submit")}
        </Button>
      </form>
    </div>
  );
}
