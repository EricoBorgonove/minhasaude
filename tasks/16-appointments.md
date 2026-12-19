# T16 — Consultas e histórico clínico Implementation Plan

> **Para agentes:** executar incrementalmente, com TDD e revisão; usar superpowers:executing-plans se disponível, sem depender da instalação dessa skill.

**Goal:** Consultas, retorno, profissional meramente referencial, especialidade, local, presencial/teleconsulta, anotações, encaminhamentos, exames e prescrições relacionados.

**Architecture:** Django modular + API REST + Next.js. Domínio `appointments`. Não criar serviços de versões futuras.
**Tech Stack:** PostgreSQL, Django REST, Next.js/TypeScript; infraestrutura e padrões em docs.
**Spec:** [RF-16](../docs/requirements/02-requisitos-funcionais.md), [RN-16](../docs/requirements/04-regras-de-negocio.md), [dicionário](../docs/database/02-dicionario.md), [API](../docs/api/01-contratos.md).
**Dependências:** 14,15. Ordem real em BACKLOG.md.

## Global Constraints
Titular obtido da sessão; deny-by-default; decimal string, UTC, migrations, testes sem dados reais, logs sanitizados, pt-BR; nenhuma IA/2FA/backup externo na V1. Não realizar deploy público sem gate documentado.

## Files (previsão; ajustar por ADR)
- Backend: `backend/apps/appointments/models.py`, `serializers.py`, `services.py`, `selectors.py`, `urls.py`, `views.py`, `tests/test_appointments.py` quando houver domínio de código.
- Frontend: `frontend/src/features/appointments/api.ts`, `schemas.ts`, `components/`; rotas: /appointments, /appointments/new, /appointments/{id}.
- Contrato: `docs/api/openapi.json`, `docs/database/02-dicionario.md`, `PROGRESS.md`. Para tarefas infra, usar infrastructure/ e workflows, não criar app inútil.

## Interfaces e entidades
- `HealthcareProfessional`: id, created_at, updated_at, version, owner_id, name, specialty, registration
- `MedicalAppointment`: id, created_at, updated_at, version, owner_id, professional_id, specialty, facility, scheduled_at, status, kind, reason, notes, guidance, return_at
- `AppointmentLink`: id, created_at, updated_at, version, owner_id, appointment_id, exam_id, treatment_id, document_id, referral
- API: appointments/professionals:CRUD,appointments:CRUD,appointments/{id}/links:GET|POST.
- Relações com módulos posteriores são adicionadas apenas na tarefa do alvo (T12/T13); não criar migrations quebradas.
- Consumir owner-scoped selectors, serviço de documentos e jobs quando aplicável. Produzir DTO validado e sem campos internos.

## Review Focus / critérios específicos
- AC-16.1: Agendamento/realizada/cancelada/remarcada.
- AC-16.2: não conceder login ou acesso ao profissional.
- AC-16.3: vínculos apenas do proprietário.

## Teste focal obrigatório adicional

- `test_appointment_link_owner`: Vincular exame de outro titular → 404; registrar profissional não cria usuário nem permissão.
- Decisão de implementação: Agendamento status SCHEDULED, COMPLETED, CANCELLED, RESCHEDULED.

## Etapas verificáveis
- [ ] Ler RF/RN, dicionário, contratos e tarefas dependentes; conferir arquivos existentes, ADRs e git status. Registrar plano curto e eventual lacuna bloqueante.
- [ ] Escrever testes falhantes `test_appointments_acceptance_16` (separar por cenário): cada AC acima, input inválido/fronteira, titular A/B, reexecução quando aplicável. Para serviços/infra testar configuração e falha. Executar teste focal; confirmar falha esperada, não falha de ambiente.
- [ ] Criar/alterar modelos (HealthcareProfessional; MedicalAppointment; AppointmentLink), migrations e constraints quando aplicável. Executar migration em DB vazio e atualizado; checar `makemigrations --check --dry-run`.
- [ ] Implementar serviço/seletores e validação de domínio; preservar transações, versão e idempotência. Rodar testes focais. Para T01/T29/T30 usar scripts/runbooks/CI no lugar de ORM.
- [ ] Implementar rotas/serializers do contrato (quando aplicável), erros comuns, autorização e paginação. Refinar propriedades de entrada obrigatórias e schemas das projeções em OpenAPI antes de codificar; adicionar teste de contrato.
- [ ] Construir telas listadas (quando aplicável), estados vazio/carregando/erro/offline, teclado, tema e filtros; usar mocks unicamente em testes.
- [ ] Testar integração Postgres e E2E para fluxo; executar `make lint`, `make test-backend`, `make test-frontend`, `make test-e2e` conforme targets da fundação; se ambiente não permite, registrar bloqueio não marcar concluído.
- [ ] Revisar AC e RNF, testar falha de rede, permissões, dados ausentes e acessibilidade; sem valores reais.
- [ ] Atualizar docs, changelog, matriz e PROGRESS com comandos/resultados e pendências; commit `feat(T16): appointments` somente após aceite; não alterar histórico git nem fazer push sem autorização.

## DoD
Todos ACs específicos e gates globais testados; sem regressão, sem TODO impeditivo, sem recurso futuro, sem dados privados nos logs, build executável. Estado de tarefa permanece bloqueado se qualquer verificação essencial falhar.
