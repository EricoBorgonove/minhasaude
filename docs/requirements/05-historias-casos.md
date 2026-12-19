# Histórias de usuário e casos de uso

## US-01 / UC-01 — Fundação do repositório
**Como** pessoa adulta titular da conta, **quero** criar monorepo backend/frontend, compose de desenvolvimento, settings por ambiente, Makefile, lockfiles, health checks, CI básica e dados sintéticos. **para** acompanhar ou operar o serviço sem perder privacidade.

**Pré-condições:** ambiente de desenvolvimento disponível.
**Fluxo principal:** abrir Página inicial pública e estado de indisponibilidade.; carregar estado vazio ou dados próprios; informar filtros/campos válidos; validar no servidor; confirmar operação; apresentar resultado ou job; atualizar histórico quando aplicável.
**Alternativas:** entrada inválida → erros por campo sem gravação parcial; sessão expirada → reautenticar; objeto de outro usuário → 404; falha temporária → preservar formulário e oferecer retry seguro; offline → somente fila de formulários suportados.
**Pós-condição:** estado persistente coerente, sem duplicidade; auditoria minimizada quando aplicável.
**Aceite dado/quando/então:** dado titular autenticado e pré-requisitos completos, quando executar o fluxo, então Subir stack limpa; health retorna 200 sem dados privados; serviços internos não publicados; lint e testes passam.

## US-02 / UC-02 — Contas, autenticação e sessões
**Como** pessoa adulta visitante, **quero** cadastro público 18+, verificação de e-mail, recuperação de senha, login por e-mail, Google e Apple, logout, lista e revogação de sessões. **para** acompanhar ou operar o serviço sem perder privacidade.

**Pré-condições:** sessão ativa, e-mail verificado e permissão do domínio, salvo rotas públicas explicitamente listadas.
**Fluxo principal:** abrir /login; carregar estado vazio ou dados próprios; informar filtros/campos válidos; validar no servidor; confirmar operação; apresentar resultado ou job; atualizar histórico quando aplicável.
**Alternativas:** entrada inválida → erros por campo sem gravação parcial; sessão expirada → reautenticar; objeto de outro usuário → 404; falha temporária → preservar formulário e oferecer retry seguro; offline → somente fila de formulários suportados.
**Pós-condição:** estado persistente coerente, sem duplicidade; auditoria minimizada quando aplicável.
**Aceite dado/quando/então:** dado titular autenticado e pré-requisitos completos, quando executar o fluxo, então E-mail único normalizado; conta não verificada não acessa saúde; OAuth state/nonce/PKCE conforme provedor, não vincular contas por e-mail não verificado; sessão revogada perde acesso imediatamente.

## US-03 / UC-03 — Perfil e histórico de saúde
**Como** pessoa adulta titular da conta, **quero** perfil com nome, nascimento (conta), altura histórica, peso inicial derivado, tipo sanguíneo, alergias, condições, histórico familiar, cirurgias e contatos de emergência. Exportar ficha PDF na tarefa 26. **para** acompanhar ou operar o serviço sem perder privacidade.

**Pré-condições:** sessão ativa, e-mail verificado e permissão do domínio, salvo rotas públicas explicitamente listadas.
**Fluxo principal:** abrir /profile; carregar estado vazio ou dados próprios; informar filtros/campos válidos; validar no servidor; confirmar operação; apresentar resultado ou job; atualizar histórico quando aplicável.
**Alternativas:** entrada inválida → erros por campo sem gravação parcial; sessão expirada → reautenticar; objeto de outro usuário → 404; falha temporária → preservar formulário e oferecer retry seguro; offline → somente fila de formulários suportados.
**Pós-condição:** estado persistente coerente, sem duplicidade; auditoria minimizada quando aplicável.
**Aceite dado/quando/então:** dado titular autenticado e pré-requisitos completos, quando executar o fluxo, então Altura válida na data da medição; não inventar tipo sanguíneo; dados opcionais não impedem uso; dependentes não existem.

## US-04 / UC-04 — Design system, navegação e dashboard
**Como** pessoa adulta titular da conta, **quero** layout responsivo claro/escuro, registro rápido global, widgets configuráveis: selecionar, reordenar, redimensionar por breakpoint; persistir preferências. **para** acompanhar ou operar o serviço sem perder privacidade.

**Pré-condições:** sessão ativa, e-mail verificado e permissão do domínio, salvo rotas públicas explicitamente listadas.
**Fluxo principal:** abrir /dashboard; carregar estado vazio ou dados próprios; informar filtros/campos válidos; validar no servidor; confirmar operação; apresentar resultado ou job; atualizar histórico quando aplicável.
**Alternativas:** entrada inválida → erros por campo sem gravação parcial; sessão expirada → reautenticar; objeto de outro usuário → 404; falha temporária → preservar formulário e oferecer retry seguro; offline → somente fila de formulários suportados.
**Pós-condição:** estado persistente coerente, sem duplicidade; auditoria minimizada quando aplicável.
**Aceite dado/quando/então:** dado titular autenticado e pré-requisitos completos, quando executar o fluxo, então Widgets indisponíveis não simulam valor; dados fictícios só em seed dev; layout acessível por teclado e sem arrastar obrigatório.

## US-05 / UC-05 — Peso e composição corporal
**Como** pessoa adulta titular da conta, **quero** peso, gordura %, massa muscular kg e %, gordura visceral com escala/aparelho declarado, massa óssea, água %, circunferência abdominal, medidas personalizadas, TMB estimada ou informada, fotos privadas e comparação, médias e evolução. **para** acompanhar ou operar o serviço sem perder privacidade.

**Pré-condições:** sessão ativa, e-mail verificado e permissão do domínio, salvo rotas públicas explicitamente listadas.
**Fluxo principal:** abrir /body; carregar estado vazio ou dados próprios; informar filtros/campos válidos; validar no servidor; confirmar operação; apresentar resultado ou job; atualizar histórico quando aplicável.
**Alternativas:** entrada inválida → erros por campo sem gravação parcial; sessão expirada → reautenticar; objeto de outro usuário → 404; falha temporária → preservar formulário e oferecer retry seguro; offline → somente fila de formulários suportados.
**Pós-condição:** estado persistente coerente, sem duplicidade; auditoria minimizada quando aplicável.
**Aceite dado/quando/então:** dado titular autenticado e pré-requisitos completos, quando executar o fluxo, então IMC = kg/(altura em m)^2 quando altura válida; TMB apenas com método e entradas explícitos, sem meta calórica sugerida; percentuais 0–100; não comparar escala visceral incompatível; fotos via Documents (tarefa 09).

## US-06 / UC-06 — Glicemia
**Como** pessoa adulta titular da conta, **quero** medições manuais, retroativas, por contexto (jejum, pré/pós cada refeição, antes de dormir, madrugada, pré/pós exercício, aleatória); tempo pós-refeição, sintomas, observações, HbA1c consultada em exames. **para** acompanhar ou operar o serviço sem perder privacidade.

**Pré-condições:** sessão ativa, e-mail verificado e permissão do domínio, salvo rotas públicas explicitamente listadas.
**Fluxo principal:** abrir /glucose; carregar estado vazio ou dados próprios; informar filtros/campos válidos; validar no servidor; confirmar operação; apresentar resultado ou job; atualizar histórico quando aplicável.
**Alternativas:** entrada inválida → erros por campo sem gravação parcial; sessão expirada → reautenticar; objeto de outro usuário → 404; falha temporária → preservar formulário e oferecer retry seguro; offline → somente fila de formulários suportados.
**Pós-condição:** estado persistente coerente, sem duplicidade; auditoria minimizada quando aplicável.
**Aceite dado/quando/então:** dado titular autenticado e pré-requisitos completos, quando executar o fluxo, então mg/dL canônico, conservar valor/unidade original em importação; não converter sem método validado; múltiplos registros/dia; limites por contexto cadastrados pelo usuário/profissional, não diagnóstico.

## US-07 / UC-07 — Pressão arterial e sinais vitais
**Como** pessoa adulta titular da conta, **quero** sistólica/diastólica, pulso, saturação, temperatura; braço, postura, repouso, exercício, horário e sintomas. Gráficos e relatórios. **para** acompanhar ou operar o serviço sem perder privacidade.

**Pré-condições:** sessão ativa, e-mail verificado e permissão do domínio, salvo rotas públicas explicitamente listadas.
**Fluxo principal:** abrir /vitals; carregar estado vazio ou dados próprios; informar filtros/campos válidos; validar no servidor; confirmar operação; apresentar resultado ou job; atualizar histórico quando aplicável.
**Alternativas:** entrada inválida → erros por campo sem gravação parcial; sessão expirada → reautenticar; objeto de outro usuário → 404; falha temporária → preservar formulário e oferecer retry seguro; offline → somente fila de formulários suportados.
**Pós-condição:** estado persistente coerente, sem duplicidade; auditoria minimizada quando aplicável.
**Aceite dado/quando/então:** dado titular autenticado e pré-requisitos completos, quando executar o fluxo, então Pressão par obrigatório; sistólica inferior à diastólica requer conferência sem corrigir; SpO2 0–100; temperatura °C; pulso bpm; indicadores independentes podem ser registrados separadamente.

## US-08 / UC-08 — Metas e limites individuais
**Como** pessoa adulta titular da conta, **quero** metas de peso, indicadores, atividade e nutrição manuais; valor inicial, desejado, unidade, prazo, histórico; limites de alertas específicos por indicador/contexto. **para** acompanhar ou operar o serviço sem perder privacidade.

**Pré-condições:** sessão ativa, e-mail verificado e permissão do domínio, salvo rotas públicas explicitamente listadas.
**Fluxo principal:** abrir /goals; carregar estado vazio ou dados próprios; informar filtros/campos válidos; validar no servidor; confirmar operação; apresentar resultado ou job; atualizar histórico quando aplicável.
**Alternativas:** entrada inválida → erros por campo sem gravação parcial; sessão expirada → reautenticar; objeto de outro usuário → 404; falha temporária → preservar formulário e oferecer retry seguro; offline → somente fila de formulários suportados.
**Pós-condição:** estado persistente coerente, sem duplicidade; auditoria minimizada quando aplicável.
**Aceite dado/quando/então:** dado titular autenticado e pré-requisitos completos, quando executar o fluxo, então Metas não prescritas pelo sistema; limites sem padrão clínico inventado; revisão e vigência; ausência de limite não implica normalidade.

## US-09 / UC-09 — Documentos privados
**Como** pessoa adulta titular da conta, **quero** upload de PDF e imagem, receitas, laudos, comprovantes e fotos; vincular aos módulos, visualizar em ambiente seguro, quota por usuário, download temporário. Sem OCR ou análise automática. **para** acompanhar ou operar o serviço sem perder privacidade.

**Pré-condições:** sessão ativa, e-mail verificado e permissão do domínio, salvo rotas públicas explicitamente listadas.
**Fluxo principal:** abrir /documents; carregar estado vazio ou dados próprios; informar filtros/campos válidos; validar no servidor; confirmar operação; apresentar resultado ou job; atualizar histórico quando aplicável.
**Alternativas:** entrada inválida → erros por campo sem gravação parcial; sessão expirada → reautenticar; objeto de outro usuário → 404; falha temporária → preservar formulário e oferecer retry seguro; offline → somente fila de formulários suportados.
**Pós-condição:** estado persistente coerente, sem duplicidade; auditoria minimizada quando aplicável.
**Aceite dado/quando/então:** dado titular autenticado e pré-requisitos completos, quando executar o fluxo, então MinIO privado; validar magic bytes, MIME, extensão, tamanho, quarentena e scan; arquivo inconclusivo não fica disponível; download autorizado e auditado; exclusão conforme vínculos e política.

## US-10 / UC-10 — Hidratação
**Como** pessoa adulta titular da conta, **quero** água e todas as bebidas, volumes rápidos personalizáveis, metas manuais e registros por tipo, lembretes e históricos. **para** acompanhar ou operar o serviço sem perder privacidade.

**Pré-condições:** sessão ativa, e-mail verificado e permissão do domínio, salvo rotas públicas explicitamente listadas.
**Fluxo principal:** abrir /hydration; carregar estado vazio ou dados próprios; informar filtros/campos válidos; validar no servidor; confirmar operação; apresentar resultado ou job; atualizar histórico quando aplicável.
**Alternativas:** entrada inválida → erros por campo sem gravação parcial; sessão expirada → reautenticar; objeto de outro usuário → 404; falha temporária → preservar formulário e oferecer retry seguro; offline → somente fila de formulários suportados.
**Pós-condição:** estado persistente coerente, sem duplicidade; auditoria minimizada quando aplicável.
**Aceite dado/quando/então:** dado titular autenticado e pré-requisitos completos, quando executar o fluxo, então Separar água pura de líquidos totais; não representar álcool como hidratação recomendada; volumes positivos; bebida nutricional vinculada a refeição opcional para evitar dupla contabilização.

## US-11 / UC-11 — Catálogo nutricional
**Como** pessoa adulta titular da conta, **quero** catálogo versionado, todas as bases tecnicamente compatíveis e licenciadas (TACO, TBCA, USDA, Open Food Facts candidatas); alimentos próprios privados, medidas caseiras e consulta por código de barras com fallback manual. **para** acompanhar ou operar o serviço sem perder privacidade.

**Pré-condições:** sessão ativa, e-mail verificado e permissão do domínio, salvo rotas públicas explicitamente listadas.
**Fluxo principal:** abrir /foods; carregar estado vazio ou dados próprios; informar filtros/campos válidos; validar no servidor; confirmar operação; apresentar resultado ou job; atualizar histórico quando aplicável.
**Alternativas:** entrada inválida → erros por campo sem gravação parcial; sessão expirada → reautenticar; objeto de outro usuário → 404; falha temporária → preservar formulário e oferecer retry seguro; offline → somente fila de formulários suportados.
**Pós-condição:** estado persistente coerente, sem duplicidade; auditoria minimizada quando aplicável.
**Aceite dado/quando/então:** dado titular autenticado e pré-requisitos completos, quando executar o fluxo, então Licença/proveniência por fonte, não importar sem validação; valores desconhecidos = null; nutrientes por base declarada (100g/100ml); densidade explícita para conversão; códigos preservam zeros iniciais; consulta externa não envia dados de saúde.

## US-12 / UC-12 — Diário alimentar
**Como** pessoa adulta titular da conta, **quero** refeições manuais e código de barras, tipos personalizáveis, favoritos, cópia de refeição, registro de energia, macros, fibras, açúcares, gorduras específicas, sódio, vitaminas, minerais e outros nutrientes disponíveis. Restrições e intolerâncias. **para** acompanhar ou operar o serviço sem perder privacidade.

**Pré-condições:** sessão ativa, e-mail verificado e permissão do domínio, salvo rotas públicas explicitamente listadas.
**Fluxo principal:** abrir /nutrition; carregar estado vazio ou dados próprios; informar filtros/campos válidos; validar no servidor; confirmar operação; apresentar resultado ou job; atualizar histórico quando aplicável.
**Alternativas:** entrada inválida → erros por campo sem gravação parcial; sessão expirada → reautenticar; objeto de outro usuário → 404; falha temporária → preservar formulário e oferecer retry seguro; offline → somente fila de formulários suportados.
**Pós-condição:** estado persistente coerente, sem duplicidade; auditoria minimizada quando aplicável.
**Aceite dado/quando/então:** dado titular autenticado e pré-requisitos completos, quando executar o fluxo, então Snapshot de nutrientes e fonte por item; alteração de catálogo não muda passado; total parcial indica incompletude; alergia aviso de limitação, não garantia de segurança.

## US-13 / UC-13 — Receitas e planejamento alimentar
**Como** pessoa adulta titular da conta, **quero** receitas com ingredientes, quantidades, rendimento, porções, preparo, foto opcional; cardápio semanal manual e reutilizável, registrar consumo a partir do plano. **para** acompanhar ou operar o serviço sem perder privacidade.

**Pré-condições:** sessão ativa, e-mail verificado e permissão do domínio, salvo rotas públicas explicitamente listadas.
**Fluxo principal:** abrir /recipes; carregar estado vazio ou dados próprios; informar filtros/campos válidos; validar no servidor; confirmar operação; apresentar resultado ou job; atualizar histórico quando aplicável.
**Alternativas:** entrada inválida → erros por campo sem gravação parcial; sessão expirada → reautenticar; objeto de outro usuário → 404; falha temporária → preservar formulário e oferecer retry seguro; offline → somente fila de formulários suportados.
**Pós-condição:** estado persistente coerente, sem duplicidade; auditoria minimizada quando aplicável.
**Aceite dado/quando/então:** dado titular autenticado e pré-requisitos completos, quando executar o fluxo, então Plano não contabiliza consumo; rendimento e porções positivos; snapshot quando registrar; sem geração IA; lista de compras não aprovada.

## US-14 / UC-14 — Medicamentos e suplementos
**Como** pessoa adulta titular da conta, **quero** tratamentos contínuos, temporários e conforme necessidade; princípio ativo, concentração, via, prescrição, agenda fixa ou intervalo, tomado/atrasado/esquecido/não tomado, histórico, estoque e reposição. **para** acompanhar ou operar o serviço sem perder privacidade.

**Pré-condições:** sessão ativa, e-mail verificado e permissão do domínio, salvo rotas públicas explicitamente listadas.
**Fluxo principal:** abrir /medications; carregar estado vazio ou dados próprios; informar filtros/campos válidos; validar no servidor; confirmar operação; apresentar resultado ou job; atualizar histórico quando aplicável.
**Alternativas:** entrada inválida → erros por campo sem gravação parcial; sessão expirada → reautenticar; objeto de outro usuário → 404; falha temporária → preservar formulário e oferecer retry seguro; offline → somente fila de formulários suportados.
**Pós-condição:** estado persistente coerente, sem duplicidade; auditoria minimizada quando aplicável.
**Aceite dado/quando/então:** dado titular autenticado e pré-requisitos completos, quando executar o fluxo, então Versionar tratamentos por vigência; confirmação de administração e movimento estoque na mesma transação; reversão auditável; não sugerir mudar ou compensar doses; não estimar término se consumo imprevisível.

## US-15 / UC-15 — Exames laboratoriais
**Como** pessoa adulta titular da conta, **quero** catálogo de exames e parâmetros extensível, registro manual numérico, qualitativo, texto e censurado; valores de referência por laboratório/método/material, coleta e liberação, PDF/foto original, séries compatíveis e HbA1c. **para** acompanhar ou operar o serviço sem perder privacidade.

**Pré-condições:** sessão ativa, e-mail verificado e permissão do domínio, salvo rotas públicas explicitamente listadas.
**Fluxo principal:** abrir /labs; carregar estado vazio ou dados próprios; informar filtros/campos válidos; validar no servidor; confirmar operação; apresentar resultado ou job; atualizar histórico quando aplicável.
**Alternativas:** entrada inválida → erros por campo sem gravação parcial; sessão expirada → reautenticar; objeto de outro usuário → 404; falha temporária → preservar formulário e oferecer retry seguro; offline → somente fila de formulários suportados.
**Pós-condição:** estado persistente coerente, sem duplicidade; auditoria minimizada quando aplicável.
**Aceite dado/quando/então:** dado titular autenticado e pré-requisitos completos, quando executar o fluxo, então Preservar resultado original; conversões versionadas validadas, não mesclar métodos incompatíveis; ligação HbA1c ao dashboard sem copiar; não diagnosticar.

## US-16 / UC-16 — Consultas e histórico clínico
**Como** pessoa adulta titular da conta, **quero** consultas, retorno, profissional meramente referencial, especialidade, local, presencial/teleconsulta, anotações, encaminhamentos, exames e prescrições relacionados. **para** acompanhar ou operar o serviço sem perder privacidade.

**Pré-condições:** sessão ativa, e-mail verificado e permissão do domínio, salvo rotas públicas explicitamente listadas.
**Fluxo principal:** abrir /appointments; carregar estado vazio ou dados próprios; informar filtros/campos válidos; validar no servidor; confirmar operação; apresentar resultado ou job; atualizar histórico quando aplicável.
**Alternativas:** entrada inválida → erros por campo sem gravação parcial; sessão expirada → reautenticar; objeto de outro usuário → 404; falha temporária → preservar formulário e oferecer retry seguro; offline → somente fila de formulários suportados.
**Pós-condição:** estado persistente coerente, sem duplicidade; auditoria minimizada quando aplicável.
**Aceite dado/quando/então:** dado titular autenticado e pré-requisitos completos, quando executar o fluxo, então Agendamento/realizada/cancelada/remarcada; não conceder login ou acesso ao profissional; vínculos apenas do proprietário.

## US-17 / UC-17 — Vacinação
**Como** pessoa adulta titular da conta, **quero** doses retroativas, lote, fabricante, local, comprovante e próxima data informada. **para** acompanhar ou operar o serviço sem perder privacidade.

**Pré-condições:** sessão ativa, e-mail verificado e permissão do domínio, salvo rotas públicas explicitamente listadas.
**Fluxo principal:** abrir /vaccination; carregar estado vazio ou dados próprios; informar filtros/campos válidos; validar no servidor; confirmar operação; apresentar resultado ou job; atualizar histórico quando aplicável.
**Alternativas:** entrada inválida → erros por campo sem gravação parcial; sessão expirada → reautenticar; objeto de outro usuário → 404; falha temporária → preservar formulário e oferecer retry seguro; offline → somente fila de formulários suportados.
**Pós-condição:** estado persistente coerente, sem duplicidade; auditoria minimizada quando aplicável.
**Aceite dado/quando/então:** dado titular autenticado e pré-requisitos completos, quando executar o fluxo, então Não certificar esquema completo; data de próxima dose informada, não gerada como recomendação clínica.

## US-18 / UC-18 — Diário de sintomas
**Como** pessoa adulta titular da conta, **quero** tipo, início, final/duração, intensidade percebida, localização, contexto, fatores, associados, recorrência e observações. **para** acompanhar ou operar o serviço sem perder privacidade.

**Pré-condições:** sessão ativa, e-mail verificado e permissão do domínio, salvo rotas públicas explicitamente listadas.
**Fluxo principal:** abrir /symptoms; carregar estado vazio ou dados próprios; informar filtros/campos válidos; validar no servidor; confirmar operação; apresentar resultado ou job; atualizar histórico quando aplicável.
**Alternativas:** entrada inválida → erros por campo sem gravação parcial; sessão expirada → reautenticar; objeto de outro usuário → 404; falha temporária → preservar formulário e oferecer retry seguro; offline → somente fila de formulários suportados.
**Pós-condição:** estado persistente coerente, sem duplicidade; auditoria minimizada quando aplicável.
**Aceite dado/quando/então:** dado titular autenticado e pré-requisitos completos, quando executar o fluxo, então Intensidade 0–10; fim >= início; em curso permitido; não diagnosticar ou triar automaticamente.

## US-19 / UC-19 — Atividades físicas e treinos
**Como** pessoa adulta titular da conta, **quero** catálogo de modalidades e exercícios e itens próprios; passos, duração, distância, calorias informadas/estimadas, pulso, intensidade; fichas reutilizáveis, séries, repetições, cargas, descanso, histórico de execução. **para** acompanhar ou operar o serviço sem perder privacidade.

**Pré-condições:** sessão ativa, e-mail verificado e permissão do domínio, salvo rotas públicas explicitamente listadas.
**Fluxo principal:** abrir /activities; carregar estado vazio ou dados próprios; informar filtros/campos válidos; validar no servidor; confirmar operação; apresentar resultado ou job; atualizar histórico quando aplicável.
**Alternativas:** entrada inválida → erros por campo sem gravação parcial; sessão expirada → reautenticar; objeto de outro usuário → 404; falha temporária → preservar formulário e oferecer retry seguro; offline → somente fila de formulários suportados.
**Pós-condição:** estado persistente coerente, sem duplicidade; auditoria minimizada quando aplicável.
**Aceite dado/quando/então:** dado titular autenticado e pré-requisitos completos, quando executar o fluxo, então Treino planejado separado do realizado; cada série independente; distância, carga e duração não negativas; indicar estimativa e método; sem prescrição de treino.

## US-20 / UC-20 — Sono e bem-estar emocional
**Como** pessoa adulta titular da conta, **quero** sono principal, cochilos, adormecer e acordar, interrupções, qualidade, energia ao despertar; humor, estresse, ansiedade percebida, energia e diário privado. **para** acompanhar ou operar o serviço sem perder privacidade.

**Pré-condições:** sessão ativa, e-mail verificado e permissão do domínio, salvo rotas públicas explicitamente listadas.
**Fluxo principal:** abrir /sleep; carregar estado vazio ou dados próprios; informar filtros/campos válidos; validar no servidor; confirmar operação; apresentar resultado ou job; atualizar histórico quando aplicável.
**Alternativas:** entrada inválida → erros por campo sem gravação parcial; sessão expirada → reautenticar; objeto de outro usuário → 404; falha temporária → preservar formulário e oferecer retry seguro; offline → somente fila de formulários suportados.
**Pós-condição:** estado persistente coerente, sem duplicidade; auditoria minimizada quando aplicável.
**Aceite dado/quando/então:** dado titular autenticado e pré-requisitos completos, quando executar o fluxo, então Calcular duração líquida por instantes, atravessar meia-noite; interrupções dentro do sono sem sobreposição; escalas subjetivas 0–10 e humor 1–5; sem REM estimado ou diagnóstico.

## US-21 / UC-21 — Calendário e linha do tempo
**Como** pessoa adulta titular da conta, **quero** calendário interno de compromissos e registros; linha do tempo cronológica de todos os módulos com filtros, períodos e link ao original. **para** acompanhar ou operar o serviço sem perder privacidade.

**Pré-condições:** sessão ativa, e-mail verificado e permissão do domínio, salvo rotas públicas explicitamente listadas.
**Fluxo principal:** abrir /calendar; carregar estado vazio ou dados próprios; informar filtros/campos válidos; validar no servidor; confirmar operação; apresentar resultado ou job; atualizar histórico quando aplicável.
**Alternativas:** entrada inválida → erros por campo sem gravação parcial; sessão expirada → reautenticar; objeto de outro usuário → 404; falha temporária → preservar formulário e oferecer retry seguro; offline → somente fila de formulários suportados.
**Pós-condição:** estado persistente coerente, sem duplicidade; auditoria minimizada quando aplicável.
**Aceite dado/quando/então:** dado titular autenticado e pré-requisitos completos, quando executar o fluxo, então Projetar dados originais, não duplicar entidade clínica; paginação por occurred_at,id; datas futuras distinguem planejado de registrado.

## US-22 / UC-22 — Lembretes e notificações
**Como** pessoa adulta titular da conta, **quero** predefinidos e personalizados; horário, intervalo, recorrência, fuso, dias, modo silencioso, adiar; canais in-app, Web Push e SMTP; alertas por limites individuais; resumos diário/semanal/mensal. **para** acompanhar ou operar o serviço sem perder privacidade.

**Pré-condições:** sessão ativa, e-mail verificado e permissão do domínio, salvo rotas públicas explicitamente listadas.
**Fluxo principal:** abrir /reminders; carregar estado vazio ou dados próprios; informar filtros/campos válidos; validar no servidor; confirmar operação; apresentar resultado ou job; atualizar histórico quando aplicável.
**Alternativas:** entrada inválida → erros por campo sem gravação parcial; sessão expirada → reautenticar; objeto de outro usuário → 404; falha temporária → preservar formulário e oferecer retry seguro; offline → somente fila de formulários suportados.
**Pós-condição:** estado persistente coerente, sem duplicidade; auditoria minimizada quando aplicável.
**Aceite dado/quando/então:** dado titular autenticado e pré-requisitos completos, quando executar o fluxo, então Celery Beat + worker; chaves idempotentes por ocorrência/canal; modo silencioso posterga canais não urgentes; mensagens externas sem conteúdo clínico; push não garantido; sem IA.

## US-23 / UC-23 — Ficha de emergência e compartilhamento
**Como** pessoa adulta titular da conta, **quero** ficha interna/PDF e QR revogável com campos escolhidos; links temporários para relatório/indicadores selecionados, validade e revogação. **para** acompanhar ou operar o serviço sem perder privacidade.

**Pré-condições:** sessão ativa, e-mail verificado e permissão do domínio, salvo rotas públicas explicitamente listadas.
**Fluxo principal:** abrir /emergency; carregar estado vazio ou dados próprios; informar filtros/campos válidos; validar no servidor; confirmar operação; apresentar resultado ou job; atualizar histórico quando aplicável.
**Alternativas:** entrada inválida → erros por campo sem gravação parcial; sessão expirada → reautenticar; objeto de outro usuário → 404; falha temporária → preservar formulário e oferecer retry seguro; offline → somente fila de formulários suportados.
**Pós-condição:** estado persistente coerente, sem duplicidade; auditoria minimizada quando aplicável.
**Aceite dado/quando/então:** dado titular autenticado e pré-requisitos completos, quando executar o fluxo, então Token aleatório forte, hash em DB, expiração e revogação verificadas a cada acesso; snapshot mínimo; no-store/noindex/no-referrer; sem navegação clínica; avisar dados auto informados.

## US-24 / UC-24 — Importação e exportação
**Como** pessoa adulta titular da conta, **quero** cSV, XLSX, JSON com modelo por módulo, mapeamento, prévia, erros linha a linha, confirmação, deduplicação e processamento assíncrono; exportação CSV/XLSX/JSON/ZIP incluindo originais, manifesto e expiração. PDF em reports. **para** acompanhar ou operar o serviço sem perder privacidade.

**Pré-condições:** sessão ativa, e-mail verificado e permissão do domínio, salvo rotas públicas explicitamente listadas.
**Fluxo principal:** abrir /data/import; carregar estado vazio ou dados próprios; informar filtros/campos válidos; validar no servidor; confirmar operação; apresentar resultado ou job; atualizar histórico quando aplicável.
**Alternativas:** entrada inválida → erros por campo sem gravação parcial; sessão expirada → reautenticar; objeto de outro usuário → 404; falha temporária → preservar formulário e oferecer retry seguro; offline → somente fila de formulários suportados.
**Pós-condição:** estado persistente coerente, sem duplicidade; auditoria minimizada quando aplicável.
**Aceite dado/quando/então:** dado titular autenticado e pré-requisitos completos, quando executar o fluxo, então Não executar fórmulas/macros; limitar tamanho e descompressão; neutralizar CSV injection; checksum e chave idempotente; transações por lote; sem dados de terceiros; download autenticado temporário.

## US-25 / UC-25 — Estatísticas, correlações e tendências
**Como** pessoa adulta titular da conta, **quero** períodos personalizados, média, mediana, dispersão, média móvel, tendência linear, Pearson/Spearman/Kendall, correlação temporal e combinação de indicadores. Mostrar n, cobertura, unidades, agrupamento e parâmetros. **para** acompanhar ou operar o serviço sem perder privacidade.

**Pré-condições:** sessão ativa, e-mail verificado e permissão do domínio, salvo rotas públicas explicitamente listadas.
**Fluxo principal:** abrir /analytics; carregar estado vazio ou dados próprios; informar filtros/campos válidos; validar no servidor; confirmar operação; apresentar resultado ou job; atualizar histórico quando aplicável.
**Alternativas:** entrada inválida → erros por campo sem gravação parcial; sessão expirada → reautenticar; objeto de outro usuário → 404; falha temporária → preservar formulário e oferecer retry seguro; offline → somente fila de formulários suportados.
**Pós-condição:** estado persistente coerente, sem duplicidade; auditoria minimizada quando aplicável.
**Aceite dado/quando/então:** dado titular autenticado e pré-requisitos completos, quando executar o fluxo, então Agrupar por dia local ou pareamento temporal explícito; sem imputação silenciosa; n<3 ou variância zero = indisponível; indicar baixa amostra, vieses, ausência de causalidade; nenhum diagnóstico.

## US-26 / UC-26 — Relatórios PDF, Excel e resumos
**Como** pessoa adulta titular da conta, **quero** relatório consolidado com módulos, seleção de indicadores e intervalo, gráficos, fontes e limitações; relatórios individuais; ficha médica, emergência e carteira vacinal em PDF; resumos sem IA. **para** acompanhar ou operar o serviço sem perder privacidade.

**Pré-condições:** sessão ativa, e-mail verificado e permissão do domínio, salvo rotas públicas explicitamente listadas.
**Fluxo principal:** abrir /reports; carregar estado vazio ou dados próprios; informar filtros/campos válidos; validar no servidor; confirmar operação; apresentar resultado ou job; atualizar histórico quando aplicável.
**Alternativas:** entrada inválida → erros por campo sem gravação parcial; sessão expirada → reautenticar; objeto de outro usuário → 404; falha temporária → preservar formulário e oferecer retry seguro; offline → somente fila de formulários suportados.
**Pós-condição:** estado persistente coerente, sem duplicidade; auditoria minimizada quando aplicável.
**Aceite dado/quando/então:** dado titular autenticado e pré-requisitos completos, quando executar o fluxo, então Gerar assíncrono, privada; resultados com unidades, data/hora e contexto; PDF texto selecionável; não expor diário pessoal sem seleção explícita.

## US-27 / UC-27 — Painel administrativo SaaS e privacidade
**Como** administrador autorizado, **quero** painel próprio Next.js para cadastro, estado das contas, permissões, quotas, catálogo, tarefas, métricas agregadas, auditoria e fluxo de solicitação de exclusão; exportação de dados disponível sem cobrança. **para** acompanhar ou operar o serviço sem perder privacidade.

**Pré-condições:** sessão ativa, e-mail verificado e permissão do domínio, salvo rotas públicas explicitamente listadas.
**Fluxo principal:** abrir /admin; carregar estado vazio ou dados próprios; informar filtros/campos válidos; validar no servidor; confirmar operação; apresentar resultado ou job; atualizar histórico quando aplicável.
**Alternativas:** entrada inválida → erros por campo sem gravação parcial; sessão expirada → reautenticar; objeto de outro usuário → 404; falha temporária → preservar formulário e oferecer retry seguro; offline → somente fila de formulários suportados.
**Pós-condição:** estado persistente coerente, sem duplicidade; auditoria minimizada quando aplicável.
**Aceite dado/quando/então:** dado titular autenticado e pré-requisitos completos, quando executar o fluxo, então RBAC com deny-by-default; não expor conteúdo clínico em admin/suporte; alteração de quota auditada; exclusão confirmada, prazo informado, revogar sessões/links; preservar mínimo legalmente justificado; restaurar backup respeita exclusões.

## US-28 / UC-28 — PWA e sincronização
**Como** pessoa adulta titular da conta, **quero** pWA instalável, cache exclusivamente do shell, formulários pendentes em IndexedDB com identidade local e fila, sincronização quando conectado e sessão válida. Sem cache de históricos ou anexos médicos. **para** acompanhar ou operar o serviço sem perder privacidade.

**Pré-condições:** sessão ativa, e-mail verificado e permissão do domínio, salvo rotas públicas explicitamente listadas.
**Fluxo principal:** abrir Banner offline; carregar estado vazio ou dados próprios; informar filtros/campos válidos; validar no servidor; confirmar operação; apresentar resultado ou job; atualizar histórico quando aplicável.
**Alternativas:** entrada inválida → erros por campo sem gravação parcial; sessão expirada → reautenticar; objeto de outro usuário → 404; falha temporária → preservar formulário e oferecer retry seguro; offline → somente fila de formulários suportados.
**Pós-condição:** estado persistente coerente, sem duplicidade; auditoria minimizada quando aplicável.
**Aceite dado/quando/então:** dado titular autenticado e pré-requisitos completos, quando executar o fluxo, então Opt-in dispositivo confiável; proteção local e TTL; limpar logout/troca de conta, confirmar descarte pendente; retry idempotente, 409 conflito explícito, nunca sobrescrever silenciosamente; sem dependência de background sync.

## US-29 / UC-29 — Observabilidade, backup e deploy
**Como** administrador autorizado, **quero** prometheus, Grafana, Sentry self-host se capacidade permitir, backup diário local criptografado PostgreSQL+MinIO e teste mensal; GitHub Actions deploy VPS automático após testes e gate de segurança; health/rollback. **para** acompanhar ou operar o serviço sem perder privacidade.

**Pré-condições:** sessão ativa, e-mail verificado e permissão do domínio, salvo rotas públicas explicitamente listadas.
**Fluxo principal:** abrir /admin/operations (metadados); carregar estado vazio ou dados próprios; informar filtros/campos válidos; validar no servidor; confirmar operação; apresentar resultado ou job; atualizar histórico quando aplicável.
**Alternativas:** entrada inválida → erros por campo sem gravação parcial; sessão expirada → reautenticar; objeto de outro usuário → 404; falha temporária → preservar formulário e oferecer retry seguro; offline → somente fila de formulários suportados.
**Pós-condição:** estado persistente coerente, sem duplicidade; auditoria minimizada quando aplicável.
**Aceite dado/quando/então:** dado titular autenticado e pré-requisitos completos, quando executar o fluxo, então Sem payload clínico em métricas e logs; backup consistente e restore ensaiado; deploy com migrations compatíveis; sem abertura pública enquanto riscos críticos não resolvidos. Backup externo e 2FA futuros.

## US-30 / UC-30 — Homologação V1.0
**Como** pessoa adulta titular da conta, **quero** rodar testes unitários, integração, E2E, segurança e desempenho; validar rastreabilidade e aceite; documentar instalação e limites; revisão humana de risco e prontidão. **para** acompanhar ou operar o serviço sem perder privacidade.

**Pré-condições:** sessão ativa, e-mail verificado e permissão do domínio, salvo rotas públicas explicitamente listadas.
**Fluxo principal:** abrir Checklist de homologação.; carregar estado vazio ou dados próprios; informar filtros/campos válidos; validar no servidor; confirmar operação; apresentar resultado ou job; atualizar histórico quando aplicável.
**Alternativas:** entrada inválida → erros por campo sem gravação parcial; sessão expirada → reautenticar; objeto de outro usuário → 404; falha temporária → preservar formulário e oferecer retry seguro; offline → somente fila de formulários suportados.
**Pós-condição:** estado persistente coerente, sem duplicidade; auditoria minimizada quando aplicável.
**Aceite dado/quando/então:** dado titular autenticado e pré-requisitos completos, quando executar o fluxo, então Zero falha crítica e nenhum dado real em testes; evidências de restore e isolamento; ambiente restrito até gates de publicação; sem IA, OCR, áudio ou dispositivos.
