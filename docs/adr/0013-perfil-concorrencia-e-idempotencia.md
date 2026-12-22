# ADR-013 — Perfil de saúde, concorrência otimista e idempotência (T03)

- **Status:** aceito para implementação (T03), aguardando aceite final da tarefa
- **Contexto:** a T03 cria as primeiras rotas com dados de saúde. O contrato preliminar trazia `If-Match` e `Idempotency-Key` sem regra de execução, listas sem envelope final e enums abertos. O responsável aprovou as decisões D1–D8 em 21/12/2026 ("Autorizado, pode iniciar a T03 com D1 a D8").

## Decisões do responsável (D1–D8)

1. **D1 — peso fora do perfil:** o perfil não tem peso; a altura é histórica (`height_record`). O peso chega com as medições da T05, e o IMC usa a altura vigente na data da medição (`selectors.height_at`).
2. **D2 — tipos de histórico clínico:** `surgery`, `family_history`, `hospitalization`, `other`. Somente `family_history` aceita data anterior ao nascimento.
3. **D3 — enums:**
   - Condição: `status` = `active` (padrão), `controlled` ou `resolved`.
   - Alergia: `severity` = `mild`, `moderate`, `severe` ou nulo. A tela mostra o aviso de que o registro não garante segurança e orienta procurar atendimento (SAMU 192).
   - Sem diagnóstico ou recomendação clínica.
4. **D4 — `If-Match` obrigatório** em `PATCH` e `DELETE` de recursos versionados. A falta do cabeçalho gera `400 if_match_required`; uma versão divergente, `409 version_conflict`. Aceita `"n"`, `W/"n"` ou `n`. As respostas de leitura e escrita trazem `ETag: "n"`. A verificação ocorre sob `select_for_update`.
5. **D5 — `Idempotency-Key` genérico** (`apps/core/idempotency.py`):
   - O cabeçalho é opcional nos `POST` de criação e deve ser um UUID (`400 idempotency_key_invalid`).
   - O registro (`idempotency_record`) é por titular e chave. Guarda a impressão SHA-256 de método, caminho e corpo e a resposta 2xx.
   - A repetição dentro de 24 h devolve a resposta original com `Idempotent-Replayed: true`. A mesma chave com outro corpo gera `409 idempotency_conflict`. Erros não são guardados.
   - A tarefa Celery beat diária `core.purge_idempotency_records` apaga os registros expirados.
6. **D6 — `owner_id` nunca é exposto** nem aceito. Campos desconhecidos ou somente-leitura no corpo (`owner`, `owner_id`, `id`, `version`, `birth_date`, `current_height_cm` etc.) geram `400` com "Campo não permitido." (`RejectUnknownFieldsMixin`).
7. **D7 — barra de navegação mínima:**
   - Grupo de rotas `(app)` com `AppShell` (Perfil, Histórico, Contatos, Sessões, Sair). O destino padrão após o login passa a ser `/profile`, no frontend e no OAuth (`safe_next`).
   - A T04 substitui a barra pelo shell completo.
8. **D8 — contatos de emergência:** máximo de 10 por titular (`409 emergency_contact_limit`, contado sob bloqueio das linhas do titular). Telefone com 8 a 15 dígitos (aceita `+`, espaços, parênteses, ponto e hífen). A tela traz o aviso de consentimento do contato.

## Decisões técnicas

1. **`OwnedResourceViewSet`** (`apps/core/resources.py`) é a base de todo recurso do titular:
   - a consulta parte sempre de `Model.objects.for_owner(request.user)`, e o titular vem da sessão no `save(owner=...)`;
   - um objeto de outro titular responde `404`, igual a um inexistente;
   - a permissão padrão continua `IsVerifiedUser`.
2. **Paginação por cursor** (`OpaqueCursorPagination`): envelope `{results, next}`; `next` é um cursor opaco; `limit` vai de 1 a 100 (padrão 50), e fora disso a resposta é `400`. A altura aceita `from` (inclusivo) e `to` (exclusivo) em `measured_at`; datas inválidas geram `400`.
3. **Perfil 1:1 criado sob demanda** no primeiro `GET /profile` (`ensure_profile`, tolerante a corrida). `birth_date` vem da conta e é somente leitura. `current_height_cm` é derivada, não armazenada.
4. **Decimais como string** (`"175.0"`), com 1 casa e faixa de 50,0 a 272,0 cm. A data da medição não pode estar no futuro (tolerância de 5 min) nem antes do nascimento, no fuso do titular.
5. **Contrato refinado a partir da implementação:**
   - O `openapi.json` substitui os esquemas preliminares `*Input` e as listas sem envelope por `*Page` `{results, next}`. Os `operationId` são estáveis (`get_heights`, `post_heights`, `patch_heights_id`…).
   - `test_contract.py` compara as operações e os códigos de resposta.
6. **Limite de login ajustável só no E2E:** `THROTTLE_RATE_LOGIN` (padrão `10/min`), definido como `120/min` apenas em `compose.e2e.yaml`. No E2E, todos os navegadores de teste saem do mesmo IP; o limite real continua coberto por teste unitário. Produção e dev não definem a variável.
7. **Testes compartilhados:** `apps/core/testing.py` (`CsrfClient` com CSRF, `If-Match` e `Idempotency-Key`) e as fixtures `owner` e `intruder` em `backend/conftest.py`, para o isolamento A/B de todo recurso novo.

## Consequências

- Recursos de saúde futuros (T05 em diante) herdam `OwnedResourceViewSet`, a idempotência e o `If-Match` sem reimplementar. Cada um precisa de teste A/B próprio.
- Clientes devem guardar `version` e reenviá-la em `If-Match`. O frontend recarrega o registro e avisa o titular em caso de `409 version_conflict`.
- A tabela `idempotency_record` guarda o corpo da resposta (pode conter texto clínico do próprio titular) por até 24 h. Ela segue as mesmas regras de acesso e backup do banco, e o conteúdo não vai para logs.
