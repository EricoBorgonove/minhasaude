# ADR-012 — Contas, autenticação e sessões (T02)

- **Status:** aceito para implementação (T02), aguardando aceite final da tarefa
- **Contexto:** o contrato preliminar listava 11 rotas de `auth/*` sem esquemas finais. O responsável decidiu em 21/12/2026: (d1) login completo por e-mail e senha, Google e Apple; (d3) envio pelo Mailu já existente, remetente `naoresponda@borgonove.com`; (d4) cadastro aberto; (d6) rede de saída para SMTP e OIDC.

## Decisões

1. **Contrato refinado a partir da implementação** (`infrastructure/scripts/refine_openapi.py`, teste `test_contract.py`):
   - rotas adicionadas: `GET /auth/providers` (provedores disponíveis, `registration_open`, `privacy_version`; também entrega o cookie CSRF), `POST /auth/verify-email/resend`, `GET /auth/oauth/pending` e `POST /auth/oauth/{provider}/callback` (form_post da Apple);
   - `POST /auth/login` e `GET /auth/me` devolvem o esquema `Me` (substitui o preliminar `AuthSession`); a redefinição usa o campo `new_password`; a lista de sessões usa o envelope `{results, next}`;
   - `POST /auth/register` exige `birth_date`, `privacy_version` (versão vigente) e `health_data_consent=true`. `email` e `password` são dispensados apenas quando há cadastro OAuth pendente na sessão.
2. **Cadastro aberto (d4):** `.env.example` traz `REGISTRATION_OPEN=true`. O padrão no código e no `compose.prod.yaml` continua `false`, por isso abrir é sempre uma decisão explícita de ambiente. A abertura pública em produção continua sujeita ao gate de deploy e à revisão jurídica do aviso de privacidade.
3. **E-mail (d3):** SMTP do Mailu (`SMTP_HOST`, porta 465 com SSL). `SMTP_PASSWORD` existe somente no `.env` local ou do servidor, nunca no repositório nem no chat. O envio é uma tarefa Celery que recebe apenas o ID do usuário e é disparada após o commit. Os testes usam o backend em memória. O E2E usa o Mailpit (`compose.e2e.yaml`), que nunca entra em dev ou produção. Os textos dos e-mails não contêm dados de saúde.
4. **Rede `egress` (d6):** rede Docker não interna, separada da `edge`. Participam somente o `backend` (troca de código e JWKS OIDC) e o `celery_worker` (SMTP). Nenhuma porta é publicada.
5. **OAuth/OIDC:**
   - Google usa authorization code + PKCE S256 + `state` + `nonce`. Apple usa `response_mode=form_post`, `state` + `nonce` e `client_secret` JWT ES256 assinado com a chave da conta de desenvolvedor.
   - O estado do fluxo fica no cookie assinado `ms_oauth_flow` (HttpOnly, Secure, SameSite=None, path `/api/v1/auth/oauth/`, 10 min), necessário para o POST cross-site da Apple. O callback POST não usa CSRF: a proteção vem de `state` e `nonce`.
   - O `id_token` é validado com JWKS (cache de 1 h) quanto a `iss`, `aud`, `exp`, `iat` e `nonce`.
   - A vinculação a uma conta existente só ocorre quando o provedor confirma o e-mail **e** a conta local já está verificada. Caso contrário, o retorno é `email_not_verified` ou `account_exists_unverified` (AC-02.3).
   - Uma conta nova via provedor exige concluir o cadastro (nascimento e aceites) em até 15 min. Um provedor sem credenciais aparece como indisponível, nunca com login simulado.
6. **Sessões:** sessões Django no banco mais o registro `UserSession` com o hash SHA-256 da chave. O middleware confere revogação e expiração a cada requisição (AC-02.4). A validade é de 7 dias. A redefinição de senha revoga todas as sessões.
7. **Abuso e enumeração:** cadastro e "esqueci a senha" dão respostas idênticas, existindo a conta ou não (quem já tem conta recebe um e-mail de aviso). O bloqueio de login ocorre após 10 falhas em 15 min por e-mail. Há limites por IP para login, cadastro, tokens e OAuth, e por e-mail para a redefinição.
8. **Tokens de e-mail:** assinados (`django.core.signing`) e vinculados a um hash do estado da conta. Por isso ficam inválidos após o uso (verificação ou troca de senha). Validade: 24 h para verificação e 1 h para redefinição. O frontend remove o token da URL assim que o lê.
9. **Migrations:** serviço `migrate` de execução única. Em dev e E2E roda automaticamente antes de backend e worker. Em produção fica sob o perfil `migrate` e é executado manualmente após o backup pré-migration (`docs/deployment/02-cicd.md`).
10. **Privacidade:** a versão do aviso fica em `PRIVACY_POLICY_VERSION` (preliminar `2026-12-21-preliminar`). Cada cadastro gera dois `PrivacyAcceptance` (`terms_privacy` e `health_data`). O texto de `/privacidade` é preliminar e está pendente de revisão jurídica.
11. **Maioridade:** 18 anos completos, calculados no fuso `America/Sao_Paulo`. O frontend valida as mesmas fronteiras, mas o servidor é a autoridade.

## Consequências

- O dicionário passa a refletir as colunas do Django: `password` (hash Argon2id) no lugar de `password_hash`, mais `last_login`, herdada de `AbstractBaseUser`.
- Para ativar Google ou Apple, as credenciais devem ser cadastradas no `.env` do servidor e as URIs de retorno registradas nos consoles: `{PUBLIC_BASE_URL}/api/v1/auth/oauth/{google|apple}/callback`.
- `IsVerifiedUser` é a permissão padrão da API. Rotas de conta que precisam funcionar sem verificação declaram `IsAuthenticated` explicitamente.
