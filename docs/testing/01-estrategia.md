# Testes e critérios globais
Pytest + pytest-django com PostgreSQL (não SQLite para constraints), factory sintética; Vitest/Testing Library; Playwright; carga via k6 ou ferramenta equivalente; testes de contrato OpenAPI. Proposta Make targets: make lint, make test-backend, make test-frontend, make test-e2e, make test-security, make test-load, make check, make restore-test. T01 cria targets reais e documenta; não inventar sucesso antes da execução.
## Matriz bloqueante
| Cenário | Resultado |
|---|---|
| A consulta/altera/exclui ID B inclusive filho, arquivo, job, agregação | 404, nenhum vazamento |
| staff tenta ler registro clínico | negado |
| sessão revogada / CSRF ausente | 401/403; nenhum efeito |
| replay de import/sync/dose/reminder | um efeito lógico; payload diferente 409 |
| registros próximos à meia-noite e timezone | agrupamento local correto |
| ausência de nutriente ou exame incompatível | desconhecido, sem zero/conversão falsa |
| PDF ativo, zip bomb, MIME falso, quota concorrente | rejeição/quarentena; sem URL |
| QR expirado/revogado | 404; no-store |
| logout offline e troca de usuário | pendências e keys removidas, sem vazamento |
| exclusão seguida de restore | tombstones aplicados antes de disponibilizar |
| CI rollback com migration incompatível | rollout bloqueado, sem perda automática |
| formulário inválido | erro de campo, valores mantidos |
| mobile 360 / tablet 768 / desktop 1440 e teclado | nenhuma ação inacessível; tema e contraste |
Evidências exigidas por tarefa: comando, resultado, número de testes e falhas, screenshot E2E se tela, diff de contrato, migration check, limitações. Cobertura proposta 80% de serviços de domínio, casos críticos obrigatórios. Performance com 20 usuários 10k registros sintéticos/conta, p95 por rota e jobs; revisar metas RNF-04.
