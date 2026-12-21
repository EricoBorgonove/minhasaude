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

  it("leva ao cadastro, ao login e ao aviso de privacidade (cadastro aberto, ADR-012)", () => {
    render(<HomePage />);
    expect(screen.getByRole("link", { name: "Criar conta" })).toHaveAttribute("href", "/register");
    expect(screen.getAllByRole("link", { name: "Entrar" })[0]).toHaveAttribute("href", "/login");
    expect(screen.getByRole("link", { name: "Aviso de privacidade" })).toHaveAttribute("href", "/privacidade");
  });

  it("não exibe valores de saúde fictícios", () => {
    const { container } = render(<HomePage />);
    expect(container.textContent).not.toMatch(/\d+\s?(mg\/dL|mmHg|kg|bpm)/i);
  });
});
