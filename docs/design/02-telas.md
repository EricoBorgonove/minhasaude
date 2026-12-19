# Inventário de telas

Todas as telas exigem estados vazio/carregando/erro/sessão expirada, label, validação acessível e responsividade; respeitar escopo da tarefa.

## T01 — Fundação do repositório
**Rotas:** Página inicial pública e estado de indisponibilidade.

**Conteúdo e ações:** Criar monorepo backend/frontend, compose de desenvolvimento, settings por ambiente, Makefile, lockfiles, health checks, CI básica e dados sintéticos.

**Validações e estados especiais:** Subir stack limpa; health retorna 200 sem dados privados; serviços internos não publicados; lint e testes passam.

**Navegação:** voltar à lista sem perder filtros; sucesso atualiza query e mostra confirmação; erro preserva entrada.


## T02 — Contas, autenticação e sessões
**Rotas:** /login, /register, /verify, /forgot-password, /reset-password, /settings/sessions.

**Conteúdo e ações:** Cadastro público 18+, verificação de e-mail, recuperação de senha, login por e-mail, Google e Apple, logout, lista e revogação de sessões.

**Validações e estados especiais:** E-mail único normalizado; conta não verificada não acessa saúde; OAuth state/nonce/PKCE conforme provedor, não vincular contas por e-mail não verificado; sessão revogada perde acesso imediatamente.

**Navegação:** voltar à lista sem perder filtros; sucesso atualiza query e mostra confirmação; erro preserva entrada.


## T03 — Perfil e histórico de saúde
**Rotas:** /profile, /profile/history, /profile/emergency-contacts.

**Conteúdo e ações:** Perfil com nome, nascimento (conta), altura histórica, peso inicial derivado, tipo sanguíneo, alergias, condições, histórico familiar, cirurgias e contatos de emergência. Exportar ficha PDF na tarefa 26.

**Validações e estados especiais:** Altura válida na data da medição; não inventar tipo sanguíneo; dados opcionais não impedem uso; dependentes não existem.

**Navegação:** voltar à lista sem perder filtros; sucesso atualiza query e mostra confirmação; erro preserva entrada.


## T04 — Design system, navegação e dashboard
**Rotas:** /dashboard, /dashboard/edit, /settings/appearance; modal de registro rápido.

**Conteúdo e ações:** Layout responsivo claro/escuro, registro rápido global, widgets configuráveis: selecionar, reordenar, redimensionar por breakpoint; persistir preferências.

**Validações e estados especiais:** Widgets indisponíveis não simulam valor; dados fictícios só em seed dev; layout acessível por teclado e sem arrastar obrigatório.

**Navegação:** voltar à lista sem perder filtros; sucesso atualiza query e mostra confirmação; erro preserva entrada.


## T05 — Peso e composição corporal
**Rotas:** /body, /body/new, /body/history, /body/photos, /body/compare.

**Conteúdo e ações:** Peso, gordura %, massa muscular kg e %, gordura visceral com escala/aparelho declarado, massa óssea, água %, circunferência abdominal, medidas personalizadas, TMB estimada ou informada, fotos privadas e comparação, médias e evolução.

**Validações e estados especiais:** IMC = kg/(altura em m)^2 quando altura válida; TMB apenas com método e entradas explícitos, sem meta calórica sugerida; percentuais 0–100; não comparar escala visceral incompatível; fotos via Documents (tarefa 09).

**Navegação:** voltar à lista sem perder filtros; sucesso atualiza query e mostra confirmação; erro preserva entrada.


## T06 — Glicemia
**Rotas:** /glucose, /glucose/new, /glucose/history.

**Conteúdo e ações:** Medições manuais, retroativas, por contexto (jejum, pré/pós cada refeição, antes de dormir, madrugada, pré/pós exercício, aleatória); tempo pós-refeição, sintomas, observações, HbA1c consultada em exames.

**Validações e estados especiais:** mg/dL canônico, conservar valor/unidade original em importação; não converter sem método validado; múltiplos registros/dia; limites por contexto cadastrados pelo usuário/profissional, não diagnóstico.

**Navegação:** voltar à lista sem perder filtros; sucesso atualiza query e mostra confirmação; erro preserva entrada.


## T07 — Pressão arterial e sinais vitais
**Rotas:** /vitals, /vitals/new, /vitals/history.

**Conteúdo e ações:** Sistólica/diastólica, pulso, saturação, temperatura; braço, postura, repouso, exercício, horário e sintomas. Gráficos e relatórios.

**Validações e estados especiais:** Pressão par obrigatório; sistólica inferior à diastólica requer conferência sem corrigir; SpO2 0–100; temperatura °C; pulso bpm; indicadores independentes podem ser registrados separadamente.

**Navegação:** voltar à lista sem perder filtros; sucesso atualiza query e mostra confirmação; erro preserva entrada.


## T08 — Metas e limites individuais
**Rotas:** /goals, /goals/new, /settings/thresholds.

**Conteúdo e ações:** Metas de peso, indicadores, atividade e nutrição manuais; valor inicial, desejado, unidade, prazo, histórico; limites de alertas específicos por indicador/contexto.

**Validações e estados especiais:** Metas não prescritas pelo sistema; limites sem padrão clínico inventado; revisão e vigência; ausência de limite não implica normalidade.

**Navegação:** voltar à lista sem perder filtros; sucesso atualiza query e mostra confirmação; erro preserva entrada.


## T09 — Documentos privados
**Rotas:** /documents, /documents/upload, /documents/{id}.

**Conteúdo e ações:** Upload de PDF e imagem, receitas, laudos, comprovantes e fotos; vincular aos módulos, visualizar em ambiente seguro, quota por usuário, download temporário. Sem OCR ou análise automática.

**Validações e estados especiais:** MinIO privado; validar magic bytes, MIME, extensão, tamanho, quarentena e scan; arquivo inconclusivo não fica disponível; download autorizado e auditado; exclusão conforme vínculos e política.

**Navegação:** voltar à lista sem perder filtros; sucesso atualiza query e mostra confirmação; erro preserva entrada.


## T10 — Hidratação
**Rotas:** /hydration, /hydration/new, /hydration/settings.

**Conteúdo e ações:** Água e todas as bebidas, volumes rápidos personalizáveis, metas manuais e registros por tipo, lembretes e históricos.

**Validações e estados especiais:** Separar água pura de líquidos totais; não representar álcool como hidratação recomendada; volumes positivos; bebida nutricional vinculada a refeição opcional para evitar dupla contabilização.

**Navegação:** voltar à lista sem perder filtros; sucesso atualiza query e mostra confirmação; erro preserva entrada.


## T11 — Catálogo nutricional
**Rotas:** /foods, /foods/new, /foods/barcode, /admin/food-sources.

**Conteúdo e ações:** Catálogo versionado, todas as bases tecnicamente compatíveis e licenciadas (TACO, TBCA, USDA, Open Food Facts candidatas); alimentos próprios privados, medidas caseiras e consulta por código de barras com fallback manual.

**Validações e estados especiais:** Licença/proveniência por fonte, não importar sem validação; valores desconhecidos = null; nutrientes por base declarada (100g/100ml); densidade explícita para conversão; códigos preservam zeros iniciais; consulta externa não envia dados de saúde.

**Navegação:** voltar à lista sem perder filtros; sucesso atualiza query e mostra confirmação; erro preserva entrada.


## T12 — Diário alimentar
**Rotas:** /nutrition, /nutrition/new, /nutrition/favorites, /nutrition/goals.

**Conteúdo e ações:** Refeições manuais e código de barras, tipos personalizáveis, favoritos, cópia de refeição, registro de energia, macros, fibras, açúcares, gorduras específicas, sódio, vitaminas, minerais e outros nutrientes disponíveis. Restrições e intolerâncias.

**Validações e estados especiais:** Snapshot de nutrientes e fonte por item; alteração de catálogo não muda passado; total parcial indica incompletude; alergia aviso de limitação, não garantia de segurança.

**Navegação:** voltar à lista sem perder filtros; sucesso atualiza query e mostra confirmação; erro preserva entrada.


## T13 — Receitas e planejamento alimentar
**Rotas:** /recipes, /recipes/new, /meal-plan.

**Conteúdo e ações:** Receitas com ingredientes, quantidades, rendimento, porções, preparo, foto opcional; cardápio semanal manual e reutilizável, registrar consumo a partir do plano.

**Validações e estados especiais:** Plano não contabiliza consumo; rendimento e porções positivos; snapshot quando registrar; sem geração IA; lista de compras não aprovada.

**Navegação:** voltar à lista sem perder filtros; sucesso atualiza query e mostra confirmação; erro preserva entrada.


## T14 — Medicamentos e suplementos
**Rotas:** /medications, /medications/new, /medications/today, /medications/{id}/stock.

**Conteúdo e ações:** Tratamentos contínuos, temporários e conforme necessidade; princípio ativo, concentração, via, prescrição, agenda fixa ou intervalo, tomado/atrasado/esquecido/não tomado, histórico, estoque e reposição.

**Validações e estados especiais:** Versionar tratamentos por vigência; confirmação de administração e movimento estoque na mesma transação; reversão auditável; não sugerir mudar ou compensar doses; não estimar término se consumo imprevisível.

**Navegação:** voltar à lista sem perder filtros; sucesso atualiza query e mostra confirmação; erro preserva entrada.


## T15 — Exames laboratoriais
**Rotas:** /labs, /labs/new, /labs/{id}, /labs/trends.

**Conteúdo e ações:** Catálogo de exames e parâmetros extensível, registro manual numérico, qualitativo, texto e censurado; valores de referência por laboratório/método/material, coleta e liberação, PDF/foto original, séries compatíveis e HbA1c.

**Validações e estados especiais:** Preservar resultado original; conversões versionadas validadas, não mesclar métodos incompatíveis; ligação HbA1c ao dashboard sem copiar; não diagnosticar.

**Navegação:** voltar à lista sem perder filtros; sucesso atualiza query e mostra confirmação; erro preserva entrada.


## T16 — Consultas e histórico clínico
**Rotas:** /appointments, /appointments/new, /appointments/{id}.

**Conteúdo e ações:** Consultas, retorno, profissional meramente referencial, especialidade, local, presencial/teleconsulta, anotações, encaminhamentos, exames e prescrições relacionados.

**Validações e estados especiais:** Agendamento/realizada/cancelada/remarcada; não conceder login ou acesso ao profissional; vínculos apenas do proprietário.

**Navegação:** voltar à lista sem perder filtros; sucesso atualiza query e mostra confirmação; erro preserva entrada.


## T17 — Vacinação
**Rotas:** /vaccination, /vaccination/new.

**Conteúdo e ações:** Doses retroativas, lote, fabricante, local, comprovante e próxima data informada.

**Validações e estados especiais:** Não certificar esquema completo; data de próxima dose informada, não gerada como recomendação clínica.

**Navegação:** voltar à lista sem perder filtros; sucesso atualiza query e mostra confirmação; erro preserva entrada.


## T18 — Diário de sintomas
**Rotas:** /symptoms, /symptoms/new, /symptoms/history.

**Conteúdo e ações:** Tipo, início, final/duração, intensidade percebida, localização, contexto, fatores, associados, recorrência e observações.

**Validações e estados especiais:** Intensidade 0–10; fim >= início; em curso permitido; não diagnosticar ou triar automaticamente.

**Navegação:** voltar à lista sem perder filtros; sucesso atualiza query e mostra confirmação; erro preserva entrada.


## T19 — Atividades físicas e treinos
**Rotas:** /activities, /workouts, /workouts/{id}/execute, /workouts/progress.

**Conteúdo e ações:** Catálogo de modalidades e exercícios e itens próprios; passos, duração, distância, calorias informadas/estimadas, pulso, intensidade; fichas reutilizáveis, séries, repetições, cargas, descanso, histórico de execução.

**Validações e estados especiais:** Treino planejado separado do realizado; cada série independente; distância, carga e duração não negativas; indicar estimativa e método; sem prescrição de treino.

**Navegação:** voltar à lista sem perder filtros; sucesso atualiza query e mostra confirmação; erro preserva entrada.


## T20 — Sono e bem-estar emocional
**Rotas:** /sleep, /sleep/new, /wellness, /wellness/journal.

**Conteúdo e ações:** Sono principal, cochilos, adormecer e acordar, interrupções, qualidade, energia ao despertar; humor, estresse, ansiedade percebida, energia e diário privado.

**Validações e estados especiais:** Calcular duração líquida por instantes, atravessar meia-noite; interrupções dentro do sono sem sobreposição; escalas subjetivas 0–10 e humor 1–5; sem REM estimado ou diagnóstico.

**Navegação:** voltar à lista sem perder filtros; sucesso atualiza query e mostra confirmação; erro preserva entrada.


## T21 — Calendário e linha do tempo
**Rotas:** /calendar, /timeline.

**Conteúdo e ações:** Calendário interno de compromissos e registros; linha do tempo cronológica de todos os módulos com filtros, períodos e link ao original.

**Validações e estados especiais:** Projetar dados originais, não duplicar entidade clínica; paginação por occurred_at,id; datas futuras distinguem planejado de registrado.

**Navegação:** voltar à lista sem perder filtros; sucesso atualiza query e mostra confirmação; erro preserva entrada.


## T22 — Lembretes e notificações
**Rotas:** /reminders, /notifications, /settings/notifications.

**Conteúdo e ações:** Predefinidos e personalizados; horário, intervalo, recorrência, fuso, dias, modo silencioso, adiar; canais in-app, Web Push e SMTP; alertas por limites individuais; resumos diário/semanal/mensal.

**Validações e estados especiais:** Celery Beat + worker; chaves idempotentes por ocorrência/canal; modo silencioso posterga canais não urgentes; mensagens externas sem conteúdo clínico; push não garantido; sem IA.

**Navegação:** voltar à lista sem perder filtros; sucesso atualiza query e mostra confirmação; erro preserva entrada.


## T23 — Ficha de emergência e compartilhamento
**Rotas:** /emergency, /sharing, /share/{token}, /emergency/{token}.

**Conteúdo e ações:** Ficha interna/PDF e QR revogável com campos escolhidos; links temporários para relatório/indicadores selecionados, validade e revogação.

**Validações e estados especiais:** Token aleatório forte, hash em DB, expiração e revogação verificadas a cada acesso; snapshot mínimo; no-store/noindex/no-referrer; sem navegação clínica; avisar dados auto informados.

**Navegação:** voltar à lista sem perder filtros; sucesso atualiza query e mostra confirmação; erro preserva entrada.


## T24 — Importação e exportação
**Rotas:** /data/import, /data/import/{id}, /data/export.

**Conteúdo e ações:** CSV, XLSX, JSON com modelo por módulo, mapeamento, prévia, erros linha a linha, confirmação, deduplicação e processamento assíncrono; exportação CSV/XLSX/JSON/ZIP incluindo originais, manifesto e expiração. PDF em reports.

**Validações e estados especiais:** Não executar fórmulas/macros; limitar tamanho e descompressão; neutralizar CSV injection; checksum e chave idempotente; transações por lote; sem dados de terceiros; download autenticado temporário.

**Navegação:** voltar à lista sem perder filtros; sucesso atualiza query e mostra confirmação; erro preserva entrada.


## T25 — Estatísticas, correlações e tendências
**Rotas:** /analytics, /analytics/compare.

**Conteúdo e ações:** Períodos personalizados, média, mediana, dispersão, média móvel, tendência linear, Pearson/Spearman/Kendall, correlação temporal e combinação de indicadores. Mostrar n, cobertura, unidades, agrupamento e parâmetros.

**Validações e estados especiais:** Agrupar por dia local ou pareamento temporal explícito; sem imputação silenciosa; n<3 ou variância zero = indisponível; indicar baixa amostra, vieses, ausência de causalidade; nenhum diagnóstico.

**Navegação:** voltar à lista sem perder filtros; sucesso atualiza query e mostra confirmação; erro preserva entrada.


## T26 — Relatórios PDF, Excel e resumos
**Rotas:** /reports, /reports/new, /reports/{id}.

**Conteúdo e ações:** Relatório consolidado com módulos, seleção de indicadores e intervalo, gráficos, fontes e limitações; relatórios individuais; ficha médica, emergência e carteira vacinal em PDF; resumos sem IA.

**Validações e estados especiais:** Gerar assíncrono, privada; resultados com unidades, data/hora e contexto; PDF texto selecionável; não expor diário pessoal sem seleção explícita.

**Navegação:** voltar à lista sem perder filtros; sucesso atualiza query e mostra confirmação; erro preserva entrada.


## T27 — Painel administrativo SaaS e privacidade
**Rotas:** /admin, /admin/users, /admin/quotas, /admin/jobs, /admin/audit, /settings/privacy.

**Conteúdo e ações:** Painel próprio Next.js para cadastro, estado das contas, permissões, quotas, catálogo, tarefas, métricas agregadas, auditoria e fluxo de solicitação de exclusão; exportação de dados disponível sem cobrança.

**Validações e estados especiais:** RBAC com deny-by-default; não expor conteúdo clínico em admin/suporte; alteração de quota auditada; exclusão confirmada, prazo informado, revogar sessões/links; preservar mínimo legalmente justificado; restaurar backup respeita exclusões.

**Navegação:** voltar à lista sem perder filtros; sucesso atualiza query e mostra confirmação; erro preserva entrada.


## T28 — PWA e sincronização
**Rotas:** Banner offline, /sync/pending, status por formulário.

**Conteúdo e ações:** PWA instalável, cache exclusivamente do shell, formulários pendentes em IndexedDB com identidade local e fila, sincronização quando conectado e sessão válida. Sem cache de históricos ou anexos médicos.

**Validações e estados especiais:** Opt-in dispositivo confiável; proteção local e TTL; limpar logout/troca de conta, confirmar descarte pendente; retry idempotente, 409 conflito explícito, nunca sobrescrever silenciosamente; sem dependência de background sync.

**Navegação:** voltar à lista sem perder filtros; sucesso atualiza query e mostra confirmação; erro preserva entrada.


## T29 — Observabilidade, backup e deploy
**Rotas:** /admin/operations (metadados), dashboards restritos da infraestrutura.

**Conteúdo e ações:** Prometheus, Grafana, Sentry self-host se capacidade permitir, backup diário local criptografado PostgreSQL+MinIO e teste mensal; GitHub Actions deploy VPS automático após testes e gate de segurança; health/rollback.

**Validações e estados especiais:** Sem payload clínico em métricas e logs; backup consistente e restore ensaiado; deploy com migrations compatíveis; sem abertura pública enquanto riscos críticos não resolvidos. Backup externo e 2FA futuros.

**Navegação:** voltar à lista sem perder filtros; sucesso atualiza query e mostra confirmação; erro preserva entrada.


## T30 — Homologação V1.0
**Rotas:** Checklist de homologação.

**Conteúdo e ações:** Rodar testes unitários, integração, E2E, segurança e desempenho; validar rastreabilidade e aceite; documentar instalação e limites; revisão humana de risco e prontidão.

**Validações e estados especiais:** Zero falha crítica e nenhum dado real em testes; evidências de restore e isolamento; ambiente restrito até gates de publicação; sem IA, OCR, áudio ou dispositivos.

**Navegação:** voltar à lista sem perder filtros; sucesso atualiza query e mostra confirmação; erro preserva entrada.
