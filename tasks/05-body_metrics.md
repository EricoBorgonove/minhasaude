# T05 — Peso e composição corporal Implementation Plan

> **Para agentes:** executar incrementalmente, com TDD e revisão; usar superpowers:executing-plans se disponível, sem depender da instalação dessa skill.

**Goal:** Peso, gordura %, massa muscular kg e %, gordura visceral com escala/aparelho declarado, massa óssea, água %, circunferência abdominal, medidas personalizadas, TMB estimada ou informada, fotos privadas e comparação, médias e evolução.

**Architecture:** Django modular + API REST + Next.js. Domínio `body_metrics`. Não criar serviços de versões futuras.
**Tech Stack:** PostgreSQL, Django REST, Next.js/TypeScript; infraestrutura e padrões em docs.
**Spec:** [RF-05](../docs/requirements/02-requisitos-funcionais.md), [RN-05](../docs/requirements/04-regras-de-negocio.md), [dicionário](../docs/database/02-dicionario.md), [API](../docs/api/01-contratos.md).
**Dependências:** 03,04,09. Ordem real em BACKLOG.md.

## Global Constraints
Titular obtido da sessão; deny-by-default; decimal string, UTC, migrations, testes sem dados reais, logs sanitizados, pt-BR; nenhuma IA/2FA/backup externo na V1. Não realizar deploy público sem gate documentado.

## Files (previsão; ajustar por ADR)
- Backend: `backend/apps/body_metrics/models.py`, `serializers.py`, `services.py`, `selectors.py`, `urls.py`, `views.py`, `tests/test_body_metrics.py` quando houver domínio de código.
- Frontend: `frontend/src/features/body_metrics/api.ts`, `schemas.ts`, `components/`; rotas: /body, /body/new, /body/history, /body/photos, /body/compare.
- Contrato: `docs/api/openapi.json`, `docs/database/02-dicionario.md`, `PROGRESS.md`. Para tarefas infra, usar infrastructure/ e workflows, não criar app inútil.

## Interfaces e entidades
- `BodyMeasurement`: id, created_at, updated_at, version, owner_id, measured_at, weight_kg, fat_pct, muscle_kg, muscle_pct, visceral_index, visceral_scale, bone_kg, water_pct, waist_cm, bmi, height_cm_snapshot, bmr_kcal, bmr_method, notes, source, client_mutation_id
- `BodyDimension`: id, created_at, updated_at, version, owner_id, measurement_id, site, value_cm
- `BodyPhoto`: id, created_at, updated_at, version, owner_id, measurement_id, document_id, captured_at, view
- API: body/measurements:CRUD,body/measurements/{id}/dimensions:GET|POST,body/photos:CRUD,body/series:GET.
- Relações com módulos posteriores são adicionadas apenas na tarefa do alvo (T12/T13); não criar migrations quebradas.
- Consumir owner-scoped selectors, serviço de documentos e jobs quando aplicável. Produzir DTO validado e sem campos internos.

## Review Focus / critérios específicos
- AC-05.1: IMC = kg/(altura em m)^2 quando altura válida.
- AC-05.2: TMB apenas com método e entradas explícitos, sem meta calórica sugerida.
- AC-05.3: percentuais 0–100.
- AC-05.4: não comparar escala visceral incompatível.
- AC-05.5: fotos via Documents (tarefa 09).

## Teste focal obrigatório adicional

- `test_bmi_historical_height`: Peso 80 kg, altura 200 cm → IMC 20.000000; sem altura → null; foto do usuário B rejeitada.
- Decisão de implementação: Service calculate_bmi(weight_kg, height_cm) -> Decimal | None; associar documentos válidos do titular; preservar snapshot.

## Etapas verificáveis
- [ ] Ler RF/RN, dicionário, contratos e tarefas dependentes; conferir arquivos existentes, ADRs e git status. Registrar plano curto e eventual lacuna bloqueante.
- [ ] Escrever testes falhantes `test_body_metrics_acceptance_05` (separar por cenário): cada AC acima, input inválido/fronteira, titular A/B, reexecução quando aplicável. Para serviços/infra testar configuração e falha. Executar teste focal; confirmar falha esperada, não falha de ambiente.
- [ ] Criar/alterar modelos (BodyMeasurement; BodyDimension; BodyPhoto), migrations e constraints quando aplicável. Executar migration em DB vazio e atualizado; checar `makemigrations --check --dry-run`.
- [ ] Implementar serviço/seletores e validação de domínio; preservar transações, versão e idempotência. Rodar testes focais. Para T01/T29/T30 usar scripts/runbooks/CI no lugar de ORM.
- [ ] Implementar rotas/serializers do contrato (quando aplicável), erros comuns, autorização e paginação. Refinar propriedades de entrada obrigatórias e schemas das projeções em OpenAPI antes de codificar; adicionar teste de contrato.
- [ ] Construir telas listadas (quando aplicável), estados vazio/carregando/erro/offline, teclado, tema e filtros; usar mocks unicamente em testes.
- [ ] Testar integração Postgres e E2E para fluxo; executar `make lint`, `make test-backend`, `make test-frontend`, `make test-e2e` conforme targets da fundação; se ambiente não permite, registrar bloqueio não marcar concluído.
- [ ] Revisar AC e RNF, testar falha de rede, permissões, dados ausentes e acessibilidade; sem valores reais.
- [ ] Atualizar docs, changelog, matriz e PROGRESS com comandos/resultados e pendências; commit `feat(T05): body_metrics` somente após aceite; não alterar histórico git nem fazer push sem autorização.

## DoD
Todos ACs específicos e gates globais testados; sem regressão, sem TODO impeditivo, sem recurso futuro, sem dados privados nos logs, build executável. Estado de tarefa permanece bloqueado se qualquer verificação essencial falhar.
