# Gates do Minha Saúde (docs/testing/01-estrategia.md). Tudo roda em contêineres
# com versões fixadas; nenhum alvo apaga volumes de dados.
SHELL := /bin/bash
.SHELLFLAGS := -eu -o pipefail -c
.DEFAULT_GOAL := help

COMPOSE := docker compose
# uid/gid do host para contêineres de dev que gravam no bind mount (ver compose.yaml).
export HOST_UID := $(shell id -u)
export HOST_GID := $(shell id -g)
RUN_BACKEND := $(COMPOSE) run --rm --no-deps -e DJANGO_SETTINGS_MODULE=config.settings.test backend
RUN_FRONTEND := $(COMPOSE) run --rm --no-deps frontend
E2E_COMPOSE := docker compose -p minhasaude-e2e -f compose.yaml -f compose.e2e.yaml
E2E_PORT ?= 18081
GITLEAKS_IMAGE := zricethezav/gitleaks:v8.30.1

.PHONY: help env up down logs lint test-backend test-frontend test-e2e test-compose-boot \
	test-security test-load restore-test check

help: ## Lista os alvos disponíveis
	@grep -E '^[a-z-]+:.*## ' $(MAKEFILE_LIST) | awk -F':.*## ' '{printf "  %-18s %s\n", $$1, $$2}'

env: ## Cria .env a partir de .env.example (valores fictícios) se ausente
	@test -f .env || { cp .env.example .env; echo ".env criado a partir de .env.example"; }

up: env ## Sobe a stack de desenvolvimento e aguarda healthchecks
	$(COMPOSE) up -d --build --wait

down: ## Para a stack (preserva volumes)
	$(COMPOSE) down

logs: ## Acompanha logs da stack
	$(COMPOSE) logs -f

lint: env ## Ruff (lint+formato), ESLint e checagem de tipos
	$(COMPOSE) build backend frontend
	$(RUN_BACKEND) sh -c "ruff check . && ruff format --check ."
	$(RUN_FRONTEND) sh -c "npm run lint && npm run typecheck"

test-backend: env ## Pytest com PostgreSQL real, cobertura e teste de contrato
	$(COMPOSE) build backend
	$(COMPOSE) up -d --wait postgres redis
	$(RUN_BACKEND) sh -c "python manage.py makemigrations --check --dry-run && pytest -p no:cacheprovider --cov --cov-report=term-missing:skip-covered"

test-frontend: env ## Vitest (unitários e componentes)
	$(COMPOSE) build frontend
	$(RUN_FRONTEND) npm test

test-e2e: env ## Playwright (build de produção, projeto isolado) em 360/768/1440 px, com axe
	HTTP_PORT=$(E2E_PORT) $(E2E_COMPOSE) --profile e2e build
	HTTP_PORT=$(E2E_PORT) $(E2E_COMPOSE) up -d --wait; \
	status=0; HTTP_PORT=$(E2E_PORT) $(E2E_COMPOSE) --profile e2e run --rm e2e || status=$$?; \
	HTTP_PORT=$(E2E_PORT) $(E2E_COMPOSE) --profile e2e down --volumes --remove-orphans; \
	exit $$status

test-compose-boot: env ## Stack limpa isolada: ready 200/503, live 200, portas internas fechadas
	infrastructure/scripts/test_clean_compose_boot.sh

test-security: env ## Auditoria de dependências (pip-audit, npm audit) e varredura de segredos no Git
	$(COMPOSE) build backend frontend
	docker run --rm -e HOME=/tmp minhasaude-backend:dev sh -c "uv export --frozen --format requirements-txt --no-emit-project -o /tmp/req.txt -q && pip-audit --strict --require-hashes --disable-pip -r /tmp/req.txt"
	docker run --rm -v "$(CURDIR)/frontend/package.json:/audit/package.json:ro" -v "$(CURDIR)/frontend/package-lock.json:/audit/package-lock.json:ro" -w /audit minhasaude-frontend:dev npm audit --audit-level=high
	docker run --rm -v "$(CURDIR):/repo:ro" $(GITLEAKS_IMAGE) git /repo --redact --no-banner

test-load: ## Teste de carga (implementado na T29)
	@echo "test-load: não implementado. Responsável: T29 (k6, 20 usuários, 10 mil registros sintéticos/conta)." >&2; exit 1

restore-test: ## Teste de restauração de backup (implementado na T29)
	@echo "restore-test: não implementado. Responsável: T29 (backup local criptografado)." >&2; exit 1

check: lint test-backend test-frontend test-security test-e2e test-compose-boot ## Todos os gates da T01
	@echo "check: todos os gates passaram."
