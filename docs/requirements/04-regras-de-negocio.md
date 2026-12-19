# Regras de negócio (RN)

Aplicar em serviços, validadores, constraints e testes; nunca só no frontend.

## RN-01
- Subir stack limpa.
- health retorna 200 sem dados privados.
- serviços internos não publicados.
- lint e testes passam.

## RN-02
- E-mail único normalizado.
- conta não verificada não acessa saúde.
- OAuth state/nonce/PKCE conforme provedor, não vincular contas por e-mail não verificado.
- sessão revogada perde acesso imediatamente.

## RN-03
- Altura válida na data da medição.
- não inventar tipo sanguíneo.
- dados opcionais não impedem uso.
- dependentes não existem.

## RN-04
- Widgets indisponíveis não simulam valor.
- dados fictícios só em seed dev.
- layout acessível por teclado e sem arrastar obrigatório.

## RN-05
- IMC = kg/(altura em m)^2 quando altura válida.
- TMB apenas com método e entradas explícitos, sem meta calórica sugerida.
- percentuais 0–100.
- não comparar escala visceral incompatível.
- fotos via Documents (tarefa 09).

## RN-06
- mg/dL canônico, conservar valor/unidade original em importação.
- não converter sem método validado.
- múltiplos registros/dia.
- limites por contexto cadastrados pelo usuário/profissional, não diagnóstico.

## RN-07
- Pressão par obrigatório.
- sistólica inferior à diastólica requer conferência sem corrigir.
- SpO2 0–100.
- temperatura °C.
- pulso bpm.
- indicadores independentes podem ser registrados separadamente.

## RN-08
- Metas não prescritas pelo sistema.
- limites sem padrão clínico inventado.
- revisão e vigência.
- ausência de limite não implica normalidade.

## RN-09
- MinIO privado.
- validar magic bytes, MIME, extensão, tamanho, quarentena e scan.
- arquivo inconclusivo não fica disponível.
- download autorizado e auditado.
- exclusão conforme vínculos e política.

## RN-10
- Separar água pura de líquidos totais.
- não representar álcool como hidratação recomendada.
- volumes positivos.
- bebida nutricional vinculada a refeição opcional para evitar dupla contabilização.

## RN-11
- Licença/proveniência por fonte, não importar sem validação.
- valores desconhecidos = null.
- nutrientes por base declarada (100g/100ml).
- densidade explícita para conversão.
- códigos preservam zeros iniciais.
- consulta externa não envia dados de saúde.

## RN-12
- Snapshot de nutrientes e fonte por item.
- alteração de catálogo não muda passado.
- total parcial indica incompletude.
- alergia aviso de limitação, não garantia de segurança.

## RN-13
- Plano não contabiliza consumo.
- rendimento e porções positivos.
- snapshot quando registrar.
- sem geração IA.
- lista de compras não aprovada.

## RN-14
- Versionar tratamentos por vigência.
- confirmação de administração e movimento estoque na mesma transação.
- reversão auditável.
- não sugerir mudar ou compensar doses.
- não estimar término se consumo imprevisível.

## RN-15
- Preservar resultado original.
- conversões versionadas validadas, não mesclar métodos incompatíveis.
- ligação HbA1c ao dashboard sem copiar.
- não diagnosticar.

## RN-16
- Agendamento/realizada/cancelada/remarcada.
- não conceder login ou acesso ao profissional.
- vínculos apenas do proprietário.

## RN-17
- Não certificar esquema completo.
- data de próxima dose informada, não gerada como recomendação clínica.

## RN-18
- Intensidade 0–10.
- fim >= início.
- em curso permitido.
- não diagnosticar ou triar automaticamente.

## RN-19
- Treino planejado separado do realizado.
- cada série independente.
- distância, carga e duração não negativas.
- indicar estimativa e método.
- sem prescrição de treino.

## RN-20
- Calcular duração líquida por instantes, atravessar meia-noite.
- interrupções dentro do sono sem sobreposição.
- escalas subjetivas 0–10 e humor 1–5.
- sem REM estimado ou diagnóstico.

## RN-21
- Projetar dados originais, não duplicar entidade clínica.
- paginação por occurred_at,id.
- datas futuras distinguem planejado de registrado.

## RN-22
- Celery Beat + worker.
- chaves idempotentes por ocorrência/canal.
- modo silencioso posterga canais não urgentes.
- mensagens externas sem conteúdo clínico.
- push não garantido.
- sem IA.

## RN-23
- Token aleatório forte, hash em DB, expiração e revogação verificadas a cada acesso.
- snapshot mínimo.
- no-store/noindex/no-referrer.
- sem navegação clínica.
- avisar dados auto informados.

## RN-24
- Não executar fórmulas/macros.
- limitar tamanho e descompressão.
- neutralizar CSV injection.
- checksum e chave idempotente.
- transações por lote.
- sem dados de terceiros.
- download autenticado temporário.

## RN-25
- Agrupar por dia local ou pareamento temporal explícito.
- sem imputação silenciosa.
- n<3 ou variância zero = indisponível.
- indicar baixa amostra, vieses, ausência de causalidade.
- nenhum diagnóstico.

## RN-26
- Gerar assíncrono, privada.
- resultados com unidades, data/hora e contexto.
- PDF texto selecionável.
- não expor diário pessoal sem seleção explícita.

## RN-27
- RBAC com deny-by-default.
- não expor conteúdo clínico em admin/suporte.
- alteração de quota auditada.
- exclusão confirmada, prazo informado, revogar sessões/links.
- preservar mínimo legalmente justificado.
- restaurar backup respeita exclusões.

## RN-28
- Opt-in dispositivo confiável.
- proteção local e TTL.
- limpar logout/troca de conta, confirmar descarte pendente.
- retry idempotente, 409 conflito explícito, nunca sobrescrever silenciosamente.
- sem dependência de background sync.

## RN-29
- Sem payload clínico em métricas e logs.
- backup consistente e restore ensaiado.
- deploy com migrations compatíveis.
- sem abertura pública enquanto riscos críticos não resolvidos. Backup externo e 2FA futuros.

## RN-30
- Zero falha crítica e nenhum dado real em testes.
- evidências de restore e isolamento.
- ambiente restrito até gates de publicação.
- sem IA, OCR, áudio ou dispositivos.

## RN-GLOBAL
- UUID v4, titular derivado da sessão, nunca de payload; referência a filho valida titular, inclusive IDs aninhados.
- Datas clínicas retroativas permitidas; data futura somente planejamento; distinguir zero de ausência; valores decimais sem arredondamento prematuro.
- Edição usa versão otimista, incrementa version; auditoria contém metadados mínimos sem histórico clínico em logs.
- Exclusões não podem deixar objetos privados órfãos; retenção e regras de restauração aprovadas antes da produção.
- Limites configurados não implicam diagnóstico nem normalidade, nem substituem assistência imediata.
- Alertas não orientam doses, calorias, dietas ou condutas clínicas.
