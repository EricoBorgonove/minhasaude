# T15 — Exames laboratoriais Implementation Plan

> **Para agentes:** executar incrementalmente, com TDD e revisão; usar superpowers:executing-plans se disponível, sem depender da instalação dessa skill.

**Goal:** Catálogo de exames e parâmetros extensível, registro manual numérico, qualitativo, texto e censurado; valores de referência por laboratório/método/material, coleta e liberação, PDF/foto original, séries compatíveis e HbA1c.

**Architecture:** Django modular + API REST + Next.js. Domínio `laboratory`. Não criar serviços de versões futuras.
**Tech Stack:** PostgreSQL, Django REST, Next.js/TypeScript; infraestrutura e padrões em docs.
**Spec:** [RF-15](../docs/requirements/02-requisitos-funcionais.md), [RN-15](../docs/requirements/04-regras-de-negocio.md), [dicionário](../docs/database/02-dicionario.md), [API](../docs/api/01-contratos.md).
**Dependências:** 09,04. Ordem real em BACKLOG.md.

## Global Constraints
Titular obtido da sessão; deny-by-default; decimal string, UTC, migrations, testes sem dados reais, logs sanitizados, pt-BR; nenhuma IA/2FA/backup externo na V1. Não realizar deploy público sem gate documentado.

## Files (previsão; ajustar por ADR)
- Backend: `backend/apps/laboratory/models.py`, `serializers.py`, `services.py`, `selectors.py`, `urls.py`, `views.py`, `tests/test_laboratory.py` quando houver domínio de código.
- Frontend: `frontend/src/features/laboratory/api.ts`, `schemas.ts`, `components/`; rotas: /labs, /labs/new, /labs/{id}, /labs/trends.
- Contrato: `docs/api/openapi.json`, `docs/database/02-dicionario.md`, `PROGRESS.md`. Para tarefas infra, usar infrastructure/ e workflows, não criar app inútil.

## Interfaces e entidades
- `ExamType`: id, created_at, updated_at, version, owner_id, name, category, visibility
- `ExamParameter`: id, created_at, updated_at, version, owner_id, exam_type_id, name, code, default_unit
- `Laboratory`: id, created_at, updated_at, version, owner_id, name
- `LaboratoryExam`: id, created_at, updated_at, version, owner_id, exam_type_id, laboratory_id, collected_at, reported_at, document_id, fasting_context
- `ExamResult`: id, created_at, updated_at, version, owner_id, exam_id, parameter_id, original_value, numeric_value, qualifier, unit, method, specimen, reference_low, reference_high, reference_text, normalized_value, normalized_unit, conversion_version
- `UnitConversion`: id, created_at, updated_at, version, metric_code, from_unit, to_unit, factor, offset, version
- API: labs/types:GET|POST,labs/types/{id}/parameters:GET|POST,labs/laboratories:CRUD,labs/exams:CRUD,labs/exams/{id}/results:GET|POST,labs/results/{id}:PATCH|DELETE,labs/series:GET.
- Relações com módulos posteriores são adicionadas apenas na tarefa do alvo (T12/T13); não criar migrations quebradas.
- Consumir owner-scoped selectors, serviço de documentos e jobs quando aplicável. Produzir DTO validado e sem campos internos.

## Review Focus / critérios específicos
- AC-15.1: Preservar resultado original.
- AC-15.2: conversões versionadas validadas, não mesclar métodos incompatíveis.
- AC-15.3: ligação HbA1c ao dashboard sem copiar.
- AC-15.4: não diagnosticar.

## Teste focal obrigatório adicional

- `test_incompatible_lab_series`: Dois resultados com unidades/métodos distintos sem conversão validada não entram na mesma série; original permanece intocado.
- Decisão de implementação: Catalogar métodos/qualificadores e normalização por allowlist versionada; HbA1c projeção no dashboard.

## Etapas verificáveis
- [ ] Ler RF/RN, dicionário, contratos e tarefas dependentes; conferir arquivos existentes, ADRs e git status. Registrar plano curto e eventual lacuna bloqueante.
- [ ] Escrever testes falhantes `test_laboratory_acceptance_15` (separar por cenário): cada AC acima, input inválido/fronteira, titular A/B, reexecução quando aplicável. Para serviços/infra testar configuração e falha. Executar teste focal; confirmar falha esperada, não falha de ambiente.
- [ ] Criar/alterar modelos (ExamType; ExamParameter; Laboratory; LaboratoryExam; ExamResult; UnitConversion), migrations e constraints quando aplicável. Executar migration em DB vazio e atualizado; checar `makemigrations --check --dry-run`.
- [ ] Implementar serviço/seletores e validação de domínio; preservar transações, versão e idempotência. Rodar testes focais. Para T01/T29/T30 usar scripts/runbooks/CI no lugar de ORM.
- [ ] Implementar rotas/serializers do contrato (quando aplicável), erros comuns, autorização e paginação. Refinar propriedades de entrada obrigatórias e schemas das projeções em OpenAPI antes de codificar; adicionar teste de contrato.
- [ ] Construir telas listadas (quando aplicável), estados vazio/carregando/erro/offline, teclado, tema e filtros; usar mocks unicamente em testes.
- [ ] Testar integração Postgres e E2E para fluxo; executar `make lint`, `make test-backend`, `make test-frontend`, `make test-e2e` conforme targets da fundação; se ambiente não permite, registrar bloqueio não marcar concluído.
- [ ] Revisar AC e RNF, testar falha de rede, permissões, dados ausentes e acessibilidade; sem valores reais.
- [ ] Atualizar docs, changelog, matriz e PROGRESS com comandos/resultados e pendências; commit `feat(T15): laboratory` somente após aceite; não alterar histórico git nem fazer push sem autorização.

## DoD
Todos ACs específicos e gates globais testados; sem regressão, sem TODO impeditivo, sem recurso futuro, sem dados privados nos logs, build executável. Estado de tarefa permanece bloqueado se qualquer verificação essencial falhar.
