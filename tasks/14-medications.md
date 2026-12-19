# T14 — Medicamentos e suplementos Implementation Plan

> **Para agentes:** executar incrementalmente, com TDD e revisão; usar superpowers:executing-plans se disponível, sem depender da instalação dessa skill.

**Goal:** Tratamentos contínuos, temporários e conforme necessidade; princípio ativo, concentração, via, prescrição, agenda fixa ou intervalo, tomado/atrasado/esquecido/não tomado, histórico, estoque e reposição.

**Architecture:** Django modular + API REST + Next.js. Domínio `medications`. Não criar serviços de versões futuras.
**Tech Stack:** PostgreSQL, Django REST, Next.js/TypeScript; infraestrutura e padrões em docs.
**Spec:** [RF-14](../docs/requirements/02-requisitos-funcionais.md), [RN-14](../docs/requirements/04-regras-de-negocio.md), [dicionário](../docs/database/02-dicionario.md), [API](../docs/api/01-contratos.md).
**Dependências:** 09,04. Ordem real em BACKLOG.md.

## Global Constraints
Titular obtido da sessão; deny-by-default; decimal string, UTC, migrations, testes sem dados reais, logs sanitizados, pt-BR; nenhuma IA/2FA/backup externo na V1. Não realizar deploy público sem gate documentado.

## Files (previsão; ajustar por ADR)
- Backend: `backend/apps/medications/models.py`, `serializers.py`, `services.py`, `selectors.py`, `urls.py`, `views.py`, `tests/test_medications.py` quando houver domínio de código.
- Frontend: `frontend/src/features/medications/api.ts`, `schemas.ts`, `components/`; rotas: /medications, /medications/new, /medications/today, /medications/{id}/stock.
- Contrato: `docs/api/openapi.json`, `docs/database/02-dicionario.md`, `PROGRESS.md`. Para tarefas infra, usar infrastructure/ e workflows, não criar app inútil.

## Interfaces e entidades
- `Medication`: id, created_at, updated_at, version, owner_id, name, active_ingredient, category, strength, form
- `Treatment`: id, created_at, updated_at, version, owner_id, medication_id, status, starts_on, ends_on
- `TreatmentVersion`: id, created_at, updated_at, version, owner_id, treatment_id, effective_at, dose_amount, dose_unit, route, instructions, prescription_id, prescriber
- `MedicationSchedule`: id, created_at, updated_at, version, owner_id, version_id, kind, rule, timezone
- `MedicationIntake`: id, created_at, updated_at, version, owner_id, schedule_id, version_id, scheduled_at, taken_at, status, quantity_used, notes
- `MedicationStock`: id, created_at, updated_at, version, owner_id, treatment_id, unit, quantity, minimum
- `StockMovement`: id, created_at, updated_at, version, owner_id, stock_id, intake_id, kind, delta, occurred_at, notes
- API: medications/catalog:CRUD,medications/treatments:CRUD,medications/treatments/{id}/versions:GET|POST,medications/versions/{id}/schedules:GET|POST,medications/intakes:GET|POST,medications/intakes/{id}/correct:POST,medications/stock:GET,medications/stock/{id}/movements:GET|POST.
- Relações com módulos posteriores são adicionadas apenas na tarefa do alvo (T12/T13); não criar migrations quebradas.
- Consumir owner-scoped selectors, serviço de documentos e jobs quando aplicável. Produzir DTO validado e sem campos internos.

## Review Focus / critérios específicos
- AC-14.1: Versionar tratamentos por vigência.
- AC-14.2: confirmação de administração e movimento estoque na mesma transação.
- AC-14.3: reversão auditável.
- AC-14.4: não sugerir mudar ou compensar doses.
- AC-14.5: não estimar término se consumo imprevisível.

## Teste focal obrigatório adicional

- `test_intake_stock_idempotent`: Estoque 10, intake de 1 unidade confirmado duas vezes → saldo 9, um movimento; correção auditável.
- Decisão de implementação: Lock select_for_update e unique occurrence; versionar prescrição; não criar dose a partir de IA.

## Etapas verificáveis
- [ ] Ler RF/RN, dicionário, contratos e tarefas dependentes; conferir arquivos existentes, ADRs e git status. Registrar plano curto e eventual lacuna bloqueante.
- [ ] Escrever testes falhantes `test_medications_acceptance_14` (separar por cenário): cada AC acima, input inválido/fronteira, titular A/B, reexecução quando aplicável. Para serviços/infra testar configuração e falha. Executar teste focal; confirmar falha esperada, não falha de ambiente.
- [ ] Criar/alterar modelos (Medication; Treatment; TreatmentVersion; MedicationSchedule; MedicationIntake; MedicationStock; StockMovement), migrations e constraints quando aplicável. Executar migration em DB vazio e atualizado; checar `makemigrations --check --dry-run`.
- [ ] Implementar serviço/seletores e validação de domínio; preservar transações, versão e idempotência. Rodar testes focais. Para T01/T29/T30 usar scripts/runbooks/CI no lugar de ORM.
- [ ] Implementar rotas/serializers do contrato (quando aplicável), erros comuns, autorização e paginação. Refinar propriedades de entrada obrigatórias e schemas das projeções em OpenAPI antes de codificar; adicionar teste de contrato.
- [ ] Construir telas listadas (quando aplicável), estados vazio/carregando/erro/offline, teclado, tema e filtros; usar mocks unicamente em testes.
- [ ] Testar integração Postgres e E2E para fluxo; executar `make lint`, `make test-backend`, `make test-frontend`, `make test-e2e` conforme targets da fundação; se ambiente não permite, registrar bloqueio não marcar concluído.
- [ ] Revisar AC e RNF, testar falha de rede, permissões, dados ausentes e acessibilidade; sem valores reais.
- [ ] Atualizar docs, changelog, matriz e PROGRESS com comandos/resultados e pendências; commit `feat(T14): medications` somente após aceite; não alterar histórico git nem fazer push sem autorização.

## DoD
Todos ACs específicos e gates globais testados; sem regressão, sem TODO impeditivo, sem recurso futuro, sem dados privados nos logs, build executável. Estado de tarefa permanece bloqueado se qualquer verificação essencial falhar.
