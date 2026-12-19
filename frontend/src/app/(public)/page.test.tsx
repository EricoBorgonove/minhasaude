import { render, screen } from "@testing-library/react";
import { describe, expect, it } from "vitest";

import HomePage from "./page";

describe("Página inicial pública", () => {
  it("apresenta a marca e um único título principal", () => {
    render(<HomePage />);
    expect(screen.getAllByRole("heading", { level: 1 })).toHaveLength(1);
    expect(screen.getByRole("heading", { level: 1 })).toHaveTextContent("Sua saúde. Sua evolução. Sua vida.");
    expect(screen.getAllByText("Minha Saúde").length).toBeGreaterThan(0);
  });

  it("informa que não substitui orientação profissional nem atende emergências", () => {
    render(<HomePage />);
    expect(screen.getByText(/não oferece diagnóstico, prescrição ou atendimento de emergência/i)).toBeInTheDocument();
    expect(screen.getByText(/192/)).toBeInTheDocument();
  });

  it("não oferece cadastro enquanto o lançamento público não for aprovado", () => {
    render(<HomePage />);
    expect(screen.getByText(/cadastro ainda não está disponível/i)).toBeInTheDocument();
    expect(screen.queryByRole("link", { name: /cadastr/i })).not.toBeInTheDocument();
  });

  it("não exibe valores de saúde fictícios", () => {
    const { container } = render(<HomePage />);
    expect(container.textContent).not.toMatch(/\d+\s?(mg\/dL|mmHg|kg|bpm)/i);
  });
});
