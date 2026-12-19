# Registro ADR — baseline proposta
| ADR | Decisão | Consequência |
|---|---|---|
| 001 | Monólito modular + frontend desacoplado | Um deploy lógico, fronteiras de domínio explícitas |
| 002 | Sessões server-side e mesmo origin | CSRF e revogação; sem JWT em storage |
| 003 | MinIO privado | Autorizar acesso por objeto e backup coordenado |
| 004 | Apenas pendências offline | Sem histórico local; opt-in, descarte explícito |
| 005 | IA/integrações adiadas | Não instalar dependências/serviços futuros |
| 006 | Cadastro público projetado, release restrito até gate | 2FA admin e backup externo adiados, risco residual formal |
| 007 | Versões exatas fixadas no setup | Auditoria de compatibilidade e lockfile |
Status: decisões de planejamento, validar alterações por ADR antes da execução.
