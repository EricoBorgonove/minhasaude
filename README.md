# Minha Saúde

Plataforma de gerenciamento pessoal de saúde para adultos (web responsiva e PWA), com especificação V1.0 do Professor Érico Borgonove. A construção segue o [BACKLOG.md](BACKLOG.md), uma tarefa por vez, e o estado real de cada tarefa fica em [PROGRESS.md](PROGRESS.md).

> O Minha Saúde não oferece diagnóstico, prescrição ou atendimento de emergência. O código mantém o cadastro fechado por padrão (`REGISTRATION_OPEN=false`). O `.env.example` o abre por decisão do responsável (ADR-012), mas a abertura pública em produção ainda depende dos gates de segurança e da revisão jurídica do aviso de privacidade.

## Stack

| Camada | Tecnologia |
|---|---|
| Backend | Python 3.13, Django 5.2 LTS, Django REST Framework, Celery (monólito modular em `backend/apps/<domínio>`) |
| Frontend | Next.js 16 (App Router), React 19, TypeScript 6, Tailwind CSS 4, shadcn/ui |
| Dados | PostgreSQL 17 (fonte única), Redis 8 (fila/cache, sem dados clínicos) |
| Borda | nginx no mesmo origin: `/` vai para o frontend, `/api/v1/` para o backend |
| Infra | Docker Compose (`compose.yaml` dev, `compose.prod.yaml` base de produção), GitHub Actions |

As versões e os motivos de cada escolha estão em [docs/adr/0010-versoes-fixadas-t01.md](docs/adr/0010-versoes-fixadas-t01.md).

## Desenvolvimento local

Pré-requisitos: Docker com Compose v2 e `make`. Python e Node locais não são necessários, porque tudo roda em contêineres com versões fixadas.

```bash
make up          # cria .env a partir de .env.example (valores fictícios) e sobe a stack
open http://localhost:8080
make down        # para a stack (preserva volumes)
make help        # lista todos os alvos
```

Somente o nginx publica porta, e apenas em `127.0.0.1:8080`. PostgreSQL, Redis e os serviços internos ficam em redes Docker internas. A interface Swagger do contrato existe só em desenvolvimento: `http://localhost:8080/api/v1/schema/swagger/`.

As migrations são aplicadas pelo serviço `migrate`, que roda uma vez antes do backend e do worker. Em produção o serviço só roda manualmente, depois do backup (`--profile migrate`, ver ADR-012).

### Contas: e-mail e login social

- **E-mail transacional (Mailu):** preencha `SMTP_PASSWORD` somente no seu `.env` local ou no do servidor. Nunca o coloque no repositório nem no chat. Sem `SMTP_HOST`, nenhum e-mail é enviado. Os testes usam caixa em memória e o E2E usa o Mailpit, que não existe em dev nem em produção.
- **Google e Apple:** só aparecem quando há credenciais (`GOOGLE_CLIENT_ID`/`GOOGLE_CLIENT_SECRET`; `APPLE_CLIENT_ID`/`APPLE_TEAM_ID`/`APPLE_KEY_ID`/`APPLE_PRIVATE_KEY`). Registre nos consoles a URI de retorno `{PUBLIC_BASE_URL}/api/v1/auth/oauth/google/callback` (ou `/apple/callback`).
- Telas: `/register`, `/verify`, `/login`, `/forgot-password`, `/reset-password`, `/settings/sessions` e `/privacidade` (aviso preliminar).

### Perfil de saúde (T03)

- Telas autenticadas (conta verificada): `/profile` (dados básicos e altura histórica), `/profile/history` (condições, alergias, cirurgias e histórico familiar) e `/profile/emergency-contacts`. Após o login, o destino padrão é `/profile`.
- API: `GET/PATCH /api/v1/profile` e CRUD de `heights`, `conditions`, `allergies`, `clinical-history` e `emergency-contacts`. Alterações e exclusões exigem `If-Match` com a `version` atual. Criações aceitam `Idempotency-Key` (UUID). As listas usam cursor `{results, next}` (ADR-013).

Use apenas dados sintéticos. O comando `docker compose exec backend python manage.py seed_dev` se recusa a rodar fora de `DEBUG`.

## Gates de qualidade

| Alvo | O que verifica |
|---|---|
| `make lint` | Ruff (lint e formato), ESLint, `tsc --noEmit` |
| `make test-backend` | `makemigrations --check`, Pytest com PostgreSQL real, cobertura e teste de contrato OpenAPI |
| `make test-frontend` | Vitest (unitários e componentes) |
| `make test-e2e` | Playwright + axe (WCAG 2.2 AA) em 360/768/1440 px contra build de produção, em projeto isolado |
| `make test-compose-boot` | Stack limpa: ready 200, PostgreSQL parado dá 503 com live ainda 200, portas internas fechadas |
| `make test-security` | pip-audit, npm audit e gitleaks no histórico Git |
| `make check` | Todos os gates acima |
| `make test-load`, `make restore-test` | Falham de propósito até a T29 |

## Navegação da especificação

- [CLAUDE.md](CLAUDE.md) e [AGENTS.md](AGENTS.md): regras permanentes para agentes.
- [BACKLOG.md](BACKLOG.md) e [PROGRESS.md](PROGRESS.md): ordem das tarefas e status.
- [docs/relatorios-execucao.md](docs/relatorios-execucao.md): planos, decisões do responsável e relatórios integrais de cada tarefa.
- [docs/requirements](docs/requirements): visão, requisitos funcionais e não funcionais, regras, casos de uso, roadmap.
- [docs/architecture](docs/architecture), [docs/database](docs/database), [docs/api](docs/api): arquitetura, dicionário de dados, DDL de referência (não executar) e contrato OpenAPI.
- [docs/design](docs/design), [docs/security](docs/security), [docs/testing](docs/testing), [docs/deployment](docs/deployment): telas, LGPD/PWA, testes, Docker/CI/CD/backup.
- [docs/diagrams](docs/diagrams) (Mermaid/PlantUML) e [docs/adr](docs/adr) (decisões).
- [tasks](tasks): planos por tarefa e [prompts](prompts) de execução.

## Limitações conhecidas

Modelagem e contratos são baseline e são refinados na tarefa dona de cada um. Antes de qualquer abertura pública ainda faltam: credenciais OAuth no servidor, licenças nutricionais, revisão jurídica (LGPD), capacidade da VPS, teste de restauração, MFA de administrador e backup externo. Detalhes em [docs/security/01-seguranca-lgpd.md](docs/security/01-seguranca-lgpd.md).
