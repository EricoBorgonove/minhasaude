# T10 — Hidratação Implementation Plan

> **Para agentes:** executar incrementalmente, com TDD e revisão; usar superpowers:executing-plans se disponível, sem depender da instalação dessa skill.

**Goal:** Água e todas as bebidas, volumes rápidos personalizáveis, metas manuais e registros por tipo, lembretes e históricos.

**Architecture:** Django modular + API REST + Next.js. Domínio `hydration`. Não criar serviços de versões futuras.
**Tech Stack:** PostgreSQL, Django REST, Next.js/TypeScript; infraestrutura e padrões em docs.
**Spec:** [RF-10](../docs/requirements/02-requisitos-funcionais.md), [RN-10](../docs/requirements/04-regras-de-negocio.md), [dicionário](../docs/database/02-dicionario.md), [API](../docs/api/01-contratos.md).
**Dependências:** 04,08. Ordem real em BACKLOG.md.

## Global Constraints
Titular obtido da sessão; deny-by-default; decimal string, UTC, migrations, testes sem dados reais, logs sanitizados, pt-BR; nenhuma IA/2FA/backup externo na V1. Não realizar deploy público sem gate documentado.

## Files (previsão; ajustar por ADR)
- Backend: `backend/apps/hydration/models.py`, `serializers.py`, `services.py`, `selectors.py`, `urls.py`, `views.py`, `tests/test_hydration.py` quando houver domínio de código.
- Frontend: `frontend/src/features/hydration/api.ts`, `schemas.ts`, `components/`; rotas: /hydration, /hydration/new, /hydration/settings.
- Contrato: `docs/api/openapi.json`, `docs/database/02-dicionario.md`, `PROGRESS.md`. Para tarefas infra, usar infrastructure/ e workflows, não criar app inútil.

## Interfaces e entidades
- `BeverageType`: id, created_at, updated_at, version, owner_id, name, is_plain_water, is_alcoholic
- `HydrationLog`: id, created_at, updated_at, version, owner_id, consumed_at, beverage_type_id, volume_ml, meal_item_id, notes, source, client_mutation_id
- `QuickVolume`: id, created_at, updated_at, version, owner_id, volume_ml, position
- API: hydration/types:CRUD,hydration/logs:CRUD,hydration/quick-volumes:CRUD,hydration/summary:GET.
- Relações com módulos posteriores são adicionadas apenas na tarefa do alvo (T12/T13); não criar migrations quebradas.
- Consumir owner-scoped selectors, serviço de documentos e jobs quando aplicável. Produzir DTO validado e sem campos internos.

## Review Focus / critérios específicos
- AC-10.1: Separar água pura de líquidos totais.
- AC-10.2: não representar álcool como hidratação recomendada.
- AC-10.3: volumes positivos.
- AC-10.4: bebida nutricional vinculada a refeição opcional para evitar dupla contabilização.

## Teste focal obrigatório adicional

- `test_water_separate`: 250 ml água + 150 ml café = 250 ml água pura e 400 ml líquidos totais; 0 ml rejeitado.
- Decisão de implementação: Usar volume_ml decimal; QuickVolume ordenável, bebida própria privada.

## Etapas verificáveis
- [ ] Ler RF/RN, dicionário, contratos e tarefas dependentes; conferir arquivos existentes, ADRs e git status. Registrar plano curto e eventual lacuna bloqueante.
- [ ] Escrever testes falhantes `test_hydration_acceptance_10` (separar por cenário): cada AC acima, input inválido/fronteira, titular A/B, reexecução quando aplicável. Para serviços/infra testar configuração e falha. Executar teste focal; confirmar falha esperada, não falha de ambiente.
- [ ] Criar/alterar modelos (BeverageType; HydrationLog; QuickVolume), migrations e constraints quando aplicável. Executar migration em DB vazio e atualizado; checar `makemigrations --check --dry-run`.
- [ ] Implementar serviço/seletores e validação de domínio; preservar transações, versão e idempotência. Rodar testes focais. Para T01/T29/T30 usar scripts/runbooks/CI no lugar de ORM.
- [ ] Implementar rotas/serializers do contrato (quando aplicável), erros comuns, autorização e paginação. Refinar propriedades de entrada obrigatórias e schemas das projeções em OpenAPI antes de codificar; adicionar teste de contrato.
- [ ] Construir telas listadas (quando aplicável), estados vazio/carregando/erro/offline, teclado, tema e filtros; usar mocks unicamente em testes.
- [ ] Testar integração Postgres e E2E para fluxo; executar `make lint`, `make test-backend`, `make test-frontend`, `make test-e2e` conforme targets da fundação; se ambiente não permite, registrar bloqueio não marcar concluído.
- [ ] Revisar AC e RNF, testar falha de rede, permissões, dados ausentes e acessibilidade; sem valores reais.
- [ ] Atualizar docs, changelog, matriz e PROGRESS com comandos/resultados e pendências; commit `feat(T10): hydration` somente após aceite; não alterar histórico git nem fazer push sem autorização.

## DoD
Todos ACs específicos e gates globais testados; sem regressão, sem TODO impeditivo, sem recurso futuro, sem dados privados nos logs, build executável. Estado de tarefa permanece bloqueado se qualquer verificação essencial falhar.
