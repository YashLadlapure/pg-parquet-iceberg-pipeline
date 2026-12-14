.PHONY: install db-up db-down run test test-unit coverage lint format docker-build docker-run clean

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

test-unit:
	pytest -m "not integration"

coverage:
	pytest --cov=pg_pipeline --cov-report=term-missing

lint:
	ruff check . && ruff format --check .

format:
	ruff check --fix . && ruff format .

docker-build:
	docker compose build pipeline

docker-run:
	mkdir -p data
	docker compose run --rm pipeline

clean:
	rm -rf parquet_output warehouse data .pytest_cache .ruff_cache .coverage
