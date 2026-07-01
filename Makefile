.PHONY: dev test lint type web tables

dev:
	docker compose up --build

web:
	cd apps/web && pnpm dev

test:
	cd apps/api && uv run pytest --cov=app --cov-report=term-missing

lint:
	cd apps/api && uv run ruff check . && uv run ruff format --check .

type:
	cd apps/api && uv run mypy app

tables:
	docker compose exec api python -m scripts.create_tables
