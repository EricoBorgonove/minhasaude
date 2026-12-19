# T27 — Painel administrativo SaaS e privacidade Implementation Plan

> **Para agentes:** executar incrementalmente, com TDD e revisão; usar superpowers:executing-plans se disponível, sem depender da instalação dessa skill.

**Goal:** Painel próprio Next.js para cadastro, estado das contas, permissões, quotas, catálogo, tarefas, métricas agregadas, auditoria e fluxo de solicitação de exclusão; exportação de dados disponível sem cobrança.

**Architecture:** Django modular + API REST + Next.js. Domínio `administration`. Não criar serviços de versões futuras.
**Tech Stack:** PostgreSQL, Django REST, Next.js/TypeScript; infraestrutura e padrões em docs.
**Spec:** [RF-27](../docs/requirements/02-requisitos-funcionais.md), [RN-27](../docs/requirements/04-regras-de-negocio.md), [dicionário](../docs/database/02-dicionario.md), [API](../docs/api/01-contratos.md).
**Dependências:** 02,09,22,24. Ordem real em BACKLOG.md.

## Global Constraints
Titular obtido da sessão; deny-by-default; decimal string, UTC, migrations, testes sem dados reais, logs sanitizados, pt-BR; nenhuma IA/2FA/backup externo na V1. Não realizar deploy público sem gate documentado.

## Files (previsão; ajustar por ADR)
- Backend: `backend/apps/administration/models.py`, `serializers.py`, `services.py`, `selectors.py`, `urls.py`, `views.py`, `tests/test_administration.py` quando houver domínio de código.
- Frontend: `frontend/src/features/administration/api.ts`, `schemas.ts`, `components/`; rotas: /admin, /admin/users, /admin/quotas, /admin/jobs, /admin/audit, /settings/privacy.
- Contrato: `docs/api/openapi.json`, `docs/database/02-dicionario.md`, `PROGRESS.md`. Para tarefas infra, usar infrastructure/ e workflows, não criar app inútil.

## Interfaces e entidades
- `AuditEvent`: id, created_at, updated_at, version, owner_id, actor_id, action, resource_type, resource_id, occurred_at, request_id, outcome
- `DeletionRequest`: id, created_at, updated_at, version, owner_id, requested_at, confirmed_at, status, due_at, completed_at
- `DeletionTombstone`: id, created_at, updated_at, version, subject_hash, deleted_at, expires_at
- API: admin/users:GET,admin/users/{id}/status:PATCH,admin/users/{id}/role:PATCH,admin/users/{id}/quota:PUT,admin/jobs:GET,admin/audit:GET,admin/metrics:GET,admin/food-sources:GET|POST,privacy/deletion:GET|POST,privacy/deletion/{id}/confirm:POST.
- Relações com módulos posteriores são adicionadas apenas na tarefa do alvo (T12/T13); não criar migrations quebradas.
- Consumir owner-scoped selectors, serviço de documentos e jobs quando aplicável. Produzir DTO validado e sem campos internos.

## Review Focus / critérios específicos
- AC-27.1: RBAC com deny-by-default.
- AC-27.2: não expor conteúdo clínico em admin/suporte.
- AC-27.3: alteração de quota auditada.
- AC-27.4: exclusão confirmada, prazo informado, revogar sessões/links.
- AC-27.5: preservar mínimo legalmente justificado.
- AC-27.6: restaurar backup respeita exclusões.

## Teste focal obrigatório adicional

- `test_admin_privacy`: SUPPORT não altera quota; ADMIN quota autorizada é auditada; staff GET registro saúde B negado; exclusão confirmada invalida sessão e share.
- Decisão de implementação: RBAC e reautenticação; administração clínica proibida; fluxo de exclusão e tombstone testados.

## Etapas verificáveis
- [ ] Ler RF/RN, dicionário, contratos e tarefas dependentes; conferir arquivos existentes, ADRs e git status. Registrar plano curto e eventual lacuna bloqueante.
- [ ] Escrever testes falhantes `test_administration_acceptance_27` (separar por cenário): cada AC acima, input inválido/fronteira, titular A/B, reexecução quando aplicável. Para serviços/infra testar configuração e falha. Executar teste focal; confirmar falha esperada, não falha de ambiente.
- [ ] Criar/alterar modelos (AuditEvent; DeletionRequest; DeletionTombstone), migrations e constraints quando aplicável. Executar migration em DB vazio e atualizado; checar `makemigrations --check --dry-run`.
- [ ] Implementar serviço/seletores e validação de domínio; preservar transações, versão e idempotência. Rodar testes focais. Para T01/T29/T30 usar scripts/runbooks/CI no lugar de ORM.
- [ ] Implementar rotas/serializers do contrato (quando aplicável), erros comuns, autorização e paginação. Refinar propriedades de entrada obrigatórias e schemas das projeções em OpenAPI antes de codificar; adicionar teste de contrato.
- [ ] Construir telas listadas (quando aplicável), estados vazio/carregando/erro/offline, teclado, tema e filtros; usar mocks unicamente em testes.
- [ ] Testar integração Postgres e E2E para fluxo; executar `make lint`, `make test-backend`, `make test-frontend`, `make test-e2e` conforme targets da fundação; se ambiente não permite, registrar bloqueio não marcar concluído.
- [ ] Revisar AC e RNF, testar falha de rede, permissões, dados ausentes e acessibilidade; sem valores reais.
- [ ] Atualizar docs, changelog, matriz e PROGRESS com comandos/resultados e pendências; commit `feat(T27): administration` somente após aceite; não alterar histórico git nem fazer push sem autorização.

## DoD
Todos ACs específicos e gates globais testados; sem regressão, sem TODO impeditivo, sem recurso futuro, sem dados privados nos logs, build executável. Estado de tarefa permanece bloqueado se qualquer verificação essencial falhar.
