import type { Metadata, Viewport } from "next";
import { headers } from "next/headers";

import { locale, t } from "@/lib/i18n";

import { Providers } from "./providers";

import "./globals.css";

export const metadata: Metadata = {
  title: { default: t("brand.name"), template: `%s · ${t("brand.name")}` },
  description: t("home.intro"),
};

export const viewport: Viewport = {
  themeColor: [
    { media: "(prefers-color-scheme: light)", color: "#F5F4EF" },
    { media: "(prefers-color-scheme: dark)", color: "#0D1C19" },
  ],
};

export default async function RootLayout({ children }: Readonly<{ children: React.ReactNode }>) {
  // Renderização dinâmica obrigatória: o nonce da CSP é aplicado por requisição (src/proxy.ts).
  await headers();
  return (
    <html lang={locale}>
      <body className="min-h-dvh antialiased">
        <Providers>{children}</Providers>
      </body>
    </html>
  );
}
