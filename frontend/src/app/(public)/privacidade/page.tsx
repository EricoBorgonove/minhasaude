import type { Metadata } from "next";

import { Alert } from "@/components/ui/alert";
import { AuthShell } from "@/features/accounts/components/auth-shell";
import { t } from "@/lib/i18n";

export const metadata: Metadata = { title: t("privacy.title") };

/** Texto preliminar (21/12/2026). Pendente de revisão jurídica antes da abertura pública definitiva (ADR-012). */
const SECTIONS: { title: string; paragraphs: string[] }[] = [
  {
    title: "1. Sobre este aviso",
    paragraphs: [
      "Este aviso explica como o Minha Saúde trata seus dados pessoais, conforme a Lei Geral de Proteção de Dados (Lei nº 13.709/2018 — LGPD). O serviço é destinado somente a maiores de 18 anos.",
      "Os dados de contato do controlador e do encarregado pelo tratamento de dados serão publicados na versão final deste aviso.",
    ],
  },
  {
    title: "2. Quais dados tratamos",
    paragraphs: [
      "Dados de conta: e-mail, senha (guardada apenas como hash irreversível), data de nascimento, idioma e fuso horário.",
      "Dados de sessão: descrição resumida do dispositivo (por exemplo, navegador e sistema) e datas de início, último acesso e expiração de cada sessão.",
      "Se você escolher entrar com Google ou Apple, recebemos do provedor um identificador da conta e o e-mail. Não recebemos sua senha desses serviços.",
      "Dados de saúde: somente os que você mesmo registrar nos módulos do aplicativo.",
    ],
  },
  {
    title: "3. Para que usamos e com qual base legal",
    paragraphs: [
      "Dados de conta e de sessão são usados para criar e proteger sua conta, autenticar o acesso, permitir que você encerre sessões e enviar e-mails transacionais (confirmação de e-mail, redefinição e alteração de senha), com base na execução do contrato (art. 7º, V, da LGPD).",
      "Dados de saúde são tratados apenas com o seu consentimento específico e destacado (art. 11, I, da LGPD), para que você registre, acompanhe e organize suas próprias informações.",
      "O Minha Saúde não oferece diagnóstico, prescrição ou atendimento de emergência e não substitui a orientação de profissionais de saúde.",
    ],
  },
  {
    title: "4. Compartilhamento",
    paragraphs: [
      "Não vendemos seus dados nem os usamos para publicidade. Seus dados não são compartilhados com outros usuários.",
      "E-mails transacionais são enviados por servidor de e-mail próprio. Google e Apple só participam se você escolher entrar com eles.",
      "A equipe de suporte e administração não tem acesso ao conteúdo dos seus registros de saúde.",
    ],
  },
  {
    title: "5. Segurança e retenção",
    paragraphs: [
      "Usamos senhas com hash Argon2id, cookies de sessão protegidos, sessões que podem ser encerradas a qualquer momento e isolamento entre contas. Registros técnicos não contêm dados de saúde, senhas ou links de acesso.",
      "Cada sessão expira em até 7 dias. Os dados da conta são mantidos enquanto ela existir, respeitadas as obrigações legais.",
    ],
  },
  {
    title: "6. Seus direitos",
    paragraphs: [
      "Você pode solicitar confirmação e acesso aos dados, correção, portabilidade, eliminação e revogação do consentimento (art. 18 da LGPD). A revogação do consentimento para dados de saúde impede novos registros desse tipo.",
      "Ferramentas de exportação e de exclusão da conta serão disponibilizadas dentro do aplicativo.",
    ],
  },
];

export default function PrivacyPage() {
  return (
    <AuthShell title={t("privacy.title")}>
      <Alert tone="warning">{t("privacy.pending")}</Alert>
      <div className="flex flex-col gap-6">
        {SECTIONS.map((section) => (
          <section key={section.title} className="flex flex-col gap-2">
            <h2 className="text-lg font-semibold">{section.title}</h2>
            {section.paragraphs.map((paragraph) => (
              <p key={paragraph}>{paragraph}</p>
            ))}
          </section>
        ))}
      </div>
    </AuthShell>
  );
}
