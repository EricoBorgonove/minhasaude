# T03 — Perfil e histórico de saúde Implementation Plan

> **Para agentes:** executar incrementalmente, com TDD e revisão; usar superpowers:executing-plans se disponível, sem depender da instalação dessa skill.

**Goal:** Perfil com nome, nascimento (conta), altura histórica, peso inicial derivado, tipo sanguíneo, alergias, condições, histórico familiar, cirurgias e contatos de emergência. Exportar ficha PDF na tarefa 26.

**Architecture:** Django modular + API REST + Next.js. Domínio `profiles`. Não criar serviços de versões futuras.
**Tech Stack:** PostgreSQL, Django REST, Next.js/TypeScript; infraestrutura e padrões em docs.
**Spec:** [RF-03](../docs/requirements/02-requisitos-funcionais.md), [RN-03](../docs/requirements/04-regras-de-negocio.md), [dicionário](../docs/database/02-dicionario.md), [API](../docs/api/01-contratos.md).
**Dependências:** 02. Ordem real em BACKLOG.md.

## Global Constraints
Titular obtido da sessão; deny-by-default; decimal string, UTC, migrations, testes sem dados reais, logs sanitizados, pt-BR; nenhuma IA/2FA/backup externo na V1. Não realizar deploy público sem gate documentado.

## Files (previsão; ajustar por ADR)
- Backend: `backend/apps/profiles/models.py`, `serializers.py`, `services.py`, `selectors.py`, `urls.py`, `views.py`, `tests/test_profiles.py` quando houver domínio de código.
- Frontend: `frontend/src/features/profiles/api.ts`, `schemas.ts`, `components/`; rotas: /profile, /profile/history, /profile/emergency-contacts.
- Contrato: `docs/api/openapi.json`, `docs/database/02-dicionario.md`, `PROGRESS.md`. Para tarefas infra, usar infrastructure/ e workflows, não criar app inútil.

## Interfaces e entidades
- `HealthProfile`: id, created_at, updated_at, version, owner_id, display_name, blood_type, notes
- `HeightRecord`: id, created_at, updated_at, version, owner_id, measured_at, height_cm
- `HealthCondition`: id, created_at, updated_at, version, owner_id, name, onset_date, status, notes
- `Allergy`: id, created_at, updated_at, version, owner_id, name, reaction, severity
- `ClinicalHistory`: id, created_at, updated_at, version, owner_id, kind, description, event_date
- `EmergencyContact`: id, created_at, updated_at, version, owner_id, name, relationship, phone
- API: profile:GET|PATCH,heights:CRUD,conditions:CRUD,allergies:CRUD,clinical-history:CRUD,emergency-contacts:CRUD.
- Relações com módulos posteriores são adicionadas apenas na tarefa do alvo (T12/T13); não criar migrations quebradas.
- Consumir owner-scoped selectors, serviço de documentos e jobs quando aplicável. Produzir DTO validado e sem campos internos.

## Review Focus / critérios específicos
- AC-03.1: Altura válida na data da medição.
- AC-03.2: não inventar tipo sanguíneo.
- AC-03.3: dados opcionais não impedem uso.
- AC-03.4: dependentes não existem.

## Teste focal obrigatório adicional

- `test_profile_height_history`: Alturas de 170 cm e 175 cm em datas diferentes: consulta histórica anterior à segunda retorna 170; outra conta não vê contatos.
- Decisão de implementação: Selector height_at(user, measured_at) -> Decimal | None; limitar acesso ao perfil próprio.

## Etapas verificáveis
- [ ] Ler RF/RN, dicionário, contratos e tarefas dependentes; conferir arquivos existentes, ADRs e git status. Registrar plano curto e eventual lacuna bloqueante.
- [ ] Escrever testes falhantes `test_profiles_acceptance_03` (separar por cenário): cada AC acima, input inválido/fronteira, titular A/B, reexecução quando aplicável. Para serviços/infra testar configuração e falha. Executar teste focal; confirmar falha esperada, não falha de ambiente.
- [ ] Criar/alterar modelos (HealthProfile; HeightRecord; HealthCondition; Allergy; ClinicalHistory; EmergencyContact), migrations e constraints quando aplicável. Executar migration em DB vazio e atualizado; checar `makemigrations --check --dry-run`.
- [ ] Implementar serviço/seletores e validação de domínio; preservar transações, versão e idempotência. Rodar testes focais. Para T01/T29/T30 usar scripts/runbooks/CI no lugar de ORM.
- [ ] Implementar rotas/serializers do contrato (quando aplicável), erros comuns, autorização e paginação. Refinar propriedades de entrada obrigatórias e schemas das projeções em OpenAPI antes de codificar; adicionar teste de contrato.
- [ ] Construir telas listadas (quando aplicável), estados vazio/carregando/erro/offline, teclado, tema e filtros; usar mocks unicamente em testes.
- [ ] Testar integração Postgres e E2E para fluxo; executar `make lint`, `make test-backend`, `make test-frontend`, `make test-e2e` conforme targets da fundação; se ambiente não permite, registrar bloqueio não marcar concluído.
- [ ] Revisar AC e RNF, testar falha de rede, permissões, dados ausentes e acessibilidade; sem valores reais.
- [ ] Atualizar docs, changelog, matriz e PROGRESS com comandos/resultados e pendências; commit `feat(T03): profiles` somente após aceite; não alterar histórico git nem fazer push sem autorização.

## DoD
Todos ACs específicos e gates globais testados; sem regressão, sem TODO impeditivo, sem recurso futuro, sem dados privados nos logs, build executável. Estado de tarefa permanece bloqueado se qualquer verificação essencial falhar.
