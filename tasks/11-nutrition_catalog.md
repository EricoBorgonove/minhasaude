# T11 — Catálogo nutricional Implementation Plan

> **Para agentes:** executar incrementalmente, com TDD e revisão; usar superpowers:executing-plans se disponível, sem depender da instalação dessa skill.

**Goal:** Catálogo versionado, todas as bases tecnicamente compatíveis e licenciadas (TACO, TBCA, USDA, Open Food Facts candidatas); alimentos próprios privados, medidas caseiras e consulta por código de barras com fallback manual.

**Architecture:** Django modular + API REST + Next.js. Domínio `nutrition_catalog`. Não criar serviços de versões futuras.
**Tech Stack:** PostgreSQL, Django REST, Next.js/TypeScript; infraestrutura e padrões em docs.
**Spec:** [RF-11](../docs/requirements/02-requisitos-funcionais.md), [RN-11](../docs/requirements/04-regras-de-negocio.md), [dicionário](../docs/database/02-dicionario.md), [API](../docs/api/01-contratos.md).
**Dependências:** 02. Ordem real em BACKLOG.md.

## Global Constraints
Titular obtido da sessão; deny-by-default; decimal string, UTC, migrations, testes sem dados reais, logs sanitizados, pt-BR; nenhuma IA/2FA/backup externo na V1. Não realizar deploy público sem gate documentado.

## Files (previsão; ajustar por ADR)
- Backend: `backend/apps/nutrition_catalog/models.py`, `serializers.py`, `services.py`, `selectors.py`, `urls.py`, `views.py`, `tests/test_nutrition_catalog.py` quando houver domínio de código.
- Frontend: `frontend/src/features/nutrition_catalog/api.ts`, `schemas.ts`, `components/`; rotas: /foods, /foods/new, /foods/barcode, /admin/food-sources.
- Contrato: `docs/api/openapi.json`, `docs/database/02-dicionario.md`, `PROGRESS.md`. Para tarefas infra, usar infrastructure/ e workflows, não criar app inútil.

## Interfaces e entidades
- `FoodSource`: id, created_at, updated_at, version, name, version, license, source_url, imported_at
- `Nutrient`: id, created_at, updated_at, version, code, name, unit, category
- `Food`: id, created_at, updated_at, version, owner_id, source_id, name, external_id, basis_unit, basis_amount, density_g_ml, revision, visibility
- `FoodNutrient`: id, created_at, updated_at, version, owner_id, food_id, nutrient_id, amount, estimated
- `FoodPortion`: id, created_at, updated_at, version, owner_id, food_id, label, amount, unit
- `FoodBarcode`: id, created_at, updated_at, version, owner_id, food_id, barcode
- API: foods:GET|POST,foods/{id}:GET|PATCH|DELETE,foods/{id}/nutrients:GET|PUT,foods/{id}/portions:GET|POST,foods/barcode/{barcode}:GET,nutrients:GET.
- Relações com módulos posteriores são adicionadas apenas na tarefa do alvo (T12/T13); não criar migrations quebradas.
- Consumir owner-scoped selectors, serviço de documentos e jobs quando aplicável. Produzir DTO validado e sem campos internos.

## Review Focus / critérios específicos
- AC-11.1: Licença/proveniência por fonte, não importar sem validação.
- AC-11.2: valores desconhecidos = null.
- AC-11.3: nutrientes por base declarada (100g/100ml).
- AC-11.4: densidade explícita para conversão.
- AC-11.5: códigos preservam zeros iniciais.
- AC-11.6: consulta externa não envia dados de saúde.

## Teste focal obrigatório adicional

- `test_nutrient_unknown_and_barcode`: Nutriente ausente mantém null; código 0012345678905 conserva prefixo zero; alimento privado não aparece a outra conta.
- Decisão de implementação: Adaptadores de importação de catálogo sem scraping proibido; licença e versão obrigatórias, seeds somente de dados sintéticos ou licenciados.

## Etapas verificáveis
- [ ] Ler RF/RN, dicionário, contratos e tarefas dependentes; conferir arquivos existentes, ADRs e git status. Registrar plano curto e eventual lacuna bloqueante.
- [ ] Escrever testes falhantes `test_nutrition_catalog_acceptance_11` (separar por cenário): cada AC acima, input inválido/fronteira, titular A/B, reexecução quando aplicável. Para serviços/infra testar configuração e falha. Executar teste focal; confirmar falha esperada, não falha de ambiente.
- [ ] Criar/alterar modelos (FoodSource; Nutrient; Food; FoodNutrient; FoodPortion; FoodBarcode), migrations e constraints quando aplicável. Executar migration em DB vazio e atualizado; checar `makemigrations --check --dry-run`.
- [ ] Implementar serviço/seletores e validação de domínio; preservar transações, versão e idempotência. Rodar testes focais. Para T01/T29/T30 usar scripts/runbooks/CI no lugar de ORM.
- [ ] Implementar rotas/serializers do contrato (quando aplicável), erros comuns, autorização e paginação. Refinar propriedades de entrada obrigatórias e schemas das projeções em OpenAPI antes de codificar; adicionar teste de contrato.
- [ ] Construir telas listadas (quando aplicável), estados vazio/carregando/erro/offline, teclado, tema e filtros; usar mocks unicamente em testes.
- [ ] Testar integração Postgres e E2E para fluxo; executar `make lint`, `make test-backend`, `make test-frontend`, `make test-e2e` conforme targets da fundação; se ambiente não permite, registrar bloqueio não marcar concluído.
- [ ] Revisar AC e RNF, testar falha de rede, permissões, dados ausentes e acessibilidade; sem valores reais.
- [ ] Atualizar docs, changelog, matriz e PROGRESS com comandos/resultados e pendências; commit `feat(T11): nutrition_catalog` somente após aceite; não alterar histórico git nem fazer push sem autorização.

## DoD
Todos ACs específicos e gates globais testados; sem regressão, sem TODO impeditivo, sem recurso futuro, sem dados privados nos logs, build executável. Estado de tarefa permanece bloqueado se qualquer verificação essencial falhar.
