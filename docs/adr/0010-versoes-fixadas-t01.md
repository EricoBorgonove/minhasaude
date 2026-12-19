# ADR-010 — Versões fixadas na fundação (complementa ADR-007)

- **Status:** aceito em 19/12/2026, após consulta a PyPI, npm e Docker Hub
- **Decisões e motivos:**

| Componente | Versão | Motivo |
|---|---|---|
| Python | 3.13.18 (imagem `python:3.13.18-slim-trixie`) | baseline da arquitetura |
| Django | 5.2.20 LTS | baseline; suporte até abr/2028. O 6.1 existe, mas trocar de major exige ADR própria |
| DRF / drf-spectacular | 3.18.3 / 0.30.0 | compatíveis com Django 5.2 e Python 3.13 |
| Celery / redis-py | 5.7.0 / via `kombu[redis]` | Python 3.13 |
| uv | 0.14.0 (`uv.lock`) | lockfile com hashes, usado também pelo pip-audit |
| Node | 24.24.0 LTS | ecossistema maduro, suporte até abr/2028 (o 26 LTS é recente) |
| Next.js / React | 16.5.3 / 19.3.1 | estáveis atuais |
| TypeScript | 6.0.3 | `eslint-config-next@16.5.3` exige `<6.1.0`; o 7.x é incompatível |
| ESLint | 9.39.5 | `eslint-plugin-react` só aceita até `^9.7` |
| Tailwind | 4.3.5 | atual |
| PostgreSQL / Redis / nginx | 17.12 / 8.8.6 / 1.30.9 (alpine) | estáveis |
| Playwright | 1.66.1 (imagem `mcr.microsoft.com/playwright:v1.66.1-noble`) | navegadores fixados |

- **HSTS:** `includeSubDomains` sim, `preload` não. O preload não se aplica a subdomínio (`saude.borgonove.com`), por isso `security.W021` fica silenciado em `prod.py`.
- **MinIO:** fora da T01. Antes da T09, verificar a distribuição oficial da edição comunitária (há relatos de fim das imagens prontas em 2025). Qualquer substituto exige nova ADR e aprovação.
