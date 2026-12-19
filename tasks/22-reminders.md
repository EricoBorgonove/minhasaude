# T22 — Lembretes e notificações Implementation Plan

> **Para agentes:** executar incrementalmente, com TDD e revisão; usar superpowers:executing-plans se disponível, sem depender da instalação dessa skill.

**Goal:** Predefinidos e personalizados; horário, intervalo, recorrência, fuso, dias, modo silencioso, adiar; canais in-app, Web Push e SMTP; alertas por limites individuais; resumos diário/semanal/mensal.

**Architecture:** Django modular + API REST + Next.js. Domínio `reminders`. Não criar serviços de versões futuras.
**Tech Stack:** PostgreSQL, Django REST, Next.js/TypeScript; infraestrutura e padrões em docs.
**Spec:** [RF-22](../docs/requirements/02-requisitos-funcionais.md), [RN-22](../docs/requirements/04-regras-de-negocio.md), [dicionário](../docs/database/02-dicionario.md), [API](../docs/api/01-contratos.md).
**Dependências:** 08,10,14,15,16,17,21. Ordem real em BACKLOG.md.

## Global Constraints
Titular obtido da sessão; deny-by-default; decimal string, UTC, migrations, testes sem dados reais, logs sanitizados, pt-BR; nenhuma IA/2FA/backup externo na V1. Não realizar deploy público sem gate documentado.

## Files (previsão; ajustar por ADR)
- Backend: `backend/apps/reminders/models.py`, `serializers.py`, `services.py`, `selectors.py`, `urls.py`, `views.py`, `tests/test_reminders.py` quando houver domínio de código.
- Frontend: `frontend/src/features/reminders/api.ts`, `schemas.ts`, `components/`; rotas: /reminders, /notifications, /settings/notifications.
- Contrato: `docs/api/openapi.json`, `docs/database/02-dicionario.md`, `PROGRESS.md`. Para tarefas infra, usar infrastructure/ e workflows, não criar app inútil.

## Interfaces e entidades
- `Reminder`: id, created_at, updated_at, version, owner_id, kind, subject_ref, title, rule, timezone, starts_at, ends_at, enabled, channels
- `ReminderOccurrence`: id, created_at, updated_at, version, owner_id, reminder_id, due_at, state, snoozed_until
- `NotificationPreference`: id, created_at, updated_at, version, owner_id, channels, quiet_start, quiet_end, weekdays, timezone, summary_frequency
- `PushSubscription`: id, created_at, updated_at, version, owner_id, endpoint, keys_encrypted, revoked_at
- `Notification`: id, created_at, updated_at, version, owner_id, occurrence_id, event_key, channel, state, scheduled_at, sent_at, read_at
- `AlertEvent`: id, created_at, updated_at, version, owner_id, threshold_id, record_ref, occurred_at, acknowledged_at
- API: reminders:CRUD,reminders/occurrences/{id}/snooze:POST,notifications:GET,notifications/{id}/read:POST,notifications/preferences:GET|PUT,notifications/push:POST,notifications/push/{id}:DELETE,alerts:GET,alerts/{id}/acknowledge:POST.
- Relações com módulos posteriores são adicionadas apenas na tarefa do alvo (T12/T13); não criar migrations quebradas.
- Consumir owner-scoped selectors, serviço de documentos e jobs quando aplicável. Produzir DTO validado e sem campos internos.

## Review Focus / critérios específicos
- AC-22.1: Celery Beat + worker.
- AC-22.2: chaves idempotentes por ocorrência/canal.
- AC-22.3: modo silencioso posterga canais não urgentes.
- AC-22.4: mensagens externas sem conteúdo clínico.
- AC-22.5: push não garantido.
- AC-22.6: sem IA.

## Teste focal obrigatório adicional

- `test_reminder_retry_quiet_hours`: Duas execuções para mesma ocorrência/canal criam um envio lógico; quiet hours 22–07 adiam push; mensagem não inclui valor de saúde.
- Decisão de implementação: Celery Beat scheduler único, dedupe provider quando disponível; garantir intenção idempotente sem prometer exactly-once externo.

## Etapas verificáveis
- [ ] Ler RF/RN, dicionário, contratos e tarefas dependentes; conferir arquivos existentes, ADRs e git status. Registrar plano curto e eventual lacuna bloqueante.
- [ ] Escrever testes falhantes `test_reminders_acceptance_22` (separar por cenário): cada AC acima, input inválido/fronteira, titular A/B, reexecução quando aplicável. Para serviços/infra testar configuração e falha. Executar teste focal; confirmar falha esperada, não falha de ambiente.
- [ ] Criar/alterar modelos (Reminder; ReminderOccurrence; NotificationPreference; PushSubscription; Notification; AlertEvent), migrations e constraints quando aplicável. Executar migration em DB vazio e atualizado; checar `makemigrations --check --dry-run`.
- [ ] Implementar serviço/seletores e validação de domínio; preservar transações, versão e idempotência. Rodar testes focais. Para T01/T29/T30 usar scripts/runbooks/CI no lugar de ORM.
- [ ] Implementar rotas/serializers do contrato (quando aplicável), erros comuns, autorização e paginação. Refinar propriedades de entrada obrigatórias e schemas das projeções em OpenAPI antes de codificar; adicionar teste de contrato.
- [ ] Construir telas listadas (quando aplicável), estados vazio/carregando/erro/offline, teclado, tema e filtros; usar mocks unicamente em testes.
- [ ] Testar integração Postgres e E2E para fluxo; executar `make lint`, `make test-backend`, `make test-frontend`, `make test-e2e` conforme targets da fundação; se ambiente não permite, registrar bloqueio não marcar concluído.
- [ ] Revisar AC e RNF, testar falha de rede, permissões, dados ausentes e acessibilidade; sem valores reais.
- [ ] Atualizar docs, changelog, matriz e PROGRESS com comandos/resultados e pendências; commit `feat(T22): reminders` somente após aceite; não alterar histórico git nem fazer push sem autorização.

## DoD
Todos ACs específicos e gates globais testados; sem regressão, sem TODO impeditivo, sem recurso futuro, sem dados privados nos logs, build executável. Estado de tarefa permanece bloqueado se qualquer verificação essencial falhar.
