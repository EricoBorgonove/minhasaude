# Design system — Minha Saúde
Premium, sóbrio e legível. Marca/logotipo conceitual; não tratar como identidade final aprovada. Slogan proposto: Sua saúde. Sua evolução. Sua vida.
| Token | Light | Dark |
|---|---|---|
| primary | #132E2A | #B5A16C |
| primary-foreground | #FFFFFF | #132E2A |
| accent | #36715F | #85B49E |
| gold | #B5A16C | #B5A16C |
| background | #F5F4EF | #0D1C19 |
| surface | #FFFFFF | #19342F |
| text | #132E2A | #EAE8DF |
| muted | #50615B | #AFC3BA |
| danger | #A12D35 | #F1A7AB |
| warning | #875500 | #F0C477 |
Dourado decorativo não usar como texto pequeno sobre branco; testar contraste AA. Fonte system/Geist (validar), 16px base, títulos 24–32, labels 14+, espaçamento 4/8/12/16/24/32, radius 8/12, tap target 44px proposta. Ícones Lucide com rótulos, status não apenas por cor. Desktop sidebar agrupada; mobile início, registros, evolução, calendário, mais + botão global. Tablet adaptativo. Modais com foco, Esc, retorno de foco; gráficos com tabela alternativa. Formatação decimal pt-BR, conversão explícita de unidade. Sem indicador "normal" ou verde/vermelho clínico quando não houver limite definido.
## Componentes
AppShell, Sidebar, MobileNav, QuickRecordDialog, MetricCard, ResponsiveWidgetGrid, PeriodFilter, DataTable, RecordForm, ChartWithTable, EmptyState, ErrorState, SyncBadge, ConfirmDialog, FileUploader, JobStatus, NotificationCenter, PrivacyBanner. Botões primário/secundário/destrutivo, toast discreto, skeleton sem valor fake.
