# T23 — Ficha de emergência e compartilhamento Implementation Plan

> **Para agentes:** executar incrementalmente, com TDD e revisão; usar superpowers:executing-plans se disponível, sem depender da instalação dessa skill.

**Goal:** Ficha interna/PDF e QR revogável com campos escolhidos; links temporários para relatório/indicadores selecionados, validade e revogação.

**Architecture:** Django modular + API REST + Next.js. Domínio `sharing`. Não criar serviços de versões futuras.
**Tech Stack:** PostgreSQL, Django REST, Next.js/TypeScript; infraestrutura e padrões em docs.
**Spec:** [RF-23](../docs/requirements/02-requisitos-funcionais.md), [RN-23](../docs/requirements/04-regras-de-negocio.md), [dicionário](../docs/database/02-dicionario.md), [API](../docs/api/01-contratos.md).
**Dependências:** 03,09,14,21. Ordem real em BACKLOG.md.

## Global Constraints
Titular obtido da sessão; deny-by-default; decimal string, UTC, migrations, testes sem dados reais, logs sanitizados, pt-BR; nenhuma IA/2FA/backup externo na V1. Não realizar deploy público sem gate documentado.

## Files (previsão; ajustar por ADR)
- Backend: `backend/apps/sharing/models.py`, `serializers.py`, `services.py`, `selectors.py`, `urls.py`, `views.py`, `tests/test_sharing.py` quando houver domínio de código.
- Frontend: `frontend/src/features/sharing/api.ts`, `schemas.ts`, `components/`; rotas: /emergency, /sharing, /share/{token}, /emergency/{token}.
- Contrato: `docs/api/openapi.json`, `docs/database/02-dicionario.md`, `PROGRESS.md`. Para tarefas infra, usar infrastructure/ e workflows, não criar app inútil.

## Interfaces e entidades
- `ShareGrant`: id, created_at, updated_at, version, owner_id, kind, token_hash, scope, encrypted_snapshot, expires_at, revoked_at
- `EmergencyCard`: id, created_at, updated_at, version, owner_id, selected_fields, updated_for_card_at
- API: emergency-card:GET|PUT,shares:GET|POST,shares/{id}/revoke:POST,public/share/{token}:GET.
- Relações com módulos posteriores são adicionadas apenas na tarefa do alvo (T12/T13); não criar migrations quebradas.
- Consumir owner-scoped selectors, serviço de documentos e jobs quando aplicável. Produzir DTO validado e sem campos internos.

## Review Focus / critérios específicos
- AC-23.1: Token aleatório forte, hash em DB, expiração e revogação verificadas a cada acesso.
- AC-23.2: snapshot mínimo.
- AC-23.3: no-store/noindex/no-referrer.
- AC-23.4: sem navegação clínica.
- AC-23.5: avisar dados auto informados.

## Teste focal obrigatório adicional

- `test_share_revoke`: Criar grant só alergias; GET não retorna medicamentos; revogar → 404 imediatamente; link expirado negado.
- Decisão de implementação: Secrets.token_urlsafe(32), hash SHA-256, comparação segura; response no-store e noindex.

## Etapas verificáveis
- [ ] Ler RF/RN, dicionário, contratos e tarefas dependentes; conferir arquivos existentes, ADRs e git status. Registrar plano curto e eventual lacuna bloqueante.
- [ ] Escrever testes falhantes `test_sharing_acceptance_23` (separar por cenário): cada AC acima, input inválido/fronteira, titular A/B, reexecução quando aplicável. Para serviços/infra testar configuração e falha. Executar teste focal; confirmar falha esperada, não falha de ambiente.
- [ ] Criar/alterar modelos (ShareGrant; EmergencyCard), migrations e constraints quando aplicável. Executar migration em DB vazio e atualizado; checar `makemigrations --check --dry-run`.
- [ ] Implementar serviço/seletores e validação de domínio; preservar transações, versão e idempotência. Rodar testes focais. Para T01/T29/T30 usar scripts/runbooks/CI no lugar de ORM.
- [ ] Implementar rotas/serializers do contrato (quando aplicável), erros comuns, autorização e paginação. Refinar propriedades de entrada obrigatórias e schemas das projeções em OpenAPI antes de codificar; adicionar teste de contrato.
- [ ] Construir telas listadas (quando aplicável), estados vazio/carregando/erro/offline, teclado, tema e filtros; usar mocks unicamente em testes.
- [ ] Testar integração Postgres e E2E para fluxo; executar `make lint`, `make test-backend`, `make test-frontend`, `make test-e2e` conforme targets da fundação; se ambiente não permite, registrar bloqueio não marcar concluído.
- [ ] Revisar AC e RNF, testar falha de rede, permissões, dados ausentes e acessibilidade; sem valores reais.
- [ ] Atualizar docs, changelog, matriz e PROGRESS com comandos/resultados e pendências; commit `feat(T23): sharing` somente após aceite; não alterar histórico git nem fazer push sem autorização.

## DoD
Todos ACs específicos e gates globais testados; sem regressão, sem TODO impeditivo, sem recurso futuro, sem dados privados nos logs, build executável. Estado de tarefa permanece bloqueado se qualquer verificação essencial falhar.
