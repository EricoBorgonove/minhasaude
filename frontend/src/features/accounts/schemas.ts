import { z } from "zod";

import { t } from "@/lib/i18n";

export const PASSWORD_MIN = 12;
export const PASSWORD_MAX = 128;
export const MINIMUM_AGE = 18;

const email = z.string().trim().min(1, t("common.required")).email(t("auth.emailInvalid")).max(254);
const newPassword = z.string().min(PASSWORD_MIN, t("auth.passwordTooShort")).max(PASSWORD_MAX, t("auth.passwordTooLong"));

/** Data local (AAAA-MM-DD) no fuso do navegador; o servidor revalida no fuso America/Sao_Paulo. */
export function localIsoDate(now: Date = new Date()): string {
  const pad = (n: number) => String(n).padStart(2, "0");
  return `${now.getFullYear()}-${pad(now.getMonth() + 1)}-${pad(now.getDate())}`;
}

/** Idade completa em anos entre duas datas ISO (sem fuso), como no backend. */
export function ageOn(birthDate: string, today: string): number {
  const [by, bm, bd] = birthDate.split("-").map(Number);
  const [ty, tm, td] = today.split("-").map(Number);
  return ty - by - (tm < bm || (tm === bm && td < bd) ? 1 : 0);
}

const ISO_DATE = /^\d{4}-\d{2}-\d{2}$/;

export function birthDateSchema(today: () => string = localIsoDate) {
  return z
    .string()
    .min(1, t("common.required"))
    .regex(ISO_DATE, t("register.birthDateInvalid"))
    .refine((value) => !Number.isNaN(Date.parse(`${value}T00:00:00Z`)) && value >= "1900-01-01", t("register.birthDateInvalid"))
    .refine((value) => value <= today(), t("register.birthDateFuture"))
    .refine((value) => ageOn(value, today()) >= MINIMUM_AGE, t("register.underage"));
}

export const loginSchema = z.object({
  email,
  password: z.string().min(1, t("common.required")).max(PASSWORD_MAX, t("auth.passwordTooLong")),
});
export type LoginValues = z.infer<typeof loginSchema>;

const consents = {
  birth_date: birthDateSchema(),
  privacy: z.boolean().refine((v) => v, t("register.privacyRequired")),
  health_data_consent: z.boolean().refine((v) => v, t("register.healthConsentRequired")),
};

export const registerSchema = z
  .object({ email, password: newPassword, password_confirm: z.string(), ...consents })
  .refine((v) => v.password === v.password_confirm, { path: ["password_confirm"], message: t("auth.passwordMismatch") });
export type RegisterValues = z.infer<typeof registerSchema>;

/** Conclusão de cadastro iniciado no Google/Apple: e-mail vem do provedor e não há senha. */
export const oauthRegisterSchema = z.object(consents);
export type OAuthRegisterValues = z.infer<typeof oauthRegisterSchema>;

export const forgotSchema = z.object({ email });
export type ForgotValues = z.infer<typeof forgotSchema>;

export const resetSchema = z
  .object({ new_password: newPassword, password_confirm: z.string() })
  .refine((v) => v.new_password === v.password_confirm, { path: ["password_confirm"], message: t("auth.passwordMismatch") });
export type ResetValues = z.infer<typeof resetSchema>;
