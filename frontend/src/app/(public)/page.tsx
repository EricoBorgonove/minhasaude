import { Card, CardContent, CardHeader } from "@/components/ui/card";
import { t } from "@/lib/i18n";
import type { MessageKey } from "@/messages/pt-BR";

const FEATURES = ["records", "history", "privacy"] as const;

export default function HomePage() {
  return (
    <div className="flex min-h-dvh flex-col">
      <header className="border-b border-border">
        <div className="mx-auto flex max-w-5xl items-center px-6 py-4">
          <span className="text-lg font-semibold tracking-tight">{t("brand.name")}</span>
        </div>
      </header>

      <main className="mx-auto flex w-full max-w-5xl flex-1 flex-col gap-12 px-6 py-12 md:py-20">
        <section aria-labelledby="hero-title" className="flex max-w-3xl flex-col gap-5">
          <div aria-hidden="true" className="h-1 w-16 rounded-full bg-gold" />
          <h1 id="hero-title" className="text-3xl font-semibold leading-tight md:text-4xl">
            {t("brand.slogan")}
          </h1>
          <p className="text-lg text-muted">{t("home.intro")}</p>
          <p className="w-fit rounded-md border border-border bg-surface px-4 py-2 text-sm font-medium">
            {t("home.status")}
          </p>
        </section>

        <section aria-labelledby="features-title" className="flex flex-col gap-6">
          <h2 id="features-title" className="text-2xl font-semibold">
            {t("home.features.title")}
          </h2>
          <ul className="grid gap-4 md:grid-cols-3">
            {FEATURES.map((feature) => (
              <li key={feature}>
                <Card className="h-full">
                  <CardHeader>
                    <h3 className="text-lg font-semibold">{t(`home.features.${feature}.title` as MessageKey)}</h3>
                  </CardHeader>
                  <CardContent>{t(`home.features.${feature}.body` as MessageKey)}</CardContent>
                </Card>
              </li>
            ))}
          </ul>
        </section>
      </main>

      <footer className="border-t border-border">
        <div className="mx-auto flex max-w-5xl flex-col gap-2 px-6 py-6 text-sm text-muted">
          <p>{t("home.disclaimer")}</p>
          <p>
            © 2026 {t("brand.name")}
          </p>
        </div>
      </footer>
    </div>
  );
}
