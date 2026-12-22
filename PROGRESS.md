# PROGRESS — Minha Saúde

Baseline 19/12/2026: planejamento aprovado pelo responsável em 19/12/2026 (T00). Estados: PENDING, IN_PROGRESS, BLOCKED, IN_REVIEW, COMPLETED.

| Tarefa | Status | Commit / evidência |
|---|---|---|
| T00 | COMPLETED | Pacote de especificações aprovado em 19/12/2026 (commit c38608c) |
| T01 | COMPLETED | Aceita pelo responsável em 21/12/2026; CI run 50542028752 (commit 94050e3) |
| T02 | COMPLETED | Aceita pelo responsável em 21/12/2026; CI run 50951021115 (commit f8a8d1f) |
| T03 | IN_REVIEW | Conclusão técnica 21/12/2026; CI run 50956989130 (commit 2873396); aguardando aceite |
| T04 | PENDING | — |
| T09 | PENDING | — |
| T05 | PENDING | — |
| T06 | PENDING | — |
| T07 | PENDING | — |
| T08 | PENDING | — |
| T10 | PENDING | — |
| T11 | PENDING | — |
| T12 | PENDING | — |
| T13 | PENDING | — |
| T14 | PENDING | — |
| T15 | PENDING | — |
| T16 | PENDING | — |
| T17 | PENDING | — |
| T18 | PENDING | — |
| T19 | PENDING | — |
| T20 | PENDING | — |
| T21 | PENDING | — |
| T22 | PENDING | — |
| T23 | PENDING | — |
| T24 | PENDING | — |
| T25 | PENDING | — |
| T26 | PENDING | — |
| T27 | PENDING | — |
| T28 | PENDING | — |
| T29 | PENDING | — |
| T30 | PENDING | — |

## Registro por execução
Data, tarefa, arquivos, comandos e resultados reais, migrations, segurança, commit, bloqueios, próximo passo. Não preencher com resultados inventados.

### T01 — Fundação do repositório
- **Início:** 19/12/2026 · **Conclusão técnica:** 19/12/2026 · **Aceite:** 21/12/2026 · **Status:** COMPLETED
- **Bloqueio resolvido:** disco do host cheio derrubou o Docker Desktop. O responsável liberou espaço; foram removidos só a imagem `uv` e o cache de build (cerca de 12 GB).
- **Arquivos criados:** `backend/` (Django 5.2 LTS, `apps/core`, `config/settings/{base,dev,test,prod}.py`, `config/celery.py`, `pyproject.toml`, `uv.lock`, Dockerfile), `frontend/` (Next.js 16, página pública, indisponibilidade, `proxy.ts`/CSP, `lib/http.ts`, `lib/i18n.ts`, e2e, Dockerfile, `package-lock.json`), `compose.yaml`, `compose.e2e.yaml`, `compose.prod.yaml`, `infrastructure/nginx/*`, `infrastructure/scripts/test_clean_compose_boot.sh`, `Makefile`, `.github/workflows/ci.yml`, `.env.example`, `.editorconfig`, ADRs 008–011.
- **Arquivos modificados:** `docs/api/openapi.json` (health), `docs/adr/0001-decisoes.md`, `docs/requirements/07-rastreabilidade.md`, `README.md`, `BACKLOG.md`, `CHANGELOG.md`, `.gitignore`.
- **Migrations:** nenhuma (ADR-008). `makemigrations --check --dry-run` sem alterações.
- **Endpoints:** `GET /api/v1/health/live` (200), `GET /api/v1/health/ready` (200/503).
- **Testes, com resultados reais:**
  - Fase vermelha: 16 falhas por funcionalidade ausente antes da implementação do backend; 6 arquivos Vitest falhando por módulos inexistentes.
  - `make test-backend`: 42 passed; cobertura total 85% (prod/wsgi exercitados por subprocesso e smoke).
  - `make test-frontend`: 20 passed. `make lint`: Ruff, ESLint (0 avisos) e tsc sem erros.
  - `make test-e2e`: 18 passed (3 viewports, axe WCAG 2.2 AA claro/escuro, CSP, 404 por teclado, health pela borda).
  - `make test-compose-boot`: PASSOU (stack limpa, ready 200 → postgres parado 503 com live 200 → 200; só nginx em 127.0.0.1).
  - `make test-security`: pip-audit "No known vulnerabilities found", npm audit "found 0 vulnerabilities", gitleaks "no leaks found".
  - Smoke de `compose.prod.yaml` (isolado, TLS autoassinado, credenciais descartáveis): 301 HTTP→HTTPS, HSTS, health 200, schema/healthz 404, `DEBUG=False`, `REGISTRATION_OPEN=False`, backend uid 10001.
  - `make test-load` e `make restore-test`: falham de propósito (T29).
  - CI GitHub Actions: run 50542028752 (commit 94050e3), 4/4 jobs com sucesso.
- **Critérios de aceitação:** AC-01.1, AC-01.2, AC-01.3 e AC-01.4 atendidos (evidências em `docs/requirements/07-rastreabilidade.md`).
- **Problemas encontrados e corrigidos:**
  - Validador de `DJANGO_SECRET_KEY` aceitava chave de baixa entropia; corrigido com teste de regressão.
  - CSP de dev bloqueava o overlay do Next (38 violações); ver ADR-011.
  - Timeouts do axe com três workers numa VM de 4 GiB; resolvido com `workers=1`.
  - Frontend de dev unhealthy no Linux da CI por permissão do bind mount; resolvido executando com o uid do host.
- **Limitações:** heartbeat do `celery_beat`, TLS real, deploy, backup, observabilidade e carga ficam para a T29. MinIO fica para a T09, depois de verificar a distribuição oficial. A VPS de destino ainda não foi informada (não é o host `vss`).
- **Decisões arquiteturais:** ADR-008, ADR-009, ADR-010, ADR-011.
- **Commits:** c38608c, d9f4f7f, 2da8a11, 7ab0cd7, e84543d, 6ca6e80, 16d28d1, 2d68fd5, 8efff70, 0a7d9e2, 1d7128e, 407cc66, e94d251, e5de279, 0604dae, 94050e3.
- **Próxima tarefa:** T02 — Contas, autenticação e sessões.

### T02 — Contas, autenticação e sessões
- **Início:** 21/12/2026 · **Conclusão técnica:** 21/12/2026 · **Aceite:** 21/12/2026 · **Status:** COMPLETED
- **Decisões do responsável (21/12/2026):** login por e-mail/senha, Google e Apple (d1); envio pelo Mailu `naoresponda@borgonove.com` (d3); cadastro aberto (d4); rede de saída (d6). Registradas no ADR-012.
- **Arquivos criados:**
  - Backend: `backend/apps/accounts/` (models, migration `0001_initial`, authentication, sessions, middleware, device, validators, tokens, emails, tasks, throttles, oauth, services, serializers, views, urls, schema, testes), `apps/core/{models,ownership,permissions,serializers}.py`, `config/urls_api.py`.
  - Frontend: `src/features/accounts/` (api, schemas, erros, componentes, testes), `src/components/ui/{button,alert,form-field}.tsx`, `src/app/providers.tsx`, rotas `/login`, `/register`, `/verify`, `/forgot-password`, `/reset-password`, `/settings/sessions`, `/privacidade`, `e2e/accounts.spec.ts`, `e2e/support/mailpit.ts`.
  - Infra/docs: `infrastructure/scripts/refine_openapi.py`, `docs/adr/0012-contas-autenticacao-e-sessoes.md`.
- **Arquivos modificados:** settings `base/test/prod`, `config/urls.py`, `pyproject.toml`/`uv.lock`, `package.json`/`package-lock.json`, `lib/http.ts` (CSRF automático), home, mensagens pt-BR, `compose.yaml`/`compose.e2e.yaml`/`compose.prod.yaml`, `.env.example`, `docs/api/openapi.json`, `docs/database/02-dicionario.md`, `docs/requirements/07-rastreabilidade.md`, `README.md`.
- **Migrations:** `accounts.0001_initial` (user, social_identity, user_session, privacy_acceptance). Ela é aplicada em banco vazio pelo serviço `migrate`. `makemigrations --check`: "No changes detected".
- **Endpoints:** `GET auth/providers`, `POST auth/register`, `POST auth/verify-email`, `POST auth/verify-email/resend`, `POST auth/login`, `POST auth/logout`, `POST auth/password/forgot`, `POST auth/password/reset`, `GET auth/oauth/{provider}/start`, `GET|POST auth/oauth/{provider}/callback`, `GET auth/oauth/pending`, `GET auth/me`, `GET auth/sessions`, `POST auth/sessions/{id}/revoke`.
- **Testes, com resultados reais:**
  - Fase vermelha: com OAuth ignorado, "27 failed, 43 passed, 32 errors"; `test_oauth.py` não coletava (módulo inexistente).
  - `make test-backend`: 118 passed; cobertura total 94%; contrato OpenAPI conferido.
  - `make test-frontend`: 49 passed. `make lint`: Ruff, ESLint (0 avisos) e tsc sem erros.
  - `make test-e2e`: 27 passed (3 viewports). Inclui fluxo completo com Mailpit: cadastro, verificação, duas sessões, revogação, logout, redefinição e novo login. Também axe WCAG 2.2 AA claro/escuro em 4 telas de conta.
  - `make test-compose-boot`: PASSOU. `make test-security`: pip-audit sem vulnerabilidades, npm audit 0, gitleaks "no leaks found".
  - CI GitHub Actions: run 50951021115 (commit f8a8d1f), 4/4 jobs com sucesso.
- **Critérios de aceitação:** AC-02.1 a AC-02.4 e o teste focal `test_account_boundaries` atendidos (evidências na matriz de rastreabilidade).
- **Problemas encontrados e corrigidos:**
  - Nenhuma etapa aplicava migrations (o T01 não tinha modelos), e o cadastro no E2E dava 500. Corrigido com o serviço `migrate`.
  - Corrida entre o logout e o redirecionamento de sessão perdida. Corrigido, com teste de regressão.
  - Timeouts do E2E com a stack de dev rodando em paralelo na VM de cerca de 4 GiB. A stack de dev foi parada (volumes preservados) e as esperas de passos lentos do servidor foram ampliadas (hash Argon2id).
- **Limitações e pendências do responsável:**
  - `SMTP_PASSWORD` deve ser preenchido só no `.env` local ou do servidor. Desta máquina, `mail.borgonove.com` não respondeu nas portas 25/465/587/993, por isso o envio real pelo Mailu não foi verificado.
  - Credenciais Google/Apple não configuradas: os botões não aparecem. O fluxo foi validado só com um IdP sintético nos testes.
  - O aviso de privacidade é preliminar e depende de revisão jurídica.
  - O deploy em produção depende da VPS e dos gates.
- **Decisões arquiteturais:** ADR-012.
- **Commits:** e157f4c, 7bdfb55, 1bccb33, 50fa9d5, af148dc, 0893da1, 0c20f25, f7b21ef, 0885828, 56cf74d, 5da8be7, ef8f55f, 0e7b6d0, 1536df6, 2dd8912, f8a8d1f.
- **Próxima tarefa (após aceite):** T03 — Perfil e histórico de saúde.

### T03 — Perfil e histórico de saúde
- **Início:** 21/12/2026 · **Conclusão técnica:** 21/12/2026 · **Status:** IN_REVIEW (aguardando aceite)
- **Decisões do responsável (21/12/2026, "Autorizado, pode iniciar a T03 com D1 a D8"):**
  - D1: sem peso; altura histórica.
  - D2: tipos de histórico clínico.
  - D3: enums de condição e alergia, com aviso.
  - D4: `If-Match` obrigatório.
  - D5: `Idempotency-Key` genérico com 24 h.
  - D6: sem `owner_id` na API.
  - D7: barra mínima e destino `/profile`.
  - D8: até 10 contatos, telefone validado e aviso de consentimento.
  - Todas registradas no ADR-013.
- **Arquivos criados:**
  - Backend: `apps/profiles/` (models, migration `0001_initial`, selectors, services, serializers, views, urls, testes); `apps/core/{concurrency,idempotency,pagination,resources,tasks,testing}.py`; migration `core.0001_initial`; `backend/conftest.py` (fixtures `owner`/`intruder`).
  - Frontend: `src/features/profiles/` (api, schemas, resources, componentes, testes); `src/components/app/{app-shell,require-verified}.tsx`; `src/features/accounts/logout.ts` e `components/unverified-notice.tsx`; rotas `(app)/profile`, `(app)/profile/history`, `(app)/profile/emergency-contacts`; `e2e/profiles.spec.ts`; `e2e/support/accounts.ts`.
  - Infra/docs: `.gitleaksignore` e `docs/adr/0013-perfil-concorrencia-e-idempotencia.md`.
- **Arquivos modificados:**
  - Backend: `core/{models,serializers}.py`; settings `base` (app, beat de purga, `THROTTLE_RATE_LOGIN`); `config/urls_api.py`; `accounts/oauth.py` (destino `/profile`).
  - Frontend: `form-field.tsx` (select/textarea), mensagens pt-BR, telas de conta (destino `/profile`); `/settings/sessions` movida para o grupo `(app)`.
  - Infra: `compose.e2e.yaml`; `pyproject.toml` (per-file-ignores).
  - Docs: `docs/api/openapi.json`, dicionário, rastreabilidade, README.
- **Migrations:** `core.0001_initial` (idempotency_record) e `profiles.0001_initial` (health_profile, height_record, health_condition, allergy, clinical_history, emergency_contact), com checks de tipo sanguíneo e faixa de altura. São novas e não alteram migrations aplicadas. `makemigrations --check`: "No changes detected".
- **Endpoints:** `GET|PATCH /profile`. CRUD (`GET` lista e `POST`; `GET|PATCH|DELETE /{id}`) de `/heights`, `/conditions`, `/allergies`, `/clinical-history` e `/emergency-contacts`.
- **Testes, com resultados reais:**
  - Fase vermelha: "76 failed, 136 passed, 2 errors" (modelos e rotas inexistentes).
  - `make test-backend`: 238 passed; cobertura total 95%; contrato OpenAPI conferido.
  - `make test-frontend`: 67 passed. `make lint`: Ruff, ESLint e tsc sem erros.
  - `make test-e2e`, 33 passed (3 viewports): fluxo de perfil com tipo sanguíneo, duas alturas (a atual é a medição mais recente), condição criada e editada, alergia com aviso, cirurgia excluída com confirmação e contato com aviso de consentimento; axe WCAG 2.2 AA claro/escuro nas 3 telas; sem rolagem horizontal e sem erros de página.
  - `make test-compose-boot`: PASSOU. `make test-security`: pip-audit sem vulnerabilidades, npm audit 0, gitleaks "no leaks found".
  - CI GitHub Actions: run 50956989130 (commit 2873396), 4/4 jobs com sucesso.
- **Critérios de aceitação:** AC-03.1 a AC-03.4, mais o isolamento A/B em todas as rotas, atendidos (evidências na matriz de rastreabilidade).
- **Problemas encontrados e corrigidos:**
  - As páginas passavam configurações com funções de Server para Client Components. Isso quebrava o build de produção e só apareceu no E2E. Corrigido com componentes cliente por seção.
  - O formulário de inclusão era limpo só após a atualização da lista e apagava o que o titular já digitava no registro seguinte. Agora é limpo logo após o sucesso.
  - Gitleaks deu falso positivo num marcador sintético de teste (variável `secret`). A variável foi renomeada e a ocorrência específica entrou no `.gitleaksignore`, sem reescrever o histórico.
  - No E2E, todos os navegadores saem do mesmo IP. Para não esbarrar no limite de 10 logins/min, `THROTTLE_RATE_LOGIN` foi ajustado só no `compose.e2e.yaml`.
- **Limitações:**
  - Os caminhos de corrida de `ensure_profile` e da idempotência (`IntegrityError`) não têm cobertura de teste.
  - A barra de navegação é provisória (a T04 traz o shell completo).
  - O peso fica para a T05.
- **Decisões arquiteturais:** ADR-013.
- **Commits:** c9787be, e8b9895, 1db5e90, 1157832, 6d31b17, 2d6b145, 74106e5, 87ad913, 1b5c6b2, a10c907, 8204c10, f7e7544, 17cef2b, 0c00ba9, 041959a, 48cb967, 0aa2899, 2873396.
- **Próxima tarefa (após aceite):** T04 — Design system, navegação e dashboard.
