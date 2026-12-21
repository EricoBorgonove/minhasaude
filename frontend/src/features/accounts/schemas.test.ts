import { describe, expect, it } from "vitest";

import { ageOn, birthDateSchema, registerSchema, resetSchema } from "./schemas";

const base = {
  email: "pessoa@example.test",
  password: "Sintetica-Forte-2026!",
  password_confirm: "Sintetica-Forte-2026!",
  birth_date: "1990-05-17",
  privacy: true,
  health_data_consent: true,
};

describe("validação de conta (mesmas fronteiras do backend)", () => {
  it("calcula idade completa considerando mês e dia", () => {
    expect(ageOn("2008-12-19", "2026-12-19")).toBe(18);
    expect(ageOn("2008-12-20", "2026-12-19")).toBe(17);
    expect(ageOn("2009-12-20", "2026-12-19")).toBe(16);
  });

  it("rejeita menor de 18, data futura e formato inválido; aceita quem completa 18 hoje", () => {
    const schema = birthDateSchema(() => "2026-12-19");
    expect(schema.safeParse("2009-12-20").success).toBe(false);
    expect(schema.safeParse("2008-12-20").success).toBe(false);
    expect(schema.safeParse("2008-12-19").success).toBe(true);
    expect(schema.safeParse("2027-01-01").success).toBe(false);
    expect(schema.safeParse("19/12/2008").success).toBe(false);
    expect(schema.safeParse("1899-12-31").success).toBe(false);
  });

  it("exige senha com 12+ caracteres, confirmação igual e os dois aceites", () => {
    expect(registerSchema.safeParse(base).success).toBe(true);
    const short = registerSchema.safeParse({ ...base, password: "curta", password_confirm: "curta" });
    expect(short.error?.issues.map((i) => i.path[0])).toContain("password");
    const mismatch = registerSchema.safeParse({ ...base, password_confirm: "Outra-Senha-2026!" });
    expect(mismatch.error?.issues.map((i) => i.path[0])).toEqual(["password_confirm"]);
    const noConsent = registerSchema.safeParse({ ...base, privacy: false, health_data_consent: false });
    expect(noConsent.error?.issues.map((i) => i.path[0]).sort()).toEqual(["health_data_consent", "privacy"]);
  });

  it("valida a nova senha da redefinição", () => {
    expect(resetSchema.safeParse({ new_password: "Sintetica-Nova-2026!", password_confirm: "Sintetica-Nova-2026!" }).success).toBe(true);
    expect(resetSchema.safeParse({ new_password: "Sintetica-Nova-2026!", password_confirm: "x" }).success).toBe(false);
  });
});
