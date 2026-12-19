# Requisitos funcionais (RF)

Cada linha referencia tarefa e critérios específicos; as subtarefas de cada domínio são obrigatórias.

## RF-01 — Fundação do repositório
Criar monorepo backend/frontend, compose de desenvolvimento, settings por ambiente, Makefile, lockfiles, health checks, CI básica e dados sintéticos.

**Aceite:** Subir stack limpa; health retorna 200 sem dados privados; serviços internos não publicados; lint e testes passam.

**Tarefa:** [T01](../../tasks/01-foundation.md)

## RF-02 — Contas, autenticação e sessões
Cadastro público 18+, verificação de e-mail, recuperação de senha, login por e-mail, Google e Apple, logout, lista e revogação de sessões.

**Aceite:** E-mail único normalizado; conta não verificada não acessa saúde; OAuth state/nonce/PKCE conforme provedor, não vincular contas por e-mail não verificado; sessão revogada perde acesso imediatamente.

**Tarefa:** [T02](../../tasks/02-accounts.md)

## RF-03 — Perfil e histórico de saúde
Perfil com nome, nascimento (conta), altura histórica, peso inicial derivado, tipo sanguíneo, alergias, condições, histórico familiar, cirurgias e contatos de emergência. Exportar ficha PDF na tarefa 26.

**Aceite:** Altura válida na data da medição; não inventar tipo sanguíneo; dados opcionais não impedem uso; dependentes não existem.

**Tarefa:** [T03](../../tasks/03-profiles.md)

## RF-04 — Design system, navegação e dashboard
Layout responsivo claro/escuro, registro rápido global, widgets configuráveis: selecionar, reordenar, redimensionar por breakpoint; persistir preferências.

**Aceite:** Widgets indisponíveis não simulam valor; dados fictícios só em seed dev; layout acessível por teclado e sem arrastar obrigatório.

**Tarefa:** [T04](../../tasks/04-dashboard.md)

## RF-05 — Peso e composição corporal
Peso, gordura %, massa muscular kg e %, gordura visceral com escala/aparelho declarado, massa óssea, água %, circunferência abdominal, medidas personalizadas, TMB estimada ou informada, fotos privadas e comparação, médias e evolução.

**Aceite:** IMC = kg/(altura em m)^2 quando altura válida; TMB apenas com método e entradas explícitos, sem meta calórica sugerida; percentuais 0–100; não comparar escala visceral incompatível; fotos via Documents (tarefa 09).

**Tarefa:** [T05](../../tasks/05-body_metrics.md)

## RF-06 — Glicemia
Medições manuais, retroativas, por contexto (jejum, pré/pós cada refeição, antes de dormir, madrugada, pré/pós exercício, aleatória); tempo pós-refeição, sintomas, observações, HbA1c consultada em exames.

**Aceite:** mg/dL canônico, conservar valor/unidade original em importação; não converter sem método validado; múltiplos registros/dia; limites por contexto cadastrados pelo usuário/profissional, não diagnóstico.

**Tarefa:** [T06](../../tasks/06-glucose.md)

## RF-07 — Pressão arterial e sinais vitais
Sistólica/diastólica, pulso, saturação, temperatura; braço, postura, repouso, exercício, horário e sintomas. Gráficos e relatórios.

**Aceite:** Pressão par obrigatório; sistólica inferior à diastólica requer conferência sem corrigir; SpO2 0–100; temperatura °C; pulso bpm; indicadores independentes podem ser registrados separadamente.

**Tarefa:** [T07](../../tasks/07-vitals.md)

## RF-08 — Metas e limites individuais
Metas de peso, indicadores, atividade e nutrição manuais; valor inicial, desejado, unidade, prazo, histórico; limites de alertas específicos por indicador/contexto.

**Aceite:** Metas não prescritas pelo sistema; limites sem padrão clínico inventado; revisão e vigência; ausência de limite não implica normalidade.

**Tarefa:** [T08](../../tasks/08-goals.md)

## RF-09 — Documentos privados
Upload de PDF e imagem, receitas, laudos, comprovantes e fotos; vincular aos módulos, visualizar em ambiente seguro, quota por usuário, download temporário. Sem OCR ou análise automática.

**Aceite:** MinIO privado; validar magic bytes, MIME, extensão, tamanho, quarentena e scan; arquivo inconclusivo não fica disponível; download autorizado e auditado; exclusão conforme vínculos e política.

**Tarefa:** [T09](../../tasks/09-documents.md)

## RF-10 — Hidratação
Água e todas as bebidas, volumes rápidos personalizáveis, metas manuais e registros por tipo, lembretes e históricos.

**Aceite:** Separar água pura de líquidos totais; não representar álcool como hidratação recomendada; volumes positivos; bebida nutricional vinculada a refeição opcional para evitar dupla contabilização.

**Tarefa:** [T10](../../tasks/10-hydration.md)

## RF-11 — Catálogo nutricional
Catálogo versionado, todas as bases tecnicamente compatíveis e licenciadas (TACO, TBCA, USDA, Open Food Facts candidatas); alimentos próprios privados, medidas caseiras e consulta por código de barras com fallback manual.

**Aceite:** Licença/proveniência por fonte, não importar sem validação; valores desconhecidos = null; nutrientes por base declarada (100g/100ml); densidade explícita para conversão; códigos preservam zeros iniciais; consulta externa não envia dados de saúde.

**Tarefa:** [T11](../../tasks/11-nutrition_catalog.md)

## RF-12 — Diário alimentar
Refeições manuais e código de barras, tipos personalizáveis, favoritos, cópia de refeição, registro de energia, macros, fibras, açúcares, gorduras específicas, sódio, vitaminas, minerais e outros nutrientes disponíveis. Restrições e intolerâncias.

**Aceite:** Snapshot de nutrientes e fonte por item; alteração de catálogo não muda passado; total parcial indica incompletude; alergia aviso de limitação, não garantia de segurança.

**Tarefa:** [T12](../../tasks/12-nutrition.md)

## RF-13 — Receitas e planejamento alimentar
Receitas com ingredientes, quantidades, rendimento, porções, preparo, foto opcional; cardápio semanal manual e reutilizável, registrar consumo a partir do plano.

**Aceite:** Plano não contabiliza consumo; rendimento e porções positivos; snapshot quando registrar; sem geração IA; lista de compras não aprovada.

**Tarefa:** [T13](../../tasks/13-recipes.md)

## RF-14 — Medicamentos e suplementos
Tratamentos contínuos, temporários e conforme necessidade; princípio ativo, concentração, via, prescrição, agenda fixa ou intervalo, tomado/atrasado/esquecido/não tomado, histórico, estoque e reposição.

**Aceite:** Versionar tratamentos por vigência; confirmação de administração e movimento estoque na mesma transação; reversão auditável; não sugerir mudar ou compensar doses; não estimar término se consumo imprevisível.

**Tarefa:** [T14](../../tasks/14-medications.md)

## RF-15 — Exames laboratoriais
Catálogo de exames e parâmetros extensível, registro manual numérico, qualitativo, texto e censurado; valores de referência por laboratório/método/material, coleta e liberação, PDF/foto original, séries compatíveis e HbA1c.

**Aceite:** Preservar resultado original; conversões versionadas validadas, não mesclar métodos incompatíveis; ligação HbA1c ao dashboard sem copiar; não diagnosticar.

**Tarefa:** [T15](../../tasks/15-laboratory.md)

## RF-16 — Consultas e histórico clínico
Consultas, retorno, profissional meramente referencial, especialidade, local, presencial/teleconsulta, anotações, encaminhamentos, exames e prescrições relacionados.

**Aceite:** Agendamento/realizada/cancelada/remarcada; não conceder login ou acesso ao profissional; vínculos apenas do proprietário.

**Tarefa:** [T16](../../tasks/16-appointments.md)

## RF-17 — Vacinação
Doses retroativas, lote, fabricante, local, comprovante e próxima data informada.

**Aceite:** Não certificar esquema completo; data de próxima dose informada, não gerada como recomendação clínica.

**Tarefa:** [T17](../../tasks/17-vaccination.md)

## RF-18 — Diário de sintomas
Tipo, início, final/duração, intensidade percebida, localização, contexto, fatores, associados, recorrência e observações.

**Aceite:** Intensidade 0–10; fim >= início; em curso permitido; não diagnosticar ou triar automaticamente.

**Tarefa:** [T18](../../tasks/18-symptoms.md)

## RF-19 — Atividades físicas e treinos
Catálogo de modalidades e exercícios e itens próprios; passos, duração, distância, calorias informadas/estimadas, pulso, intensidade; fichas reutilizáveis, séries, repetições, cargas, descanso, histórico de execução.

**Aceite:** Treino planejado separado do realizado; cada série independente; distância, carga e duração não negativas; indicar estimativa e método; sem prescrição de treino.

**Tarefa:** [T19](../../tasks/19-activities.md)

## RF-20 — Sono e bem-estar emocional
Sono principal, cochilos, adormecer e acordar, interrupções, qualidade, energia ao despertar; humor, estresse, ansiedade percebida, energia e diário privado.

**Aceite:** Calcular duração líquida por instantes, atravessar meia-noite; interrupções dentro do sono sem sobreposição; escalas subjetivas 0–10 e humor 1–5; sem REM estimado ou diagnóstico.

**Tarefa:** [T20](../../tasks/20-wellness.md)

## RF-21 — Calendário e linha do tempo
Calendário interno de compromissos e registros; linha do tempo cronológica de todos os módulos com filtros, períodos e link ao original.

**Aceite:** Projetar dados originais, não duplicar entidade clínica; paginação por occurred_at,id; datas futuras distinguem planejado de registrado.

**Tarefa:** [T21](../../tasks/21-timeline.md)

## RF-22 — Lembretes e notificações
Predefinidos e personalizados; horário, intervalo, recorrência, fuso, dias, modo silencioso, adiar; canais in-app, Web Push e SMTP; alertas por limites individuais; resumos diário/semanal/mensal.

**Aceite:** Celery Beat + worker; chaves idempotentes por ocorrência/canal; modo silencioso posterga canais não urgentes; mensagens externas sem conteúdo clínico; push não garantido; sem IA.

**Tarefa:** [T22](../../tasks/22-reminders.md)

## RF-23 — Ficha de emergência e compartilhamento
Ficha interna/PDF e QR revogável com campos escolhidos; links temporários para relatório/indicadores selecionados, validade e revogação.

**Aceite:** Token aleatório forte, hash em DB, expiração e revogação verificadas a cada acesso; snapshot mínimo; no-store/noindex/no-referrer; sem navegação clínica; avisar dados auto informados.

**Tarefa:** [T23](../../tasks/23-sharing.md)

## RF-24 — Importação e exportação
CSV, XLSX, JSON com modelo por módulo, mapeamento, prévia, erros linha a linha, confirmação, deduplicação e processamento assíncrono; exportação CSV/XLSX/JSON/ZIP incluindo originais, manifesto e expiração. PDF em reports.

**Aceite:** Não executar fórmulas/macros; limitar tamanho e descompressão; neutralizar CSV injection; checksum e chave idempotente; transações por lote; sem dados de terceiros; download autenticado temporário.

**Tarefa:** [T24](../../tasks/24-data_io.md)

## RF-25 — Estatísticas, correlações e tendências
Períodos personalizados, média, mediana, dispersão, média móvel, tendência linear, Pearson/Spearman/Kendall, correlação temporal e combinação de indicadores. Mostrar n, cobertura, unidades, agrupamento e parâmetros.

**Aceite:** Agrupar por dia local ou pareamento temporal explícito; sem imputação silenciosa; n<3 ou variância zero = indisponível; indicar baixa amostra, vieses, ausência de causalidade; nenhum diagnóstico.

**Tarefa:** [T25](../../tasks/25-analytics.md)

## RF-26 — Relatórios PDF, Excel e resumos
Relatório consolidado com módulos, seleção de indicadores e intervalo, gráficos, fontes e limitações; relatórios individuais; ficha médica, emergência e carteira vacinal em PDF; resumos sem IA.

**Aceite:** Gerar assíncrono, privada; resultados com unidades, data/hora e contexto; PDF texto selecionável; não expor diário pessoal sem seleção explícita.

**Tarefa:** [T26](../../tasks/26-reports.md)

## RF-27 — Painel administrativo SaaS e privacidade
Painel próprio Next.js para cadastro, estado das contas, permissões, quotas, catálogo, tarefas, métricas agregadas, auditoria e fluxo de solicitação de exclusão; exportação de dados disponível sem cobrança.

**Aceite:** RBAC com deny-by-default; não expor conteúdo clínico em admin/suporte; alteração de quota auditada; exclusão confirmada, prazo informado, revogar sessões/links; preservar mínimo legalmente justificado; restaurar backup respeita exclusões.

**Tarefa:** [T27](../../tasks/27-administration.md)

## RF-28 — PWA e sincronização
PWA instalável, cache exclusivamente do shell, formulários pendentes em IndexedDB com identidade local e fila, sincronização quando conectado e sessão válida. Sem cache de históricos ou anexos médicos.

**Aceite:** Opt-in dispositivo confiável; proteção local e TTL; limpar logout/troca de conta, confirmar descarte pendente; retry idempotente, 409 conflito explícito, nunca sobrescrever silenciosamente; sem dependência de background sync.

**Tarefa:** [T28](../../tasks/28-offline.md)

## RF-29 — Observabilidade, backup e deploy
Prometheus, Grafana, Sentry self-host se capacidade permitir, backup diário local criptografado PostgreSQL+MinIO e teste mensal; GitHub Actions deploy VPS automático após testes e gate de segurança; health/rollback.

**Aceite:** Sem payload clínico em métricas e logs; backup consistente e restore ensaiado; deploy com migrations compatíveis; sem abertura pública enquanto riscos críticos não resolvidos. Backup externo e 2FA futuros.

**Tarefa:** [T29](../../tasks/29-operations.md)

## RF-30 — Homologação V1.0
Rodar testes unitários, integração, E2E, segurança e desempenho; validar rastreabilidade e aceite; documentar instalação e limites; revisão humana de risco e prontidão.

**Aceite:** Zero falha crítica e nenhum dado real em testes; evidências de restore e isolamento; ambiente restrito até gates de publicação; sem IA, OCR, áudio ou dispositivos.

**Tarefa:** [T30](../../tasks/30-release.md)
