# ─────────────────────────────────────────────────────────
#  anthropic test — Developer Makefile
# ─────────────────────────────────────────────────────────

.PHONY: help up down build logs migrate test test-unit test-integration \
        lint lint-py lint-ts format format-py format-ts type-check-py type-check-ts \
        clean

# Default target
help:
	@echo ""
	@echo "  anthropic test — Available targets"
	@echo ""
	@echo "  Docker"
	@echo "    make up          Start all services (detached)"
	@echo "    make down        Stop all services"
	@echo "    make build       Rebuild Docker images"
	@echo "    make logs        Tail all service logs"
	@echo "    make migrate     Run pending DB migrations"
	@echo ""
	@echo "  Testing"
	@echo "    make test            Run all Python tests"
	@echo "    make test-unit       Run Python unit tests only"
	@echo "    make test-integration Run integration tests (needs DB)"
	@echo ""
	@echo "  Code quality"
	@echo "    make lint            Lint Python + TypeScript"
	@echo "    make format          Format Python + TypeScript"
	@echo "    make type-check-py   Mypy type check"
	@echo "    make type-check-ts   TypeScript type check"
	@echo ""
	@echo "  Misc"
	@echo "    make clean       Remove build artefacts"
	@echo ""

# ── Docker ────────────────────────────────────────────────

up:
	docker compose up -d

down:
	docker compose down

build:
	docker compose build

logs:
	docker compose logs -f

migrate:
	docker compose run --rm migrate

# ── Testing ───────────────────────────────────────────────

test:
	pytest tests/ -v --cov=src --cov-report=term-missing

test-unit:
	pytest tests/unit -v -m unit

test-integration:
	pytest tests/integration -v -m integration

# ── Linting ───────────────────────────────────────────────

lint: lint-py lint-ts

lint-py:
	ruff check src/ tests/

lint-ts:
	npm run lint

# ── Formatting ────────────────────────────────────────────

format: format-py format-ts

format-py:
	ruff format src/ tests/

format-ts:
	npm run format

# ── Type checking ─────────────────────────────────────────

type-check-py:
	mypy src/

type-check-ts:
	npm run type-check

# ── Clean ─────────────────────────────────────────────────

clean:
	find . -type d -name __pycache__ -exec rm -rf {} + 2>/dev/null || true
	find . -type d -name .pytest_cache -exec rm -rf {} + 2>/dev/null || true
	find . -type d -name .mypy_cache -exec rm -rf {} + 2>/dev/null || true
	find . -type d -name .ruff_cache -exec rm -rf {} + 2>/dev/null || true
	find . -type d -name htmlcov -exec rm -rf {} + 2>/dev/null || true
	rm -rf .next/ out/ coverage/ 2>/dev/null || true
	@echo "Cleaned build artefacts."
