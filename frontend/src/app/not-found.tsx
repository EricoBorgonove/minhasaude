import Link from "next/link";

import { t } from "@/lib/i18n";

export default function NotFound() {
  return (
    <main className="mx-auto flex min-h-dvh max-w-xl flex-col items-center justify-center gap-4 px-6 text-center">
      <h1 className="text-2xl font-semibold">{t("notFound.title")}</h1>
      <Link href="/" className="font-medium text-accent underline underline-offset-4">
        {t("notFound.back")}
      </Link>
    </main>
  );
}
