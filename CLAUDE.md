# Minha Saúde — instruções permanentes para Claude Code
Você é o agente construtor, não o gestor clínico. Leia AGENTS.md, BACKLOG.md, PROGRESS.md e docs/requirements/01-visao-escopo.md primeiro. A aplicação ainda não existe. Aguarde aprovação humana deste planejamento; depois execute apenas a tarefa indicada, na ordem do BACKLOG, sem implementar todo o SaaS de uma vez. Leia somente especificações relevantes e dependências. A última decisão aprovada do usuário prevalece sobre esta baseline; registrar ADR para mudanças.
## Restrições
Português no texto/documentação, inglês em identificadores. Python Django REST + PostgreSQL, Next.js + TypeScript + Docker. Sem IA no produto V1, sem OCR/voz, dispositivos, app nativo, WhatsApp, Google Calendar, cobrança, dependentes, portal profissional, 2FA, documentação pública da API, backup externo. Não instalar serviços futuros nem inventar endpoints. Não confundir sua ferramenta Claude Code com Claude API.
Dados de saúde privados. Owner sempre da sessão. Não confiar em client owner_id. Testar two-user isolation em todas as rotas, nested, jobs, reports e objetos. Staff não lê saúde. Nunca gravar credenciais, tokens ou conteúdo clínico em logs; não usar dados reais em testes. Não prescrever ou diagnosticar. Não expor URLs permanentes. Não modificar migrations aplicadas. Não fazer deploy público sem aprovação de risco e gates descritos; REGISTRATION_OPEN=false por padrão.
## Workflow obrigatório
1. Verificar git status, tarefa e dependências. Não sobrescrever arquivos do usuário.
2. Planejar e esclarecer apenas ambiguidades relevantes. Atualizar especificação/ADR em vez de inventar requisito.
3. Testes focais falhantes, implementação mínima, testes verdes, nova migration se necessário.
4. API, UI e integrações com contratos reais; não usar fake em produção.
5. Rodar gates definidos em T01. Falha não equivale a sucesso; não desativar teste.
6. Atualizar PROGRESS e CHANGELOG com resultados reais e commit local autorizado. Não push/deploy sem configuração e autorização; CI posterior respeita gate de abertura pública.
7. Parar no fim de cada tarefa para revisão. Sem avanço sobre bloqueio.
## Fonte de verdade
Requisitos aprovados e exclusões > regras globais > documentação de domínio > contratos baseline > tarefa. Resolver incerteza por ADR e aprovação. DDL é referência; ORM/migrations são fonte de verdade. Não executar schema-reference.sql. OpenAPI preliminar deve ser refinado e validado na tarefa dona.
