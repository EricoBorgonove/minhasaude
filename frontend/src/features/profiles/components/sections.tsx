"use client";

// As configurações contêm funções (schema, summary, toPayload) e não podem cruzar a fronteira
// Server → Client Component; por isso as páginas usam estes componentes já ligados à configuração.
import {
  allergiesResource,
  clinicalResource,
  conditionsResource,
  contactsResource,
  heightsResource,
} from "../resources";
import { ResourceSection } from "./resource-section";

export const HeightsSection = () => <ResourceSection config={heightsResource} />;
export const ConditionsSection = () => <ResourceSection config={conditionsResource} />;
export const AllergiesSection = () => <ResourceSection config={allergiesResource} />;
export const ClinicalHistorySection = () => <ResourceSection config={clinicalResource} />;
export const EmergencyContactsSection = () => <ResourceSection config={contactsResource} />;
