/** Contrato T03 (docs/api/openapi.json, tag T03). Dono sempre da sessão; nada fica no navegador. */
import { apiFetch } from "@/lib/http";

export type BloodType = "A+" | "A-" | "B+" | "B-" | "AB+" | "AB-" | "O+" | "O-";
export const BLOOD_TYPES: BloodType[] = ["A+", "A-", "B+", "B-", "AB+", "AB-", "O+", "O-"];

interface Versioned {
  id: string;
  version: number;
  created_at: string;
  updated_at: string;
}

export interface HealthProfile extends Versioned {
  display_name: string;
  birth_date: string;
  blood_type: BloodType | null;
  notes: string | null;
  current_height_cm: string | null;
}

export interface HeightRecord extends Versioned {
  measured_at: string;
  height_cm: string;
}

export type ConditionStatus = "active" | "controlled" | "resolved";
export interface HealthCondition extends Versioned {
  name: string;
  onset_date: string | null;
  status: ConditionStatus;
  notes: string | null;
}

export type AllergySeverity = "mild" | "moderate" | "severe";
export interface Allergy extends Versioned {
  name: string;
  reaction: string | null;
  severity: AllergySeverity | null;
}

export type ClinicalKind = "surgery" | "family_history" | "hospitalization" | "other";
export interface ClinicalHistory extends Versioned {
  kind: ClinicalKind;
  description: string;
  event_date: string | null;
}

export interface EmergencyContact extends Versioned {
  name: string;
  relationship: string;
  phone: string;
}

export interface Page<T> {
  results: T[];
  next: string | null;
}

export const EMERGENCY_CONTACT_LIMIT = 10;

export const ifMatch = (version: number) => ({ "If-Match": `"${version}"` });

export const profileKeys = {
  profile: ["profile"] as const,
  list: (path: string) => ["profile", "list", path] as const,
};

export const profileApi = {
  get: () => apiFetch<HealthProfile>("/profile"),
  update: (version: number, patch: Partial<Pick<HealthProfile, "display_name" | "blood_type" | "notes">>) =>
    apiFetch<HealthProfile>("/profile", { method: "PATCH", json: patch, headers: ifMatch(version) }),
};

/** CRUD genérico de um recurso do titular (alturas, condições, alergias, histórico, contatos). */
export function resourceApi<T extends Versioned>(path: string) {
  return {
    list: (cursor?: string | null) =>
      apiFetch<Page<T>>(cursor ? `${path}?${new URLSearchParams({ cursor })}` : path),
    // Idempotency-Key por envio: repetir o mesmo envio (rede instável) não duplica o registro.
    create: (payload: Record<string, unknown>, idempotencyKey: string = crypto.randomUUID()) =>
      apiFetch<T>(path, { method: "POST", json: payload, headers: { "Idempotency-Key": idempotencyKey } }),
    update: (item: T, payload: Record<string, unknown>) =>
      apiFetch<T>(`${path}/${encodeURIComponent(item.id)}`, {
        method: "PATCH",
        json: payload,
        headers: ifMatch(item.version),
      }),
    remove: (item: T) =>
      apiFetch<void>(`${path}/${encodeURIComponent(item.id)}`, { method: "DELETE", headers: ifMatch(item.version) }),
  };
}
