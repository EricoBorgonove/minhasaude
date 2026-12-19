# T13 — Receitas e planejamento alimentar Implementation Plan

> **Para agentes:** executar incrementalmente, com TDD e revisão; usar superpowers:executing-plans se disponível, sem depender da instalação dessa skill.

**Goal:** Receitas com ingredientes, quantidades, rendimento, porções, preparo, foto opcional; cardápio semanal manual e reutilizável, registrar consumo a partir do plano.

**Architecture:** Django modular + API REST + Next.js. Domínio `recipes`. Não criar serviços de versões futuras.
**Tech Stack:** PostgreSQL, Django REST, Next.js/TypeScript; infraestrutura e padrões em docs.
**Spec:** [RF-13](../docs/requirements/02-requisitos-funcionais.md), [RN-13](../docs/requirements/04-regras-de-negocio.md), [dicionário](../docs/database/02-dicionario.md), [API](../docs/api/01-contratos.md).
**Dependências:** 12,09. Ordem real em BACKLOG.md.

## Global Constraints
Titular obtido da sessão; deny-by-default; decimal string, UTC, migrations, testes sem dados reais, logs sanitizados, pt-BR; nenhuma IA/2FA/backup externo na V1. Não realizar deploy público sem gate documentado.

## Files (previsão; ajustar por ADR)
- Backend: `backend/apps/recipes/models.py`, `serializers.py`, `services.py`, `selectors.py`, `urls.py`, `views.py`, `tests/test_recipes.py` quando houver domínio de código.
- Frontend: `frontend/src/features/recipes/api.ts`, `schemas.ts`, `components/`; rotas: /recipes, /recipes/new, /meal-plan.
- Contrato: `docs/api/openapi.json`, `docs/database/02-dicionario.md`, `PROGRESS.md`. Para tarefas infra, usar infrastructure/ e workflows, não criar app inútil.

## Interfaces e entidades
- `Recipe`: id, created_at, updated_at, version, owner_id, name, instructions, yield_g, portions, photo_id
- `RecipeIngredient`: id, created_at, updated_at, version, owner_id, recipe_id, food_id, quantity, unit
- `MealPlan`: id, created_at, updated_at, version, owner_id, name, week_start
- `MealPlanItem`: id, created_at, updated_at, version, owner_id, plan_id, planned_date, meal_type_id, items
- API: recipes:CRUD,recipes/{id}/ingredients:GET|POST,recipes/{id}/calculate:GET,meal-plans:CRUD,meal-plans/{id}/items:GET|POST.
- Relações com módulos posteriores são adicionadas apenas na tarefa do alvo (T12/T13); não criar migrations quebradas.
- Consumir owner-scoped selectors, serviço de documentos e jobs quando aplicável. Produzir DTO validado e sem campos internos.

## Review Focus / critérios específicos
- AC-13.1: Plano não contabiliza consumo.
- AC-13.2: rendimento e porções positivos.
- AC-13.3: snapshot quando registrar.
- AC-13.4: sem geração IA.
- AC-13.5: lista de compras não aprovada.

## Teste focal obrigatório adicional

- `test_recipe_plan_not_consumed`: Receita com total 600 kcal e 3 porções retorna 200 por porção; item planejado não aparece no total diário até confirmação.
- Decisão de implementação: Separar Recipe e MealPlan; vincular recipe_id em MealItem ao implementar T13.

## Etapas verificáveis
- [ ] Ler RF/RN, dicionário, contratos e tarefas dependentes; conferir arquivos existentes, ADRs e git status. Registrar plano curto e eventual lacuna bloqueante.
- [ ] Escrever testes falhantes `test_recipes_acceptance_13` (separar por cenário): cada AC acima, input inválido/fronteira, titular A/B, reexecução quando aplicável. Para serviços/infra testar configuração e falha. Executar teste focal; confirmar falha esperada, não falha de ambiente.
- [ ] Criar/alterar modelos (Recipe; RecipeIngredient; MealPlan; MealPlanItem), migrations e constraints quando aplicável. Executar migration em DB vazio e atualizado; checar `makemigrations --check --dry-run`.
- [ ] Implementar serviço/seletores e validação de domínio; preservar transações, versão e idempotência. Rodar testes focais. Para T01/T29/T30 usar scripts/runbooks/CI no lugar de ORM.
- [ ] Implementar rotas/serializers do contrato (quando aplicável), erros comuns, autorização e paginação. Refinar propriedades de entrada obrigatórias e schemas das projeções em OpenAPI antes de codificar; adicionar teste de contrato.
- [ ] Construir telas listadas (quando aplicável), estados vazio/carregando/erro/offline, teclado, tema e filtros; usar mocks unicamente em testes.
- [ ] Testar integração Postgres e E2E para fluxo; executar `make lint`, `make test-backend`, `make test-frontend`, `make test-e2e` conforme targets da fundação; se ambiente não permite, registrar bloqueio não marcar concluído.
- [ ] Revisar AC e RNF, testar falha de rede, permissões, dados ausentes e acessibilidade; sem valores reais.
- [ ] Atualizar docs, changelog, matriz e PROGRESS com comandos/resultados e pendências; commit `feat(T13): recipes` somente após aceite; não alterar histórico git nem fazer push sem autorização.

## DoD
Todos ACs específicos e gates globais testados; sem regressão, sem TODO impeditivo, sem recurso futuro, sem dados privados nos logs, build executável. Estado de tarefa permanece bloqueado se qualquer verificação essencial falhar.
