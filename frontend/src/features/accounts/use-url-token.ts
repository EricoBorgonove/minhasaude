"use client";

import { useEffect, useRef, useState } from "react";

/**
 * Lê `?token=` uma única vez e o remove do endereço (histórico, favoritos, Referer).
 * Retorna undefined enquanto não leu, null se ausente. O ref sobrevive ao duplo efeito do StrictMode.
 */
export function useUrlToken(): string | null | undefined {
  const captured = useRef<string | null | undefined>(undefined);
  const [token, setToken] = useState<string | null | undefined>(undefined);
  useEffect(() => {
    if (captured.current === undefined) {
      const url = new URL(window.location.href);
      captured.current = url.searchParams.get("token");
      if (captured.current !== null) {
        url.searchParams.delete("token");
        window.history.replaceState(window.history.state, "", `${url.pathname}${url.search}${url.hash}`);
      }
    }
    setToken(captured.current);
  }, []);
  return token;
}
