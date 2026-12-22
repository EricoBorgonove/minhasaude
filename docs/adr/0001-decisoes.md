# Registro ADR — baseline proposta
| ADR | Decisão | Consequência |
|---|---|---|
| 001 | Monólito modular + frontend desacoplado | Um deploy lógico, fronteiras de domínio explícitas |
| 002 | Sessões server-side e mesmo origin | CSRF e revogação; sem JWT em storage |
| 003 | MinIO privado | Autorizar acesso por objeto e backup coordenado |
| 004 | Apenas pendências offline | Sem histórico local; opt-in, descarte explícito |
| 005 | IA/integrações adiadas | Não instalar dependências/serviços futuros |
| 006 | Cadastro público projetado, release restrito até gate | 2FA admin e backup externo adiados, risco residual formal |
| 007 | Versões exatas fixadas no setup | Auditoria de compatibilidade e lockfile |
| 008 | [Sem migrations/auth na T01](0008-usuario-customizado-sem-migrations-na-t01.md) | Usuário customizado na 1ª migration da T02 |
| 009 | [App core e health na T01](0009-app-core-e-health-na-t01.md) | Sem app vazia; T29 estende health |
| 010 | [Versões fixadas na fundação](0010-versoes-fixadas-t01.md) | TS 6.0, ESLint 9, Django 5.2 LTS, Node 24 LTS |
| 011 | [CSP com nonce e E2E em build de produção](0011-csp-e-e2e-em-build-de-producao.md) | Produção estrita; E2E isolado |
| 012 | [Contas, autenticação e sessões](0012-contas-autenticacao-e-sessoes.md) | Contrato `auth/*` refinado, OIDC Google/Apple, Mailu, rede egress, migrate |
| 013 | [Perfil, concorrência e idempotência](0013-perfil-concorrencia-e-idempotencia.md) | D1–D8, `If-Match` obrigatório, `Idempotency-Key` 24 h, cursor `{results, next}`, `OwnedResourceViewSet` |
Status: 001–007 decisões de planejamento aprovadas na revisão T00; 008–011 aceitas na T01.
