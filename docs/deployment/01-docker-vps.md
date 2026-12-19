# Infraestrutura Docker — especificação (sem compose executável)
| Serviço | Rede | Volume | Saúde |
|---|---|---|---|
| nginx | edge/app | certificados/config RO | HTTPS /health |
| frontend | app | nenhum persistente | /health interno |
| backend | app/data | nenhum persistente | /api/v1/health/ready |
| postgres | data | pgdata | pg_isready |
| redis | data | redisdata | ping |
| celery_worker | data/app | nenhum | heartbeat |
| celery_beat | data | beatstate | heartbeat (uma instância) |
| minio | data | miniodata | readiness |
| prometheus | ops | metrics | ready |
| grafana | ops | grafanadata | health |
| postgres_exporter / node_exporter | ops | mounts RO necessários | scrape |
| backup | data | backupdata separado | resultado e idade |
Sentry self-host só após medir VPS; não usar externo automaticamente. Expor 80/443 via nginx e SSH restrito; Grafana/admin operacionais via VPN ou allowlist. Sem portas postgres/redis/minio públicas. Containers não root quando possível, drop capabilities, limites CPU/memória, tags/digests fixos, healthchecks, secrets. Desenvolvimento: dados sintéticos, bind mounts, hot reload; produção: imagens imutáveis, DEBUG=false, hosts e CSRF origins explícitos. .env.example contém somente nomes e valores dummy: DJANGO_SECRET_KEY,DATABASE_URL,REDIS_URL,MINIO_ENDPOINT,MINIO_ACCESS_KEY,MINIO_SECRET_KEY,SMTP_HOST,SMTP_PORT,SMTP_USER,SMTP_PASSWORD,GOOGLE_CLIENT_ID,GOOGLE_CLIENT_SECRET,APPLE_CLIENT_ID,APPLE_TEAM_ID,APPLE_KEY_ID,APPLE_PRIVATE_KEY,WEB_PUSH_PUBLIC_KEY,WEB_PUSH_PRIVATE_KEY,SENTRY_DSN,REGISTRATION_OPEN. Nunca solicitar secrets no chat.
## VPS
Inventariar CPU/RAM/disco/OS e domínio/DNS antes de habilitar observabilidade; TLS válido, firewall, rotação, NTP UTC, disco com alertas. Não prometer dimensionamento sem carga. Sentry e métricas pesadas podem ser adiados condicionalmente. Runbook: health checks, logs por request_id, restart controlado, restore em ambiente isolado; não resetar volumes.
