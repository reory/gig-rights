.DEFAULT_GOAL := help
.PHONY: help install lock run test lint format format-check check up down restart build logs test-docker cli-batch cli-classify clean

help: ## Show available commands
	@grep -E '^[a-zA-Z_-]+:.*## ' $(MAKEFILE_LIST) | sort | awk 'BEGIN {FS = ":.*## "}; {printf "\033[36m%-16s\033[0m %s\n", $$1, $$2}'
install: ## Sync local development dependencies
	uv sync --group dev
lock: ## Update dependency lockfile
	uv lock
run: ## Start local development API
	uv run uvicorn gig_rights.main:app --reload
test: ## Run local tests
	uv run pytest -v
lint: ## Check lint rules
	uv run ruff check .
format: ## Format Python files
	uv run ruff format .
format-check: ## Check Python formatting
	uv run ruff format --check .
check: lint format-check test ## Run quality checks
up: ## Start Docker API
	docker compose up -d
build: ## Build and start Docker API
	docker compose up -d --build
down: ## Stop Docker API (preserves volumes)
	docker compose down
restart: ## Restart Docker API
	docker compose restart
logs: ## Follow API logs
	docker compose logs -f api
test-docker: ## Run tests in an isolated container
	docker compose run --rm --no-deps api pytest -v
cli-batch: ## Process sample CSV in Docker
	docker compose run --rm --no-deps api gig-rights batch-csv data/test_pay_periods.csv
cli-classify: ## Example classification in Docker
	docker compose run --rm --no-deps api gig-rights classify --hours 0
clean: ## Remove generated Python caches
	find . -type d -name __pycache__ -prune -exec rm -rf {} +
	find . -type f -name '*.pyc' -delete
	rm -rf .pytest_cache .coverage