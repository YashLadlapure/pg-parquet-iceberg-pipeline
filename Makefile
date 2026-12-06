.PHONY: install db-up db-down run test lint format

install:
	pip install -e ".[dev]"

db-up:
	docker compose up -d --wait postgres

db-down:
	docker compose down

run:
	python -m pg_pipeline run

test:
	pytest

lint:
	ruff check . && ruff format --check .

format:
	ruff check --fix . && ruff format .
