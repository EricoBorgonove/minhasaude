# T09 — Documentos privados Implementation Plan

> **Para agentes:** executar incrementalmente, com TDD e revisão; usar superpowers:executing-plans se disponível, sem depender da instalação dessa skill.

**Goal:** Upload de PDF e imagem, receitas, laudos, comprovantes e fotos; vincular aos módulos, visualizar em ambiente seguro, quota por usuário, download temporário. Sem OCR ou análise automática.

**Architecture:** Django modular + API REST + Next.js. Domínio `documents`. Não criar serviços de versões futuras.
**Tech Stack:** PostgreSQL, Django REST, Next.js/TypeScript; infraestrutura e padrões em docs.
**Spec:** [RF-09](../docs/requirements/02-requisitos-funcionais.md), [RN-09](../docs/requirements/04-regras-de-negocio.md), [dicionário](../docs/database/02-dicionario.md), [API](../docs/api/01-contratos.md).
**Dependências:** 03. Ordem real em BACKLOG.md.

## Global Constraints
Titular obtido da sessão; deny-by-default; decimal string, UTC, migrations, testes sem dados reais, logs sanitizados, pt-BR; nenhuma IA/2FA/backup externo na V1. Não realizar deploy público sem gate documentado.

## Files (previsão; ajustar por ADR)
- Backend: `backend/apps/documents/models.py`, `serializers.py`, `services.py`, `selectors.py`, `urls.py`, `views.py`, `tests/test_documents.py` quando houver domínio de código.
- Frontend: `frontend/src/features/documents/api.ts`, `schemas.ts`, `components/`; rotas: /documents, /documents/upload, /documents/{id}.
- Contrato: `docs/api/openapi.json`, `docs/database/02-dicionario.md`, `PROGRESS.md`. Para tarefas infra, usar infrastructure/ e workflows, não criar app inútil.

## Interfaces e entidades
- `Document`: id, created_at, updated_at, version, owner_id, object_key, original_name, mime_type, size_bytes, sha256, category, scan_status, uploaded_at
- `StorageQuota`: id, created_at, updated_at, version, owner_id, max_bytes, used_bytes, reserved_bytes
- API: documents:GET|POST,documents/{id}:GET|DELETE,documents/{id}/download:POST.
- Relações com módulos posteriores são adicionadas apenas na tarefa do alvo (T12/T13); não criar migrations quebradas.
- Consumir owner-scoped selectors, serviço de documentos e jobs quando aplicável. Produzir DTO validado e sem campos internos.

## Review Focus / critérios específicos
- AC-09.1: MinIO privado.
- AC-09.2: validar magic bytes, MIME, extensão, tamanho, quarentena e scan.
- AC-09.3: arquivo inconclusivo não fica disponível.
- AC-09.4: download autorizado e auditado.
- AC-09.5: exclusão conforme vínculos e política.

## Teste focal obrigatório adicional

- `test_document_quarantine`: PDF com MIME falso rejeitado; scan pendente não baixa; dono B não recebe URL; concorrência de dois uploads excedendo quota aceita no máximo o permitido.
- Decisão de implementação: StorageService com upload quarentena e scan, validação de tamanho e checksum; proposta máximo 20 MiB por arquivo configurável; URL de download curta somente após autorização.

## Etapas verificáveis
- [ ] Ler RF/RN, dicionário, contratos e tarefas dependentes; conferir arquivos existentes, ADRs e git status. Registrar plano curto e eventual lacuna bloqueante.
- [ ] Escrever testes falhantes `test_documents_acceptance_09` (separar por cenário): cada AC acima, input inválido/fronteira, titular A/B, reexecução quando aplicável. Para serviços/infra testar configuração e falha. Executar teste focal; confirmar falha esperada, não falha de ambiente.
- [ ] Criar/alterar modelos (Document; StorageQuota), migrations e constraints quando aplicável. Executar migration em DB vazio e atualizado; checar `makemigrations --check --dry-run`.
- [ ] Implementar serviço/seletores e validação de domínio; preservar transações, versão e idempotência. Rodar testes focais. Para T01/T29/T30 usar scripts/runbooks/CI no lugar de ORM.
- [ ] Implementar rotas/serializers do contrato (quando aplicável), erros comuns, autorização e paginação. Refinar propriedades de entrada obrigatórias e schemas das projeções em OpenAPI antes de codificar; adicionar teste de contrato.
- [ ] Construir telas listadas (quando aplicável), estados vazio/carregando/erro/offline, teclado, tema e filtros; usar mocks unicamente em testes.
- [ ] Testar integração Postgres e E2E para fluxo; executar `make lint`, `make test-backend`, `make test-frontend`, `make test-e2e` conforme targets da fundação; se ambiente não permite, registrar bloqueio não marcar concluído.
- [ ] Revisar AC e RNF, testar falha de rede, permissões, dados ausentes e acessibilidade; sem valores reais.
- [ ] Atualizar docs, changelog, matriz e PROGRESS com comandos/resultados e pendências; commit `feat(T09): documents` somente após aceite; não alterar histórico git nem fazer push sem autorização.

## DoD
Todos ACs específicos e gates globais testados; sem regressão, sem TODO impeditivo, sem recurso futuro, sem dados privados nos logs, build executável. Estado de tarefa permanece bloqueado se qualquer verificação essencial falhar.
