#!/usr/bin/env bash
# test_clean_compose_boot (T01, AC-01.1/AC-01.2/AC-01.3)
#
# Sobe a stack em um projeto Compose ISOLADO com volumes vazios e verifica:
#   1. ready=200 e live=200 pela borda (nginx);
#   2. somente o nginx publica porta, e apenas em 127.0.0.1;
#   3. postgres parado -> ready=503 (envelope de erro), live continua 200;
#   4. postgres de volta -> ready=200.
# Remove ao final SOMENTE o projeto/volumes de teste que ele mesmo criou.
set -euo pipefail

ROOT="$(cd "$(dirname "$0")/../.." && pwd)"
PROJECT="minhasaude-boottest-$$"
PORT="${BOOTTEST_PORT:-18080}"
BASE="http://127.0.0.1:${PORT}"
ENV_FILE="${ENV_FILE:-$ROOT/.env.example}"
COMPOSE=(docker compose --project-directory "$ROOT" -f "$ROOT/compose.yaml" -p "$PROJECT" --env-file "$ENV_FILE")
export HTTP_PORT="$PORT"

fail() { echo "FALHA: $*" >&2; exit 1; }
pass() { echo "ok - $*"; }

cleanup() {
  echo "# limpando projeto de teste $PROJECT (somente volumes dele)"
  "${COMPOSE[@]}" down --volumes --remove-orphans >/dev/null 2>&1 || true
}
trap cleanup EXIT

status_of() { curl -s -o /dev/null -w '%{http_code}' --max-time 5 "$BASE$1" || true; }

wait_for() { # path expected timeout_s
  local deadline=$((SECONDS + $3))
  while (( SECONDS < deadline )); do
    [[ "$(status_of "$1")" == "$2" ]] && return 0
    sleep 2
  done
  return 1
}

# .env.example como .env do projeto isolado (valores fictícios).
[[ -f "$ROOT/.env" ]] || cp "$ENV_FILE" "$ROOT/.env"

echo "# subindo stack limpa ($PROJECT) na porta $PORT"
"${COMPOSE[@]}" up -d --build --wait --wait-timeout 300 >/dev/null

# Volumes novos e vazios: pertencem exclusivamente a este projeto.
for vol in pgdata redisdata; do
  docker volume inspect "${PROJECT}_${vol}" >/dev/null || fail "volume ${PROJECT}_${vol} ausente"
done
pass "volumes isolados criados para o projeto de teste"

wait_for /api/v1/health/ready 200 60 || fail "ready não retornou 200 na stack limpa"
[[ "$(status_of /api/v1/health/live)" == 200 ]] || fail "live != 200"
pass "stack limpa: live=200, ready=200"

body="$(curl -s "$BASE/api/v1/health/ready")"
[[ "$body" == '{"status":"ok"}' ]] || fail "corpo inesperado em ready: $body"
pass "health sem dados privados: $body"

# Somente nginx publica porta, e apenas em loopback.
while read -r svc ports; do
  [[ "$ports" == *"->"* ]] || continue
  [[ "$svc" == "nginx" ]] || fail "serviço interno publica porta em execução: $svc $ports"
  [[ "$ports" != *"0.0.0.0"* && "$ports" != *":::"* ]] || fail "nginx publicado fora de loopback: $ports"
done < <(docker ps --filter "label=com.docker.compose.project=$PROJECT" \
  --format '{{.Label "com.docker.compose.service"}} {{.Ports}}')
cfg_ports="$("${COMPOSE[@]}" config --format json | python3 -c '
import json,sys
cfg=json.load(sys.stdin)
for name,svc in cfg["services"].items():
    for p in svc.get("ports",[]):
        print(name, p.get("host_ip",""), p.get("published",""))')"
while read -r svc ip published_port; do
  [[ -z "$svc" ]] && continue
  [[ "$svc" == "nginx" ]] || fail "serviço $svc publica porta $published_port"
  [[ "$ip" == "127.0.0.1" ]] || fail "nginx publicado fora de loopback ($ip)"
done <<<"$cfg_ports"
pass "somente nginx publica porta, em 127.0.0.1"

echo "# parando postgres"
"${COMPOSE[@]}" stop postgres >/dev/null
wait_for /api/v1/health/ready 503 30 || fail "ready não retornou 503 com postgres parado"
[[ "$(status_of /api/v1/health/live)" == 200 ]] || fail "live deveria continuar 200 com postgres parado"
body="$(curl -s "$BASE/api/v1/health/ready")"
python3 -c 'import json,sys,uuid; b=json.loads(sys.argv[1]); assert b["code"]=="service_unavailable", b; uuid.UUID(b["request_id"]); assert "postgres" not in sys.argv[1].lower()' "$body" \
  || fail "envelope 503 inválido: $body"
pass "postgres parado: ready=503 sem detalhes internos, live=200"

echo "# religando postgres"
"${COMPOSE[@]}" start postgres >/dev/null
wait_for /api/v1/health/ready 200 60 || fail "ready não voltou a 200"
pass "postgres de volta: ready=200"

echo "test_clean_compose_boot: PASSOU"
