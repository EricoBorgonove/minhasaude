# PROGRESS — Minha Saúde

Baseline 19/12/2026: planejamento aprovado pelo responsável em 19/12/2026 (T00). Estados: PENDING, IN_PROGRESS, BLOCKED, IN_REVIEW, COMPLETED.

| Tarefa | Status | Commit / evidência |
|---|---|---|
| T00 | COMPLETED | Pacote de especificações aprovado em 19/12/2026 (commit c38608c) |
| T01 | IN_REVIEW | Todos os gates verdes local e na CI (run 50542028752, commit 94050e3); aguardando aceite do responsável |
| T02 | PENDING | — |
| T03 | PENDING | — |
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
- **Início:** 19/12/2026 · **Conclusão técnica:** 19/12/2026 · **Status:** IN_REVIEW (aguarda aceite humano para COMPLETED)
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
