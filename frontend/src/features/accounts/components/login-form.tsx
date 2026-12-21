"use client";

import { zodResolver } from "@hookform/resolvers/zod";
import { useMutation, useQueryClient } from "@tanstack/react-query";
import Link from "next/link";
import { useRouter, useSearchParams } from "next/navigation";
import { useForm } from "react-hook-form";

import { Alert } from "@/components/ui/alert";
import { Button } from "@/components/ui/button";
import { FormField } from "@/components/ui/form-field";
import { t } from "@/lib/i18n";

import { accountKeys, accountsApi, safeNextPath } from "../api";
import { applyFieldErrors, errorMessage, oauthErrorMessage } from "../errors";
import { loginSchema, type LoginValues } from "../schemas";
import { ProviderButtons } from "./provider-buttons";

export function LoginForm() {
  const router = useRouter();
  const params = useSearchParams();
  const queryClient = useQueryClient();
  const next = safeNextPath(params.get("next"));
  const oauthError = oauthErrorMessage(params.get("oauth_error"));
  const form = useForm<LoginValues>({ resolver: zodResolver(loginSchema), defaultValues: { email: "", password: "" } });
  const { errors } = form.formState;

  const login = useMutation({
    mutationFn: (values: LoginValues) => accountsApi.login(values.email, values.password),
    onSuccess: (me) => {
      queryClient.setQueryData(accountKeys.me, me);
      router.replace(next);
    },
    onError: (error) => applyFieldErrors(error, form.setError, { email: "email", password: "password" }),
  });

  return (
    <div className="flex flex-col gap-6">
      {oauthError ? <Alert tone="error">{oauthError}</Alert> : null}
      {login.isError ? <Alert tone="error">{errorMessage(login.error)}</Alert> : null}
      <form noValidate className="flex flex-col gap-4" onSubmit={form.handleSubmit((values) => login.mutate(values))}>
        <FormField
          label={t("auth.email")}
          type="email"
          autoComplete="email"
          inputMode="email"
          error={errors.email?.message}
          {...form.register("email")}
        />
        <FormField
          label={t("auth.password")}
          type="password"
          autoComplete="current-password"
          error={errors.password?.message}
          {...form.register("password")}
        />
        <Button type="submit" disabled={login.isPending}>
          {login.isPending ? t("login.submitting") : t("login.submit")}
        </Button>
      </form>
      <Link href="/forgot-password" className="text-sm text-accent underline underline-offset-4">
        {t("login.forgot")}
      </Link>
      <ProviderButtons next={next} />
      <p className="text-sm text-muted">
        {t("login.noAccount")}{" "}
        <Link href="/register" className="text-accent underline underline-offset-4">
          {t("login.register")}
        </Link>
      </p>
    </div>
  );
}
