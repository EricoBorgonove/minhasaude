import { t } from "@/lib/i18n";
import type { MessageKey } from "@/messages/pt-BR";

import {
  EMERGENCY_CONTACT_LIMIT,
  profileKeys,
  type Allergy,
  type ClinicalHistory,
  type EmergencyContact,
  type HealthCondition,
  type HeightRecord,
} from "./api";
import type { ResourceConfig } from "./components/resource-section";
import {
  allergySchema,
  clinicalSchema,
  conditionSchema,
  contactSchema,
  dateToMeasuredAt,
  formatDate,
  formatDecimal,
  heightSchema,
  measuredAtToDate,
  parseDecimal,
} from "./schemas";

const orNull = (value: string) => (value.trim() === "" ? null : value);
const label = (key: string) => t(key as MessageKey);

export const heightsResource: ResourceConfig<HeightRecord> = {
  path: "/heights",
  title: "heights.title",
  empty: "heights.empty",
  add: "heights.add",
  fields: [
    { name: "measured_on", label: "heights.measuredAt", kind: "date" },
    { name: "height_cm", label: "heights.heightCm", kind: "decimal" },
  ],
  schema: heightSchema,
  defaults: { measured_on: "", height_cm: "" },
  serverFieldMap: { measured_at: "measured_on" },
  toPayload: (v) => ({ measured_at: dateToMeasuredAt(v.measured_on), height_cm: parseDecimal(v.height_cm) }),
  toValues: (item) => ({ measured_on: measuredAtToDate(item.measured_at), height_cm: formatDecimal(item.height_cm) }),
  summary: (item) => ({
    title: `${formatDecimal(item.height_cm)} cm`,
    details: [formatDate(measuredAtToDate(item.measured_at))],
  }),
  invalidates: [[...profileKeys.profile]],
};

export const conditionsResource: ResourceConfig<HealthCondition> = {
  path: "/conditions",
  title: "conditions.title",
  empty: "conditions.empty",
  add: "conditions.add",
  fields: [
    { name: "name", label: "conditions.name", kind: "text" },
    {
      name: "status",
      label: "conditions.status",
      kind: "select",
      options: ["active", "controlled", "resolved"].map((v) => ({
        value: v,
        label: `conditions.status.${v}` as MessageKey,
      })),
    },
    { name: "onset_date", label: "conditions.onsetDate", kind: "date", optional: true },
    { name: "notes", label: "conditions.notes", kind: "textarea", optional: true },
  ],
  schema: conditionSchema,
  defaults: { name: "", status: "active", onset_date: "", notes: "" },
  toPayload: (v) => ({ name: v.name.trim(), status: v.status, onset_date: orNull(v.onset_date), notes: orNull(v.notes) }),
  toValues: (item) => ({
    name: item.name,
    status: item.status,
    onset_date: item.onset_date ?? "",
    notes: item.notes ?? "",
  }),
  summary: (item) => ({
    title: item.name,
    details: [
      label(`conditions.status.${item.status}`),
      ...(item.onset_date ? [`${t("conditions.onsetDate")}: ${formatDate(item.onset_date)}`] : []),
      ...(item.notes ? [item.notes] : []),
    ],
  }),
};

export const allergiesResource: ResourceConfig<Allergy> = {
  path: "/allergies",
  title: "allergies.title",
  empty: "allergies.empty",
  add: "allergies.add",
  notice: "allergies.disclaimer",
  fields: [
    { name: "name", label: "allergies.name", kind: "text" },
    {
      name: "severity",
      label: "allergies.severity",
      kind: "select",
      options: [
        { value: "", label: "common.notInformed" },
        ...["mild", "moderate", "severe"].map((v) => ({ value: v, label: `allergies.severity.${v}` as MessageKey })),
      ],
    },
    { name: "reaction", label: "allergies.reaction", kind: "textarea", optional: true },
  ],
  schema: allergySchema,
  defaults: { name: "", severity: "", reaction: "" },
  toPayload: (v) => ({ name: v.name.trim(), severity: orNull(v.severity), reaction: orNull(v.reaction) }),
  toValues: (item) => ({ name: item.name, severity: item.severity ?? "", reaction: item.reaction ?? "" }),
  summary: (item) => ({
    title: item.name,
    details: [
      `${t("allergies.severity")}: ${item.severity ? label(`allergies.severity.${item.severity}`) : t("common.notInformed")}`,
      ...(item.reaction ? [item.reaction] : []),
    ],
  }),
};

export const clinicalResource: ResourceConfig<ClinicalHistory> = {
  path: "/clinical-history",
  title: "clinical.title",
  empty: "clinical.empty",
  add: "clinical.add",
  fields: [
    {
      name: "kind",
      label: "clinical.kind",
      kind: "select",
      options: ["surgery", "family_history", "hospitalization", "other"].map((v) => ({
        value: v,
        label: `clinical.kind.${v}` as MessageKey,
      })),
    },
    { name: "description", label: "clinical.description", kind: "textarea" },
    { name: "event_date", label: "clinical.eventDate", kind: "date", optional: true },
  ],
  schema: clinicalSchema,
  defaults: { kind: "surgery", description: "", event_date: "" },
  toPayload: (v) => ({ kind: v.kind, description: v.description.trim(), event_date: orNull(v.event_date) }),
  toValues: (item) => ({ kind: item.kind, description: item.description, event_date: item.event_date ?? "" }),
  summary: (item) => ({
    title: label(`clinical.kind.${item.kind}`),
    details: [item.description, ...(item.event_date ? [formatDate(item.event_date)] : [])],
  }),
};

export const contactsResource: ResourceConfig<EmergencyContact> = {
  path: "/emergency-contacts",
  title: "contacts.title",
  empty: "contacts.empty",
  add: "contacts.add",
  notice: "contacts.consent",
  limit: EMERGENCY_CONTACT_LIMIT,
  fields: [
    { name: "name", label: "contacts.name", kind: "text" },
    { name: "relationship", label: "contacts.relationship", kind: "text" },
    { name: "phone", label: "contacts.phone", kind: "tel", hint: "contacts.phoneHint" },
  ],
  schema: contactSchema,
  defaults: { name: "", relationship: "", phone: "" },
  toPayload: (v) => ({ name: v.name.trim(), relationship: v.relationship.trim(), phone: v.phone.trim() }),
  toValues: (item) => ({ name: item.name, relationship: item.relationship, phone: item.phone }),
  summary: (item) => ({ title: item.name, details: [item.relationship, item.phone] }),
};
