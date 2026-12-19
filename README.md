# Minha Saúde

Plataforma de gerenciamento pessoal de saúde para adultos (web responsiva e PWA), com especificação V1.0 do Professor Érico Borgonove. A construção segue o [BACKLOG.md](BACKLOG.md), uma tarefa por vez, e o estado real de cada tarefa fica em [PROGRESS.md](PROGRESS.md).

> O Minha Saúde não oferece diagnóstico, prescrição ou atendimento de emergência. O cadastro público fica desligado (`REGISTRATION_OPEN=false`) até a aprovação dos gates de segurança.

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
- [docs/requirements](docs/requirements): visão, requisitos funcionais e não funcionais, regras, casos de uso, roadmap.
- [docs/architecture](docs/architecture), [docs/database](docs/database), [docs/api](docs/api): arquitetura, dicionário de dados, DDL de referência (não executar) e contrato OpenAPI.
- [docs/design](docs/design), [docs/security](docs/security), [docs/testing](docs/testing), [docs/deployment](docs/deployment): telas, LGPD/PWA, testes, Docker/CI/CD/backup.
- [docs/diagrams](docs/diagrams) (Mermaid/PlantUML) e [docs/adr](docs/adr) (decisões).
- [tasks](tasks): planos por tarefa e [prompts](prompts) de execução.

## Limitações conhecidas

Modelagem e contratos são baseline e são refinados na tarefa dona de cada um. Antes de qualquer abertura pública ainda faltam: credenciais OAuth, licenças nutricionais, revisão jurídica (LGPD), capacidade da VPS, teste de restauração, MFA de administrador e backup externo. Detalhes em [docs/security/01-seguranca-lgpd.md](docs/security/01-seguranca-lgpd.md).
