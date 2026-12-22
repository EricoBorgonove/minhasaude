# Matriz de rastreabilidade

| RF | Regra | História/caso | Tarefa | Critério |
|---|---|---|---|---|
| RF-01 | RN-01 | US-01/UC-01 | T01 | AC-01.1–4 |
| RF-02 | RN-02 | US-02/UC-02 | T02 | AC-02.1–4 |
| RF-03 | RN-03 | US-03/UC-03 | T03 | AC-03.1–4 |
| RF-04 | RN-04 | US-04/UC-04 | T04 | AC-04.1–3 |
| RF-05 | RN-05 | US-05/UC-05 | T05 | AC-05.1–5 |
| RF-06 | RN-06 | US-06/UC-06 | T06 | AC-06.1–4 |
| RF-07 | RN-07 | US-07/UC-07 | T07 | AC-07.1–6 |
| RF-08 | RN-08 | US-08/UC-08 | T08 | AC-08.1–4 |
| RF-09 | RN-09 | US-09/UC-09 | T09 | AC-09.1–5 |
| RF-10 | RN-10 | US-10/UC-10 | T10 | AC-10.1–4 |
| RF-11 | RN-11 | US-11/UC-11 | T11 | AC-11.1–6 |
| RF-12 | RN-12 | US-12/UC-12 | T12 | AC-12.1–4 |
| RF-13 | RN-13 | US-13/UC-13 | T13 | AC-13.1–5 |
| RF-14 | RN-14 | US-14/UC-14 | T14 | AC-14.1–5 |
| RF-15 | RN-15 | US-15/UC-15 | T15 | AC-15.1–4 |
| RF-16 | RN-16 | US-16/UC-16 | T16 | AC-16.1–3 |
| RF-17 | RN-17 | US-17/UC-17 | T17 | AC-17.1–2 |
| RF-18 | RN-18 | US-18/UC-18 | T18 | AC-18.1–4 |
| RF-19 | RN-19 | US-19/UC-19 | T19 | AC-19.1–5 |
| RF-20 | RN-20 | US-20/UC-20 | T20 | AC-20.1–4 |
| RF-21 | RN-21 | US-21/UC-21 | T21 | AC-21.1–3 |
| RF-22 | RN-22 | US-22/UC-22 | T22 | AC-22.1–6 |
| RF-23 | RN-23 | US-23/UC-23 | T23 | AC-23.1–5 |
| RF-24 | RN-24 | US-24/UC-24 | T24 | AC-24.1–7 |
| RF-25 | RN-25 | US-25/UC-25 | T25 | AC-25.1–5 |
| RF-26 | RN-26 | US-26/UC-26 | T26 | AC-26.1–4 |
| RF-27 | RN-27 | US-27/UC-27 | T27 | AC-27.1–6 |
| RF-28 | RN-28 | US-28/UC-28 | T28 | AC-28.1–5 |
| RF-29 | RN-29 | US-29/UC-29 | T29 | AC-29.1–4 |
| RF-30 | RN-30 | US-30/UC-30 | T30 | AC-30.1–4 |

## Evidências de implementação

| Tarefa | Critério | Evidência |
|---|---|---|
| T01 | AC-01.1 subir stack limpa | `make test-compose-boot` (projeto isolado, volumes vazios) |
| T01 | AC-01.2 health 200 sem dados privados | `apps/core/tests/test_health.py`, `test_contract.py`, `frontend/e2e/home.spec.ts` |
| T01 | AC-01.3 serviços internos não publicados | `test_clean_compose_boot.sh` (config e `docker ps`), redes `internal: true` |
| T01 | AC-01.4 lint e testes passam | `make lint`, `make test-backend`, `make test-frontend`, `make test-e2e`, CI `.github/workflows/ci.yml` |
| T02 | AC-02.1 e-mail único normalizado | `accounts/tests/test_register_and_verify.py` (`test_account_boundaries_duplicate_email_any_casing`), constraint `user_email_ci_unique` |
| T02 | AC-02.2 não verificada não acessa saúde | `IsVerifiedUser` como permissão padrão; `test_unverified_user_can_log_in_but_not_access_health` e `test_verified_user_accesses_health_and_anonymous_gets_401` (rota-sonda) |
| T02 | AC-02.3 OAuth state/nonce/PKCE e sem vínculo por e-mail não verificado | `accounts/tests/test_oauth.py` (IdP sintético: state/nonce/PKCE, form_post Apple, `email_not_verified`, `account_exists_unverified`) |
| T02 | AC-02.4 sessão revogada perde acesso imediatamente | `test_account_boundaries_revoked_session_loses_access_immediately`; `frontend/e2e/accounts.spec.ts` (dois contextos) |
| T02 | Fronteira 18+ (2009-12-20 rejeitado, 2008-12-19 aceito em 2026-12-19) | `test_account_boundaries_age`; `frontend/src/features/accounts/schemas.test.ts` |
| T03 | AC-03.1 altura válida na data da medição | `profiles/tests/test_heights.py` (`test_profile_height_history`, `test_height_must_be_valid_on_measurement_date`, `test_patch_revalidates_against_birth_date`), `selectors.height_at`, check `height_record_range`; `frontend/e2e/profiles.spec.ts` (altura atual = medição mais recente) |
| T03 | AC-03.2 não inventar tipo sanguíneo | `test_first_access_creates_empty_profile_without_invented_data`, `test_blood_type_accepts_only_abo_rh_or_empty`, `test_blood_type_rejects_other_values`; E2E começa em "Não informado" |
| T03 | AC-03.3 dados opcionais não impedem uso | `test_first_access_creates_empty_profile_without_invented_data`, `test_empty_lists_are_valid`; `frontend/src/features/profiles/components/profile-form.test.tsx` |
| T03 | AC-03.4 dependentes não existem | `test_server_owned_and_nonexistent_fields_are_rejected` (`dependents`), sem modelo/rota de dependentes no `openapi.json` |
| T03 | Isolamento A/B em todas as rotas do perfil | `test_each_account_sees_only_its_own_profile`, `test_other_account_cannot_read_change_or_delete` (5 recursos), `test_height_at_ignores_other_accounts`, `test_server_fields_cannot_be_forged`; `profiles/tests/test_idempotency.py` (chave por titular) |
| T03 | `If-Match`, idempotência e conteúdo clínico fora de logs (ADR-013) | `test_patch_requires_if_match_and_rejects_stale_version`, `test_edit_requires_current_version`, `test_idempotency.py`, `test_clinical_content_is_not_logged` |
