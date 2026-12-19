# T06 — Glicemia Implementation Plan

> **Para agentes:** executar incrementalmente, com TDD e revisão; usar superpowers:executing-plans se disponível, sem depender da instalação dessa skill.

**Goal:** Medições manuais, retroativas, por contexto (jejum, pré/pós cada refeição, antes de dormir, madrugada, pré/pós exercício, aleatória); tempo pós-refeição, sintomas, observações, HbA1c consultada em exames.

**Architecture:** Django modular + API REST + Next.js. Domínio `glucose`. Não criar serviços de versões futuras.
**Tech Stack:** PostgreSQL, Django REST, Next.js/TypeScript; infraestrutura e padrões em docs.
**Spec:** [RF-06](../docs/requirements/02-requisitos-funcionais.md), [RN-06](../docs/requirements/04-regras-de-negocio.md), [dicionário](../docs/database/02-dicionario.md), [API](../docs/api/01-contratos.md).
**Dependências:** 03,04. Ordem real em BACKLOG.md.

## Global Constraints
Titular obtido da sessão; deny-by-default; decimal string, UTC, migrations, testes sem dados reais, logs sanitizados, pt-BR; nenhuma IA/2FA/backup externo na V1. Não realizar deploy público sem gate documentado.

## Files (previsão; ajustar por ADR)
- Backend: `backend/apps/glucose/models.py`, `serializers.py`, `services.py`, `selectors.py`, `urls.py`, `views.py`, `tests/test_glucose.py` quando houver domínio de código.
- Frontend: `frontend/src/features/glucose/api.ts`, `schemas.ts`, `components/`; rotas: /glucose, /glucose/new, /glucose/history.
- Contrato: `docs/api/openapi.json`, `docs/database/02-dicionario.md`, `PROGRESS.md`. Para tarefas infra, usar infrastructure/ e workflows, não criar app inútil.

## Interfaces e entidades
- `GlucoseReading`: id, created_at, updated_at, version, owner_id, measured_at, value_mg_dl, context, minutes_after_meal, meal_id, notes, source, client_mutation_id
- API: glucose/readings:CRUD,glucose/series:GET.
- Relações com módulos posteriores são adicionadas apenas na tarefa do alvo (T12/T13); não criar migrations quebradas.
- Consumir owner-scoped selectors, serviço de documentos e jobs quando aplicável. Produzir DTO validado e sem campos internos.

## Review Focus / critérios específicos
- AC-06.1: mg/dL canônico, conservar valor/unidade original em importação.
- AC-06.2: não converter sem método validado.
- AC-06.3: múltiplos registros/dia.
- AC-06.4: limites por contexto cadastrados pelo usuário/profissional, não diagnóstico.

## Teste focal obrigatório adicional

- `test_glucose_context_multiple`: Dois registros no mesmo dia com contextos diferentes persistem; filtro jejum retorna só correspondente; replay idempotente não cria terceiro.
- Decisão de implementação: Context enum FASTING, PRE_BREAKFAST, POST_BREAKFAST, PRE_LUNCH, POST_LUNCH, PRE_DINNER, POST_DINNER, BEDTIME, OVERNIGHT, PRE_EXERCISE, POST_EXERCISE, RANDOM.

## Etapas verificáveis
- [ ] Ler RF/RN, dicionário, contratos e tarefas dependentes; conferir arquivos existentes, ADRs e git status. Registrar plano curto e eventual lacuna bloqueante.
- [ ] Escrever testes falhantes `test_glucose_acceptance_06` (separar por cenário): cada AC acima, input inválido/fronteira, titular A/B, reexecução quando aplicável. Para serviços/infra testar configuração e falha. Executar teste focal; confirmar falha esperada, não falha de ambiente.
- [ ] Criar/alterar modelos (GlucoseReading), migrations e constraints quando aplicável. Executar migration em DB vazio e atualizado; checar `makemigrations --check --dry-run`.
- [ ] Implementar serviço/seletores e validação de domínio; preservar transações, versão e idempotência. Rodar testes focais. Para T01/T29/T30 usar scripts/runbooks/CI no lugar de ORM.
- [ ] Implementar rotas/serializers do contrato (quando aplicável), erros comuns, autorização e paginação. Refinar propriedades de entrada obrigatórias e schemas das projeções em OpenAPI antes de codificar; adicionar teste de contrato.
- [ ] Construir telas listadas (quando aplicável), estados vazio/carregando/erro/offline, teclado, tema e filtros; usar mocks unicamente em testes.
- [ ] Testar integração Postgres e E2E para fluxo; executar `make lint`, `make test-backend`, `make test-frontend`, `make test-e2e` conforme targets da fundação; se ambiente não permite, registrar bloqueio não marcar concluído.
- [ ] Revisar AC e RNF, testar falha de rede, permissões, dados ausentes e acessibilidade; sem valores reais.
- [ ] Atualizar docs, changelog, matriz e PROGRESS com comandos/resultados e pendências; commit `feat(T06): glucose` somente após aceite; não alterar histórico git nem fazer push sem autorização.

## DoD
Todos ACs específicos e gates globais testados; sem regressão, sem TODO impeditivo, sem recurso futuro, sem dados privados nos logs, build executável. Estado de tarefa permanece bloqueado se qualquer verificação essencial falhar.
