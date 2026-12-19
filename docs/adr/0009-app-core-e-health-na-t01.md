# ADR-009 — App `core` no lugar de `foundation`; health checks na T01

- **Status:** aceito (itens I-2 e I-3 do plano da T01)
- **Contexto:** a T01 previa um app `foundation` sem modelos e, ao mesmo tempo, mandava evitar apps vazias. Os endpoints `health/live` e `health/ready` aparecem no OpenAPI como da T29, mas o AC-01.2 e o `test_clean_compose_boot` da T01 dependem deles.
- **Decisão:** criar `backend/apps/core` só com código de uso imediato: health checks, envelope de erro `{code,message,field_errors,request_id}`, middleware de `request_id`, cabeçalhos de segurança da API, logs JSON sanitizados e o comando `seed_dev`, que se recusa a rodar fora de `DEBUG`. O contrato de `/health/*` foi refinado em `docs/api/openapi.json`, com `tags` T01 e T29.
- **Consequências:** a T29 pode acrescentar dependências ao `ready` (Redis, MinIO) e heartbeat do `celery_beat`. As tarefas de domínio registram seus seeders em `SEEDERS`.
