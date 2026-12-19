# T02 — Contas, autenticação e sessões Implementation Plan

> **Para agentes:** executar incrementalmente, com TDD e revisão; usar superpowers:executing-plans se disponível, sem depender da instalação dessa skill.

**Goal:** Cadastro público 18+, verificação de e-mail, recuperação de senha, login por e-mail, Google e Apple, logout, lista e revogação de sessões.

**Architecture:** Django modular + API REST + Next.js. Domínio `accounts`. Não criar serviços de versões futuras.
**Tech Stack:** PostgreSQL, Django REST, Next.js/TypeScript; infraestrutura e padrões em docs.
**Spec:** [RF-02](../docs/requirements/02-requisitos-funcionais.md), [RN-02](../docs/requirements/04-regras-de-negocio.md), [dicionário](../docs/database/02-dicionario.md), [API](../docs/api/01-contratos.md).
**Dependências:** 01. Ordem real em BACKLOG.md.

## Global Constraints
Titular obtido da sessão; deny-by-default; decimal string, UTC, migrations, testes sem dados reais, logs sanitizados, pt-BR; nenhuma IA/2FA/backup externo na V1. Não realizar deploy público sem gate documentado.

## Files (previsão; ajustar por ADR)
- Backend: `backend/apps/accounts/models.py`, `serializers.py`, `services.py`, `selectors.py`, `urls.py`, `views.py`, `tests/test_accounts.py` quando houver domínio de código.
- Frontend: `frontend/src/features/accounts/api.ts`, `schemas.ts`, `components/`; rotas: /login, /register, /verify, /forgot-password, /reset-password, /settings/sessions.
- Contrato: `docs/api/openapi.json`, `docs/database/02-dicionario.md`, `PROGRESS.md`. Para tarefas infra, usar infrastructure/ e workflows, não criar app inútil.

## Interfaces e entidades
- `User`: id, created_at, updated_at, version, email, password_hash, birth_date, is_active, email_verified_at, locale, timezone, role
- `SocialIdentity`: id, created_at, updated_at, version, provider, subject, user_id
- `UserSession`: id, created_at, updated_at, version, user_id, session_key_hash, device_label, last_seen_at, expires_at, revoked_at
- `PrivacyAcceptance`: id, created_at, updated_at, version, user_id, document_version, purpose, accepted_at, revoked_at
- API: auth/register:POST,auth/verify-email:POST,auth/login:POST,auth/logout:POST,auth/password/forgot:POST,auth/password/reset:POST,auth/oauth/{provider}/start:GET,auth/oauth/{provider}/callback:GET,auth/me:GET,auth/sessions:GET,auth/sessions/{id}/revoke:POST.
- Relações com módulos posteriores são adicionadas apenas na tarefa do alvo (T12/T13); não criar migrations quebradas.
- Consumir owner-scoped selectors, serviço de documentos e jobs quando aplicável. Produzir DTO validado e sem campos internos.

## Review Focus / critérios específicos
- AC-02.1: E-mail único normalizado.
- AC-02.2: conta não verificada não acessa saúde.
- AC-02.3: OAuth state/nonce/PKCE conforme provedor, não vincular contas por e-mail não verificado.
- AC-02.4: sessão revogada perde acesso imediatamente.

## Teste focal obrigatório adicional

- `test_account_boundaries`: Nascimento 2009-12-20 em 2026-12-19 → cadastro rejeitado; 2008-12-19 → permitido; email duplicado com casing diferente → rejeitado; revogar sessão B → B não acessa /auth/me.
- Decisão de implementação: Implementar CustomUser antes da primeira migration; sessões server-side. Google/Apple podem ser testados com provider mock nos testes e credenciais externas faltantes devem ficar explicitamente indisponíveis, sem login simulado em produção.

## Etapas verificáveis
- [ ] Ler RF/RN, dicionário, contratos e tarefas dependentes; conferir arquivos existentes, ADRs e git status. Registrar plano curto e eventual lacuna bloqueante.
- [ ] Escrever testes falhantes `test_accounts_acceptance_02` (separar por cenário): cada AC acima, input inválido/fronteira, titular A/B, reexecução quando aplicável. Para serviços/infra testar configuração e falha. Executar teste focal; confirmar falha esperada, não falha de ambiente.
- [ ] Criar/alterar modelos (User; SocialIdentity; UserSession; PrivacyAcceptance), migrations e constraints quando aplicável. Executar migration em DB vazio e atualizado; checar `makemigrations --check --dry-run`.
- [ ] Implementar serviço/seletores e validação de domínio; preservar transações, versão e idempotência. Rodar testes focais. Para T01/T29/T30 usar scripts/runbooks/CI no lugar de ORM.
- [ ] Implementar rotas/serializers do contrato (quando aplicável), erros comuns, autorização e paginação. Refinar propriedades de entrada obrigatórias e schemas das projeções em OpenAPI antes de codificar; adicionar teste de contrato.
- [ ] Construir telas listadas (quando aplicável), estados vazio/carregando/erro/offline, teclado, tema e filtros; usar mocks unicamente em testes.
- [ ] Testar integração Postgres e E2E para fluxo; executar `make lint`, `make test-backend`, `make test-frontend`, `make test-e2e` conforme targets da fundação; se ambiente não permite, registrar bloqueio não marcar concluído.
- [ ] Revisar AC e RNF, testar falha de rede, permissões, dados ausentes e acessibilidade; sem valores reais.
- [ ] Atualizar docs, changelog, matriz e PROGRESS com comandos/resultados e pendências; commit `feat(T02): accounts` somente após aceite; não alterar histórico git nem fazer push sem autorização.

## DoD
Todos ACs específicos e gates globais testados; sem regressão, sem TODO impeditivo, sem recurso futuro, sem dados privados nos logs, build executável. Estado de tarefa permanece bloqueado se qualquer verificação essencial falhar.
