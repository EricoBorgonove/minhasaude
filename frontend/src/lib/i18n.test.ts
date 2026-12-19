import { describe, expect, it } from "vitest";

import { t } from "./i18n";

describe("i18n", () => {
  it("resolve chaves em pt-BR", () => {
    expect(t("brand.name")).toBe("Minha Saúde");
  });

  it("formata números no padrão brasileiro", async () => {
    const { formatDecimal } = await import("./i18n");
    expect(formatDecimal(1234.5)).toBe("1.234,5");
  });
});
