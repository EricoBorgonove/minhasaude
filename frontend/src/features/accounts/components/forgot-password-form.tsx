"use client";

import { zodResolver } from "@hookform/resolvers/zod";
import { useMutation } from "@tanstack/react-query";
import Link from "next/link";
import { useForm } from "react-hook-form";

import { Alert } from "@/components/ui/alert";
import { Button } from "@/components/ui/button";
import { FormField } from "@/components/ui/form-field";
import { t } from "@/lib/i18n";

import { accountsApi } from "../api";
import { applyFieldErrors, errorMessage } from "../errors";
import { forgotSchema, type ForgotValues } from "../schemas";

export function ForgotPasswordForm() {
  const form = useForm<ForgotValues>({ resolver: zodResolver(forgotSchema), defaultValues: { email: "" } });
  const forgot = useMutation({
    mutationFn: (v: ForgotValues) => accountsApi.forgotPassword(v.email),
    onError: (error) => applyFieldErrors(error, form.setError, { email: "email" }),
  });

  return (
    <div className="flex flex-col gap-6">
      {/* Resposta genérica: não revela se o e-mail tem conta. */}
      {forgot.isSuccess ? <Alert tone="success">{t("forgot.sent")}</Alert> : null}
      {forgot.isError ? <Alert tone="error">{errorMessage(forgot.error)}</Alert> : null}
      <form noValidate className="flex flex-col gap-4" onSubmit={form.handleSubmit((v) => forgot.mutate(v))}>
        <FormField
          label={t("auth.email")}
          type="email"
          autoComplete="email"
          inputMode="email"
          error={form.formState.errors.email?.message}
          {...form.register("email")}
        />
        <Button type="submit" disabled={forgot.isPending}>
          {forgot.isPending ? t("forgot.submitting") : t("forgot.submit")}
        </Button>
      </form>
      <Link href="/login" className="text-sm text-accent underline underline-offset-4">
        {t("common.backToLogin")}
      </Link>
    </div>
  );
}
