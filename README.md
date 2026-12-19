# Minha Saúde — pacote de Engenharia de Software
Especificação V1.0 para o Professor Érico Borgonove, destinada ao Claude Code no VS Code. **Não contém a aplicação implementada.** Extraia a pasta em um repositório vazio; abra no VS Code; revise escopo e segurança; use prompts/01-iniciar.md. T00 é planejamento, T01 começa a construção. Não execute o DDL de referência contra banco real.
## Navegação
- CLAUDE.md / AGENTS.md: regras permanentes.
- BACKLOG.md / PROGRESS.md: ordem e status.
- docs/requirements: visão, RF/RNF, regras, casos, roadmap futuro.
- docs/architecture, database, api: arquitetura, dicionário, DDL e OpenAPI preliminar.
- docs/design, security, testing, deployment: telas, PWA, LGPD, testes, Docker/CI/CD/backup.
- docs/diagrams: Mermaid e PlantUML editáveis. docs/adr: decisões.
- tasks: planos numerados e gates verificáveis.
## Primeira utilização
Abra terminal na raiz e inicie Claude Code conforme sua instalação. Cole o prompt de início e solicite T01 após revisar o pacote. T01 instalará/configurará a stack, não tente rodar docker compose ainda. Cada tarefa conclui serviço utilizável e registra provas; prossiga pela ordem explícita, não ordem lexicográfica.
## Limitações
Modelagem e contratos são baseline de projeto, não implementação nem certificação; refinamento de DTOs, validação de dependências, capacidade da VPS, credenciais OAuth, licenças nutricionais, revisão jurídica, teste de restauração e avaliação de segurança são necessários. Gate de lançamento público bloqueado por padrão até solução de riscos.
