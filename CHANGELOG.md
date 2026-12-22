# Changelog

## [Não lançado]

### T03 — Perfil e histórico de saúde (21/12/2026)
- Perfil de saúde 1:1 criado sob demanda, com tipo sanguíneo opcional (nunca deduzido), altura histórica e altura atual derivada. Condições, alergias (com aviso), cirurgias e histórico familiar, e contatos de emergência (até 10). Migrations `core.0001_initial` e `profiles.0001_initial`.
- Base genérica para recursos do titular: `If-Match` obrigatório (`409 version_conflict`), `Idempotency-Key` com repetição por 24 h e purga diária, paginação por cursor `{results, next}`, rejeição de campos não permitidos e `owner_id` nunca exposto.
- Telas `/profile`, `/profile/history` e `/profile/emergency-contacts` com barra de navegação mínima. O destino padrão após o login passa a ser `/profile`.
- Contrato OpenAPI do perfil refinado a partir da implementação; ADR-013.

### T02 — Contas, autenticação e sessões (21/12/2026)
- Usuário customizado (UUID, e-mail único normalizado, Argon2id), identidades sociais, sessões revogáveis e aceites de privacidade versionados (`accounts.0001_initial`).
- Cadastro 18+ com resposta anti-enumeração, verificação de e-mail, login com bloqueio por tentativas, logout, recuperação de senha (revoga todas as sessões), lista e revogação de sessões.
- Login com Google (OIDC + PKCE) e Apple (form_post, client secret ES256), com state/nonce e vinculação só com e-mail verificado nos dois lados; provedores sem credenciais ficam indisponíveis.
- E-mails transacionais via Celery pelo Mailu; Mailpit apenas no E2E; rede `egress` só para backend e worker.
- Telas `/login`, `/register`, `/verify`, `/forgot-password`, `/reset-password`, `/settings/sessions` e aviso de privacidade preliminar.
- Contrato OpenAPI de `auth/*` refinado a partir da implementação; serviço `migrate` (automático em dev/E2E, manual em produção).
- ADR-012.

### T01 — Fundação do repositório (19/12/2026)
- Monorepo com backend Django 5.2 LTS/DRF (Python 3.13, `uv.lock`) e frontend Next.js 16/React 19/TypeScript 6 (`package-lock.json`).
- Settings `base/dev/test/prod`; produção recusa iniciar sem segredo forte, hosts e origens CSRF; `REGISTRATION_OPEN=false` por padrão.
- `GET /api/v1/health/live` e `GET /api/v1/health/ready` (503 sem detalhes internos); contrato OpenAPI refinado.
- Envelope de erro `{code,message,field_errors,request_id}`, `request_id` ponta a ponta, logs JSON sem query/corpo, `Cache-Control: no-store` e CSP na API.
- Página pública inicial, estado de indisponibilidade (Next e página estática do nginx), 404 em pt-BR, CSP com nonce em produção.
- `compose.yaml` (dev) com nginx, frontend, backend, Celery worker/beat, PostgreSQL 17 e Redis 8; somente nginx publicado em 127.0.0.1.
- `compose.prod.yaml` base (não-root, read-only, cap_drop, TLS/HSTS) sem deploy.
- Makefile de gates, `test_clean_compose_boot`, E2E Playwright + axe, CI no GitHub Actions.
- ADRs 008–011.

## 1.0.0-planning — 2026-12-19
- Baseline de engenharia, escopo e planos. Nenhuma implementação.
