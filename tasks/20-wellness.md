# T20 — Sono e bem-estar emocional Implementation Plan

> **Para agentes:** executar incrementalmente, com TDD e revisão; usar superpowers:executing-plans se disponível, sem depender da instalação dessa skill.

**Goal:** Sono principal, cochilos, adormecer e acordar, interrupções, qualidade, energia ao despertar; humor, estresse, ansiedade percebida, energia e diário privado.

**Architecture:** Django modular + API REST + Next.js. Domínio `wellness`. Não criar serviços de versões futuras.
**Tech Stack:** PostgreSQL, Django REST, Next.js/TypeScript; infraestrutura e padrões em docs.
**Spec:** [RF-20](../docs/requirements/02-requisitos-funcionais.md), [RN-20](../docs/requirements/04-regras-de-negocio.md), [dicionário](../docs/database/02-dicionario.md), [API](../docs/api/01-contratos.md).
**Dependências:** 04. Ordem real em BACKLOG.md.

## Global Constraints
Titular obtido da sessão; deny-by-default; decimal string, UTC, migrations, testes sem dados reais, logs sanitizados, pt-BR; nenhuma IA/2FA/backup externo na V1. Não realizar deploy público sem gate documentado.

## Files (previsão; ajustar por ADR)
- Backend: `backend/apps/wellness/models.py`, `serializers.py`, `services.py`, `selectors.py`, `urls.py`, `views.py`, `tests/test_wellness.py` quando houver domínio de código.
- Frontend: `frontend/src/features/wellness/api.ts`, `schemas.ts`, `components/`; rotas: /sleep, /sleep/new, /wellness, /wellness/journal.
- Contrato: `docs/api/openapi.json`, `docs/database/02-dicionario.md`, `PROGRESS.md`. Para tarefas infra, usar infrastructure/ e workflows, não criar app inútil.

## Interfaces e entidades
- `SleepSession`: id, created_at, updated_at, version, owner_id, kind, bed_at, asleep_at, awake_at, quality, rested, notes, source, client_mutation_id
- `SleepInterruption`: id, created_at, updated_at, version, owner_id, sleep_id, started_at, ended_at
- `WellnessEntry`: id, created_at, updated_at, version, owner_id, recorded_at, mood, stress, anxiety, energy, journal, source, client_mutation_id
- API: sleep/sessions:CRUD,sleep/sessions/{id}/interruptions:GET|POST,wellness/entries:CRUD.
- Relações com módulos posteriores são adicionadas apenas na tarefa do alvo (T12/T13); não criar migrations quebradas.
- Consumir owner-scoped selectors, serviço de documentos e jobs quando aplicável. Produzir DTO validado e sem campos internos.

## Review Focus / critérios específicos
- AC-20.1: Calcular duração líquida por instantes, atravessar meia-noite.
- AC-20.2: interrupções dentro do sono sem sobreposição.
- AC-20.3: escalas subjetivas 0–10 e humor 1–5.
- AC-20.4: sem REM estimado ou diagnóstico.

## Teste focal obrigatório adicional

- `test_sleep_cross_midnight`: Sono de 23h a 07h com 30min interrupção → 7h30 líquidas; interrupção fora da sessão rejeitada; humor 6 rejeitado.
- Decisão de implementação: Calcular usando instantes UTC; agrupar sono pelo dia local de despertar.

## Etapas verificáveis
- [ ] Ler RF/RN, dicionário, contratos e tarefas dependentes; conferir arquivos existentes, ADRs e git status. Registrar plano curto e eventual lacuna bloqueante.
- [ ] Escrever testes falhantes `test_wellness_acceptance_20` (separar por cenário): cada AC acima, input inválido/fronteira, titular A/B, reexecução quando aplicável. Para serviços/infra testar configuração e falha. Executar teste focal; confirmar falha esperada, não falha de ambiente.
- [ ] Criar/alterar modelos (SleepSession; SleepInterruption; WellnessEntry), migrations e constraints quando aplicável. Executar migration em DB vazio e atualizado; checar `makemigrations --check --dry-run`.
- [ ] Implementar serviço/seletores e validação de domínio; preservar transações, versão e idempotência. Rodar testes focais. Para T01/T29/T30 usar scripts/runbooks/CI no lugar de ORM.
- [ ] Implementar rotas/serializers do contrato (quando aplicável), erros comuns, autorização e paginação. Refinar propriedades de entrada obrigatórias e schemas das projeções em OpenAPI antes de codificar; adicionar teste de contrato.
- [ ] Construir telas listadas (quando aplicável), estados vazio/carregando/erro/offline, teclado, tema e filtros; usar mocks unicamente em testes.
- [ ] Testar integração Postgres e E2E para fluxo; executar `make lint`, `make test-backend`, `make test-frontend`, `make test-e2e` conforme targets da fundação; se ambiente não permite, registrar bloqueio não marcar concluído.
- [ ] Revisar AC e RNF, testar falha de rede, permissões, dados ausentes e acessibilidade; sem valores reais.
- [ ] Atualizar docs, changelog, matriz e PROGRESS com comandos/resultados e pendências; commit `feat(T20): wellness` somente após aceite; não alterar histórico git nem fazer push sem autorização.

## DoD
Todos ACs específicos e gates globais testados; sem regressão, sem TODO impeditivo, sem recurso futuro, sem dados privados nos logs, build executável. Estado de tarefa permanece bloqueado se qualquer verificação essencial falhar.
