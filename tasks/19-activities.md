# T19 — Atividades físicas e treinos Implementation Plan

> **Para agentes:** executar incrementalmente, com TDD e revisão; usar superpowers:executing-plans se disponível, sem depender da instalação dessa skill.

**Goal:** Catálogo de modalidades e exercícios e itens próprios; passos, duração, distância, calorias informadas/estimadas, pulso, intensidade; fichas reutilizáveis, séries, repetições, cargas, descanso, histórico de execução.

**Architecture:** Django modular + API REST + Next.js. Domínio `activities`. Não criar serviços de versões futuras.
**Tech Stack:** PostgreSQL, Django REST, Next.js/TypeScript; infraestrutura e padrões em docs.
**Spec:** [RF-19](../docs/requirements/02-requisitos-funcionais.md), [RN-19](../docs/requirements/04-regras-de-negocio.md), [dicionário](../docs/database/02-dicionario.md), [API](../docs/api/01-contratos.md).
**Dependências:** 04. Ordem real em BACKLOG.md.

## Global Constraints
Titular obtido da sessão; deny-by-default; decimal string, UTC, migrations, testes sem dados reais, logs sanitizados, pt-BR; nenhuma IA/2FA/backup externo na V1. Não realizar deploy público sem gate documentado.

## Files (previsão; ajustar por ADR)
- Backend: `backend/apps/activities/models.py`, `serializers.py`, `services.py`, `selectors.py`, `urls.py`, `views.py`, `tests/test_activities.py` quando houver domínio de código.
- Frontend: `frontend/src/features/activities/api.ts`, `schemas.ts`, `components/`; rotas: /activities, /workouts, /workouts/{id}/execute, /workouts/progress.
- Contrato: `docs/api/openapi.json`, `docs/database/02-dicionario.md`, `PROGRESS.md`. Para tarefas infra, usar infrastructure/ e workflows, não criar app inútil.

## Interfaces e entidades
- `ActivityType`: id, created_at, updated_at, version, owner_id, name, category, visibility
- `ActivitySession`: id, created_at, updated_at, version, owner_id, activity_type_id, started_at, duration_seconds, distance_m, steps, energy_kcal, energy_method, mean_hr, max_hr, intensity, notes, source, client_mutation_id
- `Exercise`: id, created_at, updated_at, version, owner_id, name, muscle_group, visibility
- `WorkoutPlan`: id, created_at, updated_at, version, owner_id, name, notes
- `WorkoutExercise`: id, created_at, updated_at, version, owner_id, plan_id, exercise_id, position, sets, reps, load_kg, rest_seconds
- `WorkoutSession`: id, created_at, updated_at, version, owner_id, plan_id, activity_session_id, started_at, ended_at
- `ExerciseSet`: id, created_at, updated_at, version, owner_id, session_id, exercise_id, position, reps, load_kg, rest_seconds
- API: activities/types:GET|POST,activities/sessions:CRUD,exercises:GET|POST,workout-plans:CRUD,workout-plans/{id}/exercises:GET|POST,workout-sessions:CRUD,workout-sessions/{id}/sets:GET|POST,activities/series:GET.
- Relações com módulos posteriores são adicionadas apenas na tarefa do alvo (T12/T13); não criar migrations quebradas.
- Consumir owner-scoped selectors, serviço de documentos e jobs quando aplicável. Produzir DTO validado e sem campos internos.

## Review Focus / critérios específicos
- AC-19.1: Treino planejado separado do realizado.
- AC-19.2: cada série independente.
- AC-19.3: distância, carga e duração não negativas.
- AC-19.4: indicar estimativa e método.
- AC-19.5: sem prescrição de treino.

## Teste focal obrigatório adicional

- `test_workout_actual_vs_plan`: Plano 3 séries; executar 2 séries de 10 repetições/20kg → histórico 2 séries e 400 kg de volume registrado; plano permanece 3.
- Decisão de implementação: Vinculação opcional ActivitySession para evitar dupla contagem de sessões.

## Etapas verificáveis
- [ ] Ler RF/RN, dicionário, contratos e tarefas dependentes; conferir arquivos existentes, ADRs e git status. Registrar plano curto e eventual lacuna bloqueante.
- [ ] Escrever testes falhantes `test_activities_acceptance_19` (separar por cenário): cada AC acima, input inválido/fronteira, titular A/B, reexecução quando aplicável. Para serviços/infra testar configuração e falha. Executar teste focal; confirmar falha esperada, não falha de ambiente.
- [ ] Criar/alterar modelos (ActivityType; ActivitySession; Exercise; WorkoutPlan; WorkoutExercise; WorkoutSession; ExerciseSet), migrations e constraints quando aplicável. Executar migration em DB vazio e atualizado; checar `makemigrations --check --dry-run`.
- [ ] Implementar serviço/seletores e validação de domínio; preservar transações, versão e idempotência. Rodar testes focais. Para T01/T29/T30 usar scripts/runbooks/CI no lugar de ORM.
- [ ] Implementar rotas/serializers do contrato (quando aplicável), erros comuns, autorização e paginação. Refinar propriedades de entrada obrigatórias e schemas das projeções em OpenAPI antes de codificar; adicionar teste de contrato.
- [ ] Construir telas listadas (quando aplicável), estados vazio/carregando/erro/offline, teclado, tema e filtros; usar mocks unicamente em testes.
- [ ] Testar integração Postgres e E2E para fluxo; executar `make lint`, `make test-backend`, `make test-frontend`, `make test-e2e` conforme targets da fundação; se ambiente não permite, registrar bloqueio não marcar concluído.
- [ ] Revisar AC e RNF, testar falha de rede, permissões, dados ausentes e acessibilidade; sem valores reais.
- [ ] Atualizar docs, changelog, matriz e PROGRESS com comandos/resultados e pendências; commit `feat(T19): activities` somente após aceite; não alterar histórico git nem fazer push sem autorização.

## DoD
Todos ACs específicos e gates globais testados; sem regressão, sem TODO impeditivo, sem recurso futuro, sem dados privados nos logs, build executável. Estado de tarefa permanece bloqueado se qualquer verificação essencial falhar.
