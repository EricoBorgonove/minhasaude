# Requisitos não funcionais (RNF)
Metas abaixo são propostas de engenharia a validar em VPS real, não medições realizadas.
| ID | Critério verificável |
|---|---|
| RNF-01 | Autorização por objeto em toda rota, inclusive filhos, arquivos, filas e agregações; testes com titulares A/B e staff. |
| RNF-02 | HTTPS e cookies seguros, CSRF, proteção contra XSS, SQL injection, SSRF, abuso de autenticação; nenhum segredo no Git. |
| RNF-03 | Interface 360/768/1440 px, teclado, foco visível, rótulos, contraste WCAG 2.2 AA como meta; tema claro/escuro. |
| RNF-04 | Proposta p95 <=500 ms leituras comuns e <=800 ms escritas comuns, 20 usuários simultâneos com 10 mil registros sintéticos por conta; medir em VPS; jobs assíncronos retornam 202. |
| RNF-05 | UTC no banco; fuso IANA por usuário, pt-BR na UI, datas ISO 8601 na API, tradução por chaves, Unicode. |
| RNF-06 | Backup diário criptografado; RPO alvo 24h, RTO alvo 4h, restauração mensal; desastre total VPS não coberto. |
| RNF-07 | Testes unitários, integração PostgreSQL, E2E, segurança e carga; nenhuma falha crítica; cobertura de domínio proposta >=80%, sem usar percentual como substituto de teste. |
| RNF-08 | OpenAPI interno versionado; Swagger/ReDoc apenas local/restrito; sem publicação pública. |
| RNF-09 | PWA cache shell estático, pendentes opt-in, privacidade e idempotência; online obrigatório para anexos e analytics. |
| RNF-10 | MinIO privado, quotas transacionais, jobs reexecutáveis, limites de uploads/rate-limit configuráveis. |
| RNF-11 | Logs estruturados sem conteúdo de saúde, métricas sem IDs de paciente, Sentry próprio condicionado a recursos. |
| RNF-12 | Documentação pt-BR, identificadores técnicos em inglês; lockfiles, revisão de dependências, builds reproduzíveis. |
