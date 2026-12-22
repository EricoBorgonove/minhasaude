import { z } from "zod";

import { localIsoDate } from "@/features/accounts/schemas";
import { t } from "@/lib/i18n";

import { BLOOD_TYPES } from "./api";

export const NAME_MAX = 255;
export const NOTES_MAX = 10_000;
export const HEIGHT_MIN = 50;
export const HEIGHT_MAX = 272;

const ISO_DATE = /^\d{4}-\d{2}-\d{2}$/;
const required = (max = NAME_MAX) => z.string().trim().min(1, t("common.required")).max(max, t("common.tooLong"));
const optionalText = (max = NOTES_MAX) => z.string().max(max, t("common.tooLong"));

/** Data opcional (""), sem futuro; o servidor confere também o nascimento. */
export function pastDate(today: () => string = localIsoDate, { optional = true } = {}) {
  return z
    .string()
    .refine((v) => (optional && v === "") || ISO_DATE.test(v), optional ? t("register.birthDateInvalid") : t("common.required"))
    .refine((v) => v === "" || v <= today(), t("common.dateFuture"));
}

/** "170,5" ou "170.5" → "170.5"; null se inválido. */
export function parseDecimal(value: string): string | null {
  const normalized = value.trim().replace(",", ".");
  return /^\d{1,3}(\.\d)?$/.test(normalized) ? normalized : null;
}

/** "170.5" → "170,5". */
export function formatDecimal(value: string): string {
  return value.replace(".", ",");
}

/** Data local (AAAA-MM-DD) → instante ISO ao meio-dia local, evitando troca de dia por fuso. */
export function dateToMeasuredAt(date: string): string {
  return new Date(`${date}T12:00:00`).toISOString();
}

export function measuredAtToDate(iso: string): string {
  return localIsoDate(new Date(iso));
}

export function formatDate(isoDate: string): string {
  const [y, m, d] = isoDate.split("-");
  return `${d}/${m}/${y}`;
}

const phoneDigits = (v: string) => v.replace(/\D/g, "").length;

export const profileSchema = z.object({
  display_name: optionalText(NAME_MAX),
  blood_type: z.union([z.literal(""), z.enum(BLOOD_TYPES as [string, ...string[]])]),
  notes: optionalText(),
});
export type ProfileValues = z.infer<typeof profileSchema>;

export const heightSchema = z.object({
  measured_on: pastDate(localIsoDate, { optional: false }),
  height_cm: z
    .string()
    .refine((v) => parseDecimal(v) !== null, t("common.decimalInvalid"))
    .refine((v) => {
      const n = Number(parseDecimal(v));
      return n >= HEIGHT_MIN && n <= HEIGHT_MAX;
    }, t("heights.range")),
});

export const conditionSchema = z.object({
  name: required(),
  onset_date: pastDate(),
  status: z.enum(["active", "controlled", "resolved"]),
  notes: optionalText(),
});

export const allergySchema = z.object({
  name: required(),
  reaction: optionalText(),
  severity: z.enum(["", "mild", "moderate", "severe"]),
});

export const clinicalSchema = z.object({
  kind: z.enum(["surgery", "family_history", "hospitalization", "other"]),
  description: required(NOTES_MAX),
  event_date: pastDate(),
});

export const contactSchema = z.object({
  name: required(),
  relationship: required(100),
  phone: z
    .string()
    .trim()
    .refine((v) => /^\+?[\d\s().-]+$/.test(v) && phoneDigits(v) >= 8 && phoneDigits(v) <= 15, t("contacts.phoneInvalid")),
});
