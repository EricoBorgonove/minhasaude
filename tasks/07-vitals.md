# T07 — Pressão arterial e sinais vitais Implementation Plan

> **Para agentes:** executar incrementalmente, com TDD e revisão; usar superpowers:executing-plans se disponível, sem depender da instalação dessa skill.

**Goal:** Sistólica/diastólica, pulso, saturação, temperatura; braço, postura, repouso, exercício, horário e sintomas. Gráficos e relatórios.

**Architecture:** Django modular + API REST + Next.js. Domínio `vitals`. Não criar serviços de versões futuras.
**Tech Stack:** PostgreSQL, Django REST, Next.js/TypeScript; infraestrutura e padrões em docs.
**Spec:** [RF-07](../docs/requirements/02-requisitos-funcionais.md), [RN-07](../docs/requirements/04-regras-de-negocio.md), [dicionário](../docs/database/02-dicionario.md), [API](../docs/api/01-contratos.md).
**Dependências:** 03,04. Ordem real em BACKLOG.md.

## Global Constraints
Titular obtido da sessão; deny-by-default; decimal string, UTC, migrations, testes sem dados reais, logs sanitizados, pt-BR; nenhuma IA/2FA/backup externo na V1. Não realizar deploy público sem gate documentado.

## Files (previsão; ajustar por ADR)
- Backend: `backend/apps/vitals/models.py`, `serializers.py`, `services.py`, `selectors.py`, `urls.py`, `views.py`, `tests/test_vitals.py` quando houver domínio de código.
- Frontend: `frontend/src/features/vitals/api.ts`, `schemas.ts`, `components/`; rotas: /vitals, /vitals/new, /vitals/history.
- Contrato: `docs/api/openapi.json`, `docs/database/02-dicionario.md`, `PROGRESS.md`. Para tarefas infra, usar infrastructure/ e workflows, não criar app inútil.

## Interfaces e entidades
- `BloodPressureReading`: id, created_at, updated_at, version, owner_id, measured_at, systolic_mmhg, diastolic_mmhg, pulse_bpm, arm, posture, rest_minutes, exercise_context, notes, source, client_mutation_id
- `VitalReading`: id, created_at, updated_at, version, owner_id, measured_at, kind, value, unit, context, notes, source, client_mutation_id
- API: vitals/blood-pressure:CRUD,vitals/readings:CRUD,vitals/series:GET.
- Relações com módulos posteriores são adicionadas apenas na tarefa do alvo (T12/T13); não criar migrations quebradas.
- Consumir owner-scoped selectors, serviço de documentos e jobs quando aplicável. Produzir DTO validado e sem campos internos.

## Review Focus / critérios específicos
- AC-07.1: Pressão par obrigatório.
- AC-07.2: sistólica inferior à diastólica requer conferência sem corrigir.
- AC-07.3: SpO2 0–100.
- AC-07.4: temperatura °C.
- AC-07.5: pulso bpm.
- AC-07.6: indicadores independentes podem ser registrados separadamente.

## Teste focal obrigatório adicional

- `test_vitals_bounds`: SpO2 101% rejeitado; 98% aceito; temperatura pode ser registrada independentemente da pressão.
- Decisão de implementação: Tipos PULSE, SPO2, TEMPERATURE, unidades bpm, %, °C; confirmação explícita para pares incomuns.

## Etapas verificáveis
- [ ] Ler RF/RN, dicionário, contratos e tarefas dependentes; conferir arquivos existentes, ADRs e git status. Registrar plano curto e eventual lacuna bloqueante.
- [ ] Escrever testes falhantes `test_vitals_acceptance_07` (separar por cenário): cada AC acima, input inválido/fronteira, titular A/B, reexecução quando aplicável. Para serviços/infra testar configuração e falha. Executar teste focal; confirmar falha esperada, não falha de ambiente.
- [ ] Criar/alterar modelos (BloodPressureReading; VitalReading), migrations e constraints quando aplicável. Executar migration em DB vazio e atualizado; checar `makemigrations --check --dry-run`.
- [ ] Implementar serviço/seletores e validação de domínio; preservar transações, versão e idempotência. Rodar testes focais. Para T01/T29/T30 usar scripts/runbooks/CI no lugar de ORM.
- [ ] Implementar rotas/serializers do contrato (quando aplicável), erros comuns, autorização e paginação. Refinar propriedades de entrada obrigatórias e schemas das projeções em OpenAPI antes de codificar; adicionar teste de contrato.
- [ ] Construir telas listadas (quando aplicável), estados vazio/carregando/erro/offline, teclado, tema e filtros; usar mocks unicamente em testes.
- [ ] Testar integração Postgres e E2E para fluxo; executar `make lint`, `make test-backend`, `make test-frontend`, `make test-e2e` conforme targets da fundação; se ambiente não permite, registrar bloqueio não marcar concluído.
- [ ] Revisar AC e RNF, testar falha de rede, permissões, dados ausentes e acessibilidade; sem valores reais.
- [ ] Atualizar docs, changelog, matriz e PROGRESS com comandos/resultados e pendências; commit `feat(T07): vitals` somente após aceite; não alterar histórico git nem fazer push sem autorização.

## DoD
Todos ACs específicos e gates globais testados; sem regressão, sem TODO impeditivo, sem recurso futuro, sem dados privados nos logs, build executável. Estado de tarefa permanece bloqueado se qualquer verificação essencial falhar.
