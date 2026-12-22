import { describe, expect, it } from "vitest";

import {
  clinicalSchema,
  contactSchema,
  dateToMeasuredAt,
  formatDecimal,
  heightSchema,
  measuredAtToDate,
  parseDecimal,
  pastDate,
  profileSchema,
} from "./schemas";

describe("validações do perfil (mesmas regras do servidor)", () => {
  it("aceita altura com vírgula ou ponto e só 1 casa, entre 50 e 272 cm", () => {
    expect(parseDecimal("170,5")).toBe("170.5");
    expect(parseDecimal("170.5")).toBe("170.5");
    expect(parseDecimal("170.25")).toBeNull();
    expect(parseDecimal("abc")).toBeNull();
    expect(formatDecimal("170.5")).toBe("170,5");
    const ok = (height_cm: string) => heightSchema.safeParse({ measured_on: "2020-01-01", height_cm }).success;
    expect(ok("50")).toBe(true);
    expect(ok("272,0")).toBe(true);
    expect(ok("49,9")).toBe(false);
    expect(ok("272,1")).toBe(false);
  });

  it("não aceita datas futuras e exige data da medição", () => {
    const schema = pastDate(() => "2026-12-21");
    expect(schema.safeParse("").success).toBe(true);
    expect(schema.safeParse("2026-12-21").success).toBe(true);
    expect(schema.safeParse("2026-12-22").success).toBe(false);
    expect(heightSchema.safeParse({ measured_on: "", height_cm: "170" }).success).toBe(false);
  });

  it("converte data local em instante ao meio-dia e volta para a mesma data", () => {
    expect(measuredAtToDate(dateToMeasuredAt("2024-03-05"))).toBe("2024-03-05");
  });

  it("tipo sanguíneo só entre os 8 valores ou vazio (nunca deduzido)", () => {
    const base = { display_name: "", notes: "" };
    expect(profileSchema.safeParse({ ...base, blood_type: "" }).success).toBe(true);
    expect(profileSchema.safeParse({ ...base, blood_type: "O-" }).success).toBe(true);
    expect(profileSchema.safeParse({ ...base, blood_type: "Z+" }).success).toBe(false);
  });

  it("valida telefone de contato e descrição obrigatória do histórico", () => {
    const contact = (phone: string) => contactSchema.safeParse({ name: "C", relationship: "R", phone }).success;
    expect(contact("+55 11 90000-0000")).toBe(true);
    expect(contact("1234567")).toBe(false);
    expect(contact("telefone")).toBe(false);
    expect(clinicalSchema.safeParse({ kind: "surgery", description: " ", event_date: "" }).success).toBe(false);
  });
});
