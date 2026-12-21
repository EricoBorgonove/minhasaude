"use client";

import { zodResolver } from "@hookform/resolvers/zod";
import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import Link from "next/link";
import { useRouter, useSearchParams } from "next/navigation";
import { useForm, type FieldValues, type UseFormReturn } from "react-hook-form";

import { Alert } from "@/components/ui/alert";
import { Button } from "@/components/ui/button";
import { CheckboxField, FormField } from "@/components/ui/form-field";
import { t } from "@/lib/i18n";

import { accountKeys, accountsApi, type ProvidersResponse } from "../api";
import { applyFieldErrors, errorMessage } from "../errors";
import {
  oauthRegisterSchema,
  registerSchema,
  type OAuthRegisterValues,
  type RegisterValues,
} from "../schemas";
import { ProviderButtons } from "./provider-buttons";

const PROVIDER_NAMES = { google: "Google", apple: "Apple" } as const;

export function RegisterForm() {
  const params = useSearchParams();
  const providers = useQuery({ queryKey: accountKeys.providers, queryFn: accountsApi.providers, staleTime: 5 * 60_000 });

  if (providers.isPending) return <p role="status">{t("common.loading")}</p>;
  if (providers.isError) return <Alert tone="error">{errorMessage(providers.error)}</Alert>;
  if (!providers.data.registration_open) return <Alert tone="warning">{t("register.closed")}</Alert>;
  return params.get("oauth") ? <OAuthRegister config={providers.data} /> : <PasswordRegister config={providers.data} />;
}

function ConsentFields<T extends FieldValues>({ form }: { form: UseFormReturn<T> }) {
  // Os dois formulários compartilham os campos birth_date, privacy e health_data_consent.
  const f = form as unknown as UseFormReturn<OAuthRegisterValues>;
  const { errors } = f.formState;
  return (
    <>
      <FormField
        label={t("register.birthDate")}
        type="date"
        autoComplete="bday"
        hint={t("register.birthDateHint")}
        error={errors.birth_date?.message}
        {...f.register("birth_date")}
      />
      <CheckboxField
        label={
          <>
            {t("register.privacy")}{" "}
            <Link href="/privacidade" target="_blank" className="text-accent underline underline-offset-4">
              {t("register.privacyLink")}
            </Link>
          </>
        }
        error={errors.privacy?.message}
        {...f.register("privacy")}
      />
      <CheckboxField
        label={t("register.healthConsent")}
        error={errors.health_data_consent?.message}
        {...f.register("health_data_consent")}
      />
    </>
  );
}

const CONSENT_DEFAULTS = { birth_date: "", privacy: false, health_data_consent: false };
const CONSENT_FIELD_MAP = {
  birth_date: "birth_date",
  privacy_version: "privacy",
  health_data_consent: "health_data_consent",
} as const;

function PasswordRegister({ config }: { config: ProvidersResponse }) {
  const form = useForm<RegisterValues>({
    resolver: zodResolver(registerSchema),
    defaultValues: { email: "", password: "", password_confirm: "", ...CONSENT_DEFAULTS },
  });
  const { errors } = form.formState;
  const register = useMutation({
    mutationFn: (v: RegisterValues) =>
      accountsApi.register({
        email: v.email,
        password: v.password,
        birth_date: v.birth_date,
        privacy_version: config.privacy_version,
        health_data_consent: v.health_data_consent,
      }),
    onError: (error) =>
      applyFieldErrors(error, form.setError, { ...CONSENT_FIELD_MAP, email: "email", password: "password" }),
  });

  if (register.isSuccess) {
    return (
      <div className="flex flex-col gap-4">
        <Alert tone="success">
          <p className="font-semibold">{t("register.sentTitle")}</p>
          <p className="mt-1">{t("register.sentBody")}</p>
        </Alert>
        <Link href="/login" className="text-accent underline underline-offset-4">
          {t("common.backToLogin")}
        </Link>
      </div>
    );
  }

  return (
    <div className="flex flex-col gap-6">
      {register.isError ? <Alert tone="error">{errorMessage(register.error)}</Alert> : null}
      <form noValidate className="flex flex-col gap-4" onSubmit={form.handleSubmit((v) => register.mutate(v))}>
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
          autoComplete="new-password"
          hint={t("auth.passwordHint")}
          error={errors.password?.message}
          {...form.register("password")}
        />
        <FormField
          label={t("auth.passwordConfirm")}
          type="password"
          autoComplete="new-password"
          error={errors.password_confirm?.message}
          {...form.register("password_confirm")}
        />
        <ConsentFields form={form} />
        <Button type="submit" disabled={register.isPending}>
          {register.isPending ? t("register.submitting") : t("register.submit")}
        </Button>
      </form>
      <ProviderButtons />
      <p className="text-sm text-muted">
        {t("register.hasAccount")}{" "}
        <Link href="/login" className="text-accent underline underline-offset-4">
          {t("register.login")}
        </Link>
      </p>
    </div>
  );
}

function OAuthRegister({ config }: { config: ProvidersResponse }) {
  const router = useRouter();
  const queryClient = useQueryClient();
  const pending = useQuery({ queryKey: accountKeys.oauthPending, queryFn: accountsApi.oauthPending, retry: false });
  const form = useForm<OAuthRegisterValues>({ resolver: zodResolver(oauthRegisterSchema), defaultValues: CONSENT_DEFAULTS });
  const complete = useMutation({
    mutationFn: (v: OAuthRegisterValues) =>
      accountsApi.register({
        birth_date: v.birth_date,
        privacy_version: config.privacy_version,
        health_data_consent: v.health_data_consent,
      }),
    onSuccess: async () => {
      await queryClient.invalidateQueries({ queryKey: accountKeys.me });
      router.replace("/settings/sessions");
    },
    onError: (error) => applyFieldErrors(error, form.setError, CONSENT_FIELD_MAP),
  });

  if (pending.isPending) return <p role="status">{t("common.loading")}</p>;
  if (pending.isError) {
    return (
      <div className="flex flex-col gap-4">
        <Alert tone="warning">{t("register.oauthExpired")}</Alert>
        <Link href="/login" className="text-accent underline underline-offset-4">
          {t("common.backToLogin")}
        </Link>
      </div>
    );
  }

  return (
    <div className="flex flex-col gap-6">
      <p className="text-muted">
        {t("register.oauthSubtitle").replace("{provider}", PROVIDER_NAMES[pending.data.provider])}
      </p>
      {complete.isError ? <Alert tone="error">{errorMessage(complete.error)}</Alert> : null}
      <form noValidate className="flex flex-col gap-4" onSubmit={form.handleSubmit((v) => complete.mutate(v))}>
        <FormField label={t("auth.email")} type="email" value={pending.data.email} readOnly />
        <ConsentFields form={form} />
        <Button type="submit" disabled={complete.isPending}>
          {complete.isPending ? t("register.submitting") : t("register.submit")}
        </Button>
      </form>
    </div>
  );
}
