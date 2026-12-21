import * as React from "react";

import { cn } from "@/lib/utils";

type Tone = "info" | "success" | "error" | "warning";

const TONES: Record<Tone, string> = {
  info: "border-border",
  success: "border-accent",
  error: "border-danger",
  warning: "border-warning",
};

/** Mensagem de estado. Erros usam role="alert" (anunciados); demais, role="status". */
export function Alert({ tone = "info", className, children, ...props }: React.ComponentProps<"div"> & { tone?: Tone }) {
  return (
    <div
      role={tone === "error" ? "alert" : "status"}
      className={cn("rounded-md border-l-4 bg-surface px-4 py-3 text-sm text-foreground", TONES[tone], className)}
      {...props}
    >
      {children}
    </div>
  );
}
