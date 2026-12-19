# T24 — Importação e exportação Implementation Plan

> **Para agentes:** executar incrementalmente, com TDD e revisão; usar superpowers:executing-plans se disponível, sem depender da instalação dessa skill.

**Goal:** CSV, XLSX, JSON com modelo por módulo, mapeamento, prévia, erros linha a linha, confirmação, deduplicação e processamento assíncrono; exportação CSV/XLSX/JSON/ZIP incluindo originais, manifesto e expiração. PDF em reports.

**Architecture:** Django modular + API REST + Next.js. Domínio `data_io`. Não criar serviços de versões futuras.
**Tech Stack:** PostgreSQL, Django REST, Next.js/TypeScript; infraestrutura e padrões em docs.
**Spec:** [RF-24](../docs/requirements/02-requisitos-funcionais.md), [RN-24](../docs/requirements/04-regras-de-negocio.md), [dicionário](../docs/database/02-dicionario.md), [API](../docs/api/01-contratos.md).
**Dependências:** 05,06,07,09,10,12,13,14,15,16,17,18,19,20. Ordem real em BACKLOG.md.

## Global Constraints
Titular obtido da sessão; deny-by-default; decimal string, UTC, migrations, testes sem dados reais, logs sanitizados, pt-BR; nenhuma IA/2FA/backup externo na V1. Não realizar deploy público sem gate documentado.

## Files (previsão; ajustar por ADR)
- Backend: `backend/apps/data_io/models.py`, `serializers.py`, `services.py`, `selectors.py`, `urls.py`, `views.py`, `tests/test_data_io.py` quando houver domínio de código.
- Frontend: `frontend/src/features/data_io/api.ts`, `schemas.ts`, `components/`; rotas: /data/import, /data/import/{id}, /data/export.
- Contrato: `docs/api/openapi.json`, `docs/database/02-dicionario.md`, `PROGRESS.md`. Para tarefas infra, usar infrastructure/ e workflows, não criar app inútil.

## Interfaces e entidades
- `ImportJob`: id, created_at, updated_at, version, owner_id, module, format, document_id, status, mapping, checksum, confirmed_at, result_summary
- `ImportRow`: id, created_at, updated_at, version, owner_id, job_id, row_number, payload, status, error_code, record_id
- `ExportJob`: id, created_at, updated_at, version, owner_id, format, scope, status, document_id, expires_at
- API: imports:GET|POST,imports/{id}:GET,imports/{id}/preview:GET,imports/{id}/confirm:POST,imports/templates/{module}:GET,exports:GET|POST,exports/{id}:GET,exports/{id}/download:POST.
- Relações com módulos posteriores são adicionadas apenas na tarefa do alvo (T12/T13); não criar migrations quebradas.
- Consumir owner-scoped selectors, serviço de documentos e jobs quando aplicável. Produzir DTO validado e sem campos internos.

## Review Focus / critérios específicos
- AC-24.1: Não executar fórmulas/macros.
- AC-24.2: limitar tamanho e descompressão.
- AC-24.3: neutralizar CSV injection.
- AC-24.4: checksum e chave idempotente.
- AC-24.5: transações por lote.
- AC-24.6: sem dados de terceiros.
- AC-24.7: download autenticado temporário.

## Teste focal obrigatório adicional

- `test_import_confirm_and_export`: CSV inválido apresenta erros sem persistir antes de confirmação; checksum alterado → 409; confirmar duas vezes não duplica; ZIP só contém dados do dono e manifesto.
- Decisão de implementação: Parser seguro XLSX sem macros, JSON schema limitado; atomicidade por lote e relatório parcial explícito.

## Etapas verificáveis
- [ ] Ler RF/RN, dicionário, contratos e tarefas dependentes; conferir arquivos existentes, ADRs e git status. Registrar plano curto e eventual lacuna bloqueante.
- [ ] Escrever testes falhantes `test_data_io_acceptance_24` (separar por cenário): cada AC acima, input inválido/fronteira, titular A/B, reexecução quando aplicável. Para serviços/infra testar configuração e falha. Executar teste focal; confirmar falha esperada, não falha de ambiente.
- [ ] Criar/alterar modelos (ImportJob; ImportRow; ExportJob), migrations e constraints quando aplicável. Executar migration em DB vazio e atualizado; checar `makemigrations --check --dry-run`.
- [ ] Implementar serviço/seletores e validação de domínio; preservar transações, versão e idempotência. Rodar testes focais. Para T01/T29/T30 usar scripts/runbooks/CI no lugar de ORM.
- [ ] Implementar rotas/serializers do contrato (quando aplicável), erros comuns, autorização e paginação. Refinar propriedades de entrada obrigatórias e schemas das projeções em OpenAPI antes de codificar; adicionar teste de contrato.
- [ ] Construir telas listadas (quando aplicável), estados vazio/carregando/erro/offline, teclado, tema e filtros; usar mocks unicamente em testes.
- [ ] Testar integração Postgres e E2E para fluxo; executar `make lint`, `make test-backend`, `make test-frontend`, `make test-e2e` conforme targets da fundação; se ambiente não permite, registrar bloqueio não marcar concluído.
- [ ] Revisar AC e RNF, testar falha de rede, permissões, dados ausentes e acessibilidade; sem valores reais.
- [ ] Atualizar docs, changelog, matriz e PROGRESS com comandos/resultados e pendências; commit `feat(T24): data_io` somente após aceite; não alterar histórico git nem fazer push sem autorização.

## DoD
Todos ACs específicos e gates globais testados; sem regressão, sem TODO impeditivo, sem recurso futuro, sem dados privados nos logs, build executável. Estado de tarefa permanece bloqueado se qualquer verificação essencial falhar.
