# Backlog de execução

T00 = pacote de planejamento entregue para revisão; implementação não iniciada. IDs estáveis; executar na ordem abaixo (T09 antes de T05 para anexos). Cada tarefa é um gate independente.

| Ordem | ID | Entrega | Depende de | Status |
|---:|---|---|---|---|
| 1 | [T01](tasks/01-foundation.md) | Fundação do repositório | 00 | Pendente |
| 2 | [T02](tasks/02-accounts.md) | Contas, autenticação e sessões | 01 | Pendente |
| 3 | [T03](tasks/03-profiles.md) | Perfil e histórico de saúde | 02 | Pendente |
| 4 | [T04](tasks/04-dashboard.md) | Design system, navegação e dashboard | 03 | Pendente |
| 5 | [T09](tasks/09-documents.md) | Documentos privados | 03 | Pendente |
| 6 | [T05](tasks/05-body_metrics.md) | Peso e composição corporal | 03,04,09 | Pendente |
| 7 | [T06](tasks/06-glucose.md) | Glicemia | 03,04 | Pendente |
| 8 | [T07](tasks/07-vitals.md) | Pressão arterial e sinais vitais | 03,04 | Pendente |
| 9 | [T08](tasks/08-goals.md) | Metas e limites individuais | 05,06,07 | Pendente |
| 10 | [T10](tasks/10-hydration.md) | Hidratação | 04,08 | Pendente |
| 11 | [T11](tasks/11-nutrition_catalog.md) | Catálogo nutricional | 02 | Pendente |
| 12 | [T12](tasks/12-nutrition.md) | Diário alimentar | 11,04,08 | Pendente |
| 13 | [T13](tasks/13-recipes.md) | Receitas e planejamento alimentar | 12,09 | Pendente |
| 14 | [T14](tasks/14-medications.md) | Medicamentos e suplementos | 09,04 | Pendente |
| 15 | [T15](tasks/15-laboratory.md) | Exames laboratoriais | 09,04 | Pendente |
| 16 | [T16](tasks/16-appointments.md) | Consultas e histórico clínico | 14,15 | Pendente |
| 17 | [T17](tasks/17-vaccination.md) | Vacinação | 09,04 | Pendente |
| 18 | [T18](tasks/18-symptoms.md) | Diário de sintomas | 04 | Pendente |
| 19 | [T19](tasks/19-activities.md) | Atividades físicas e treinos | 04 | Pendente |
| 20 | [T20](tasks/20-wellness.md) | Sono e bem-estar emocional | 04 | Pendente |
| 21 | [T21](tasks/21-timeline.md) | Calendário e linha do tempo | 05,06,07,10,12,14,15,16,17,18,19,20 | Pendente |
| 22 | [T22](tasks/22-reminders.md) | Lembretes e notificações | 08,10,14,15,16,17,21 | Pendente |
| 23 | [T23](tasks/23-sharing.md) | Ficha de emergência e compartilhamento | 03,09,14,21 | Pendente |
| 24 | [T24](tasks/24-data_io.md) | Importação e exportação | 05,06,07,09,10,12,13,14,15,16,17,18,19,20 | Pendente |
| 25 | [T25](tasks/25-analytics.md) | Estatísticas, correlações e tendências | 21 | Pendente |
| 26 | [T26](tasks/26-reports.md) | Relatórios PDF, Excel e resumos | 22,24,25,23 | Pendente |
| 27 | [T27](tasks/27-administration.md) | Painel administrativo SaaS e privacidade | 02,09,22,24 | Pendente |
| 28 | [T28](tasks/28-offline.md) | PWA e sincronização | 04,05,06,07,10,12,14,15,16,17,18,19,20 | Pendente |
| 29 | [T29](tasks/29-operations.md) | Observabilidade, backup e deploy | 27,28,26 | Pendente |
| 30 | [T30](tasks/30-release.md) | Homologação V1.0 | 29 | Pendente |

Futuro: ver docs/requirements/06-roadmap-futuro.md. Não iniciar sem aprovação.
