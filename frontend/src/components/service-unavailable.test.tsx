import { render, screen } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { describe, expect, it, vi } from "vitest";

import { ServiceUnavailable } from "./service-unavailable";

describe("ServiceUnavailable", () => {
  it("explica a indisponibilidade sem detalhes técnicos", () => {
    render(<ServiceUnavailable />);
    expect(screen.getByRole("heading", { name: "Serviço temporariamente indisponível" })).toBeInTheDocument();
    expect(screen.getByRole("alert")).toBeInTheDocument();
  });

  it("permite tentar novamente pelo teclado", async () => {
    const onRetry = vi.fn();
    render(<ServiceUnavailable onRetry={onRetry} />);
    await userEvent.tab();
    expect(screen.getByRole("button", { name: "Tentar novamente" })).toHaveFocus();
    await userEvent.keyboard("{Enter}");
    expect(onRetry).toHaveBeenCalledOnce();
  });
});
