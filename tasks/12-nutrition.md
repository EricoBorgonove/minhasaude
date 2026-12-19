# T12 — Diário alimentar Implementation Plan

> **Para agentes:** executar incrementalmente, com TDD e revisão; usar superpowers:executing-plans se disponível, sem depender da instalação dessa skill.

**Goal:** Refeições manuais e código de barras, tipos personalizáveis, favoritos, cópia de refeição, registro de energia, macros, fibras, açúcares, gorduras específicas, sódio, vitaminas, minerais e outros nutrientes disponíveis. Restrições e intolerâncias.

**Architecture:** Django modular + API REST + Next.js. Domínio `nutrition`. Não criar serviços de versões futuras.
**Tech Stack:** PostgreSQL, Django REST, Next.js/TypeScript; infraestrutura e padrões em docs.
**Spec:** [RF-12](../docs/requirements/02-requisitos-funcionais.md), [RN-12](../docs/requirements/04-regras-de-negocio.md), [dicionário](../docs/database/02-dicionario.md), [API](../docs/api/01-contratos.md).
**Dependências:** 11,04,08. Ordem real em BACKLOG.md.

## Global Constraints
Titular obtido da sessão; deny-by-default; decimal string, UTC, migrations, testes sem dados reais, logs sanitizados, pt-BR; nenhuma IA/2FA/backup externo na V1. Não realizar deploy público sem gate documentado.

## Files (previsão; ajustar por ADR)
- Backend: `backend/apps/nutrition/models.py`, `serializers.py`, `services.py`, `selectors.py`, `urls.py`, `views.py`, `tests/test_nutrition.py` quando houver domínio de código.
- Frontend: `frontend/src/features/nutrition/api.ts`, `schemas.ts`, `components/`; rotas: /nutrition, /nutrition/new, /nutrition/favorites, /nutrition/goals.
- Contrato: `docs/api/openapi.json`, `docs/database/02-dicionario.md`, `PROGRESS.md`. Para tarefas infra, usar infrastructure/ e workflows, não criar app inútil.

## Interfaces e entidades
- `MealType`: id, created_at, updated_at, version, owner_id, name, position
- `Meal`: id, created_at, updated_at, version, owner_id, consumed_at, meal_type_id, notes, source, client_mutation_id
- `MealItem`: id, created_at, updated_at, version, owner_id, meal_id, food_id, recipe_id, label_snapshot, quantity, unit, nutrient_snapshot, source_snapshot
- `FavoriteMeal`: id, created_at, updated_at, version, owner_id, name, items
- `DietaryRestriction`: id, created_at, updated_at, version, owner_id, name, kind, notes
- API: nutrition/meal-types:CRUD,nutrition/meals:CRUD,nutrition/meals/{id}/items:GET|POST,nutrition/items/{id}:PATCH|DELETE,nutrition/favorites:CRUD,nutrition/restrictions:CRUD,nutrition/summary:GET.
- Relações com módulos posteriores são adicionadas apenas na tarefa do alvo (T12/T13); não criar migrations quebradas.
- Consumir owner-scoped selectors, serviço de documentos e jobs quando aplicável. Produzir DTO validado e sem campos internos.

## Review Focus / critérios específicos
- AC-12.1: Snapshot de nutrientes e fonte por item.
- AC-12.2: alteração de catálogo não muda passado.
- AC-12.3: total parcial indica incompletude.
- AC-12.4: alergia aviso de limitação, não garantia de segurança.

## Teste focal obrigatório adicional

- `test_meal_snapshot`: Alimento 200 kcal/100g, porção 50g → 100 kcal; atualizar base para 220 não muda refeição histórica; vitamina desconhecida fica null.
- Decisão de implementação: calculate_nutrients(food_revision,quantity,unit) retorna mapa de nutrientes com proveniência e indicador de incompletude.

## Etapas verificáveis
- [ ] Ler RF/RN, dicionário, contratos e tarefas dependentes; conferir arquivos existentes, ADRs e git status. Registrar plano curto e eventual lacuna bloqueante.
- [ ] Escrever testes falhantes `test_nutrition_acceptance_12` (separar por cenário): cada AC acima, input inválido/fronteira, titular A/B, reexecução quando aplicável. Para serviços/infra testar configuração e falha. Executar teste focal; confirmar falha esperada, não falha de ambiente.
- [ ] Criar/alterar modelos (MealType; Meal; MealItem; FavoriteMeal; DietaryRestriction), migrations e constraints quando aplicável. Executar migration em DB vazio e atualizado; checar `makemigrations --check --dry-run`.
- [ ] Implementar serviço/seletores e validação de domínio; preservar transações, versão e idempotência. Rodar testes focais. Para T01/T29/T30 usar scripts/runbooks/CI no lugar de ORM.
- [ ] Implementar rotas/serializers do contrato (quando aplicável), erros comuns, autorização e paginação. Refinar propriedades de entrada obrigatórias e schemas das projeções em OpenAPI antes de codificar; adicionar teste de contrato.
- [ ] Construir telas listadas (quando aplicável), estados vazio/carregando/erro/offline, teclado, tema e filtros; usar mocks unicamente em testes.
- [ ] Testar integração Postgres e E2E para fluxo; executar `make lint`, `make test-backend`, `make test-frontend`, `make test-e2e` conforme targets da fundação; se ambiente não permite, registrar bloqueio não marcar concluído.
- [ ] Revisar AC e RNF, testar falha de rede, permissões, dados ausentes e acessibilidade; sem valores reais.
- [ ] Atualizar docs, changelog, matriz e PROGRESS com comandos/resultados e pendências; commit `feat(T12): nutrition` somente após aceite; não alterar histórico git nem fazer push sem autorização.

## DoD
Todos ACs específicos e gates globais testados; sem regressão, sem TODO impeditivo, sem recurso futuro, sem dados privados nos logs, build executável. Estado de tarefa permanece bloqueado se qualquer verificação essencial falhar.
