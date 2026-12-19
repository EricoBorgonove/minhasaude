# ADR-008 — Nenhuma migration e nenhum app de autenticação na T01

- **Status:** aceito (aprovado pelo responsável em 19/12/2026, item I-1 do plano da T01)
- **Contexto:** a T02 exige usuário customizado antes da primeira migration. Se a T01 instalasse `django.contrib.auth`, `admin` ou `sessions` e rodasse `migrate`, a tabela `auth_user` nasceria no banco, e trocar `AUTH_USER_MODEL` depois exigiria apagar dados ou reescrever migrations já aplicadas, o que é proibido.
- **Decisão:** a T01 instala só `contenttypes`, DRF, drf-spectacular e `apps.core`, sem modelos e sem migrations. O DRF roda sem autenticação (`DEFAULT_AUTHENTICATION_CLASSES=[]`, `UNAUTHENTICATED_USER=None`) e com permissão padrão `IsAuthenticated`, ou seja, nega por padrão. O health check usa só `SELECT 1`.
- **Consequências:** a T02 adiciona `auth`/`sessions` junto com o `accounts.User` customizado na primeira migration. O teste `test_no_custom_user_or_auth_tables_before_t02` documenta a restrição e deve ser removido ou ajustado na T02.
