# pg-parquet-iceberg-pipeline

[![CI](https://github.com/YashLadlapure/pg-parquet-iceberg-pipeline/actions/workflows/ci.yml/badge.svg)](https://github.com/YashLadlapure/pg-parquet-iceberg-pipeline/actions/workflows/ci.yml)
[![License: MIT](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE)
![Python 3.10+](https://img.shields.io/badge/python-3.10%2B-blue)

A batch data pipeline that takes a relational e-commerce OLTP schema in PostgreSQL, validates its referential integrity, exports it to Parquet with explicit schemas, and loads it into Apache Iceberg tables.

![Pipeline run](docs/pipeline-run.gif)

## What it does

| Stage | Command | Description |
|---|---|---|
| Schema | `init-db` | Creates `customers`, `products`, `orders`, `order_items` with PK/FK/CHECK constraints and FK indexes |
| Data | `generate` | Inserts reproducible synthetic data (seeded) in a single transaction |
| Validate | `validate` | Runs referential and business-rule checks; exits non-zero on any violation |
| Export | `export` | Streams each table to Parquet (zstd) using a fixed Arrow schema, with `NUMERIC(10,2)` mapped to `decimal128(10,2)` |
| Inspect | `inspect` | Prints Parquet schemas and suggested Iceberg partitioning |
| Load | `iceberg-load` | Creates Iceberg tables in a local SQL catalog (SQLite) and appends the data |
| All | `run` | Executes the stages above in order and stops if validation fails |

See [docs/architecture.md](docs/architecture.md) for design notes.

## Quick start

Requirements: Python 3.10+, Docker (or any PostgreSQL 14+ instance).

```bash
git clone https://github.com/YashLadlapure/pg-parquet-iceberg-pipeline.git
cd pg-parquet-iceberg-pipeline

python -m venv .venv && source .venv/bin/activate   # Windows: .venv\Scripts\Activate.ps1
pip install -e ".[iceberg]"

cp .env.example .env          # set DB_PASSWORD
docker compose up -d --wait postgres

python -m pg_pipeline run
```

Output:

```
parquet_output/   customers.parquet, products.parquet, orders.parquet, order_items.parquet
warehouse/        Iceberg catalog (catalog.db) and table data, namespace "ecommerce"
```

Run a single stage with `python -m pg_pipeline <command>`; use `-v` for debug logging. Without the `iceberg` extra, `run` completes the Parquet stages and skips the Iceberg load.

## Configuration

Settings come from environment variables or a `.env` file (see [.env.example](.env.example)).

| Variable | Default | Purpose |
|---|---|---|
| `DB_HOST`, `DB_PORT` | `localhost`, `5432` | PostgreSQL endpoint |
| `DB_NAME`, `DB_USER`, `DB_PASSWORD` | `pipeline_db`, `pipeline_user`, empty | Credentials |
| `OUTPUT_DIR` | `./parquet_output` | Parquet destination |
| `WAREHOUSE_DIR` | `./warehouse` | Iceberg warehouse and catalog |
| `SEED` | `42` | Seed for reproducible data |

## Data quality checks

`validate` fails the pipeline if any of these returns a non-zero count:

- orders without a customer; order items without an order or a product
- duplicate customer emails
- orders shipped before they were placed
- shipped or delivered orders with no `shipped_at`
- orders with no items

## Development

```bash
pip install -e ".[dev]"
make lint      # ruff check + format check
make test      # pytest; integration tests need PostgreSQL and skip if unreachable
```

CI runs lint and the full test suite, including integration tests against a PostgreSQL 16 service, on Python 3.10 and 3.12. See [CONTRIBUTING.md](CONTRIBUTING.md).

## Project layout

```
src/pg_pipeline/   config, db, generate, validate, export, describe, iceberg, cli
src/pg_pipeline/schema.sql   DDL
tests/             unit and integration tests
docs/              architecture notes
```

## Tech stack

PostgreSQL 16, psycopg2, Faker, PyArrow (Parquet), PyIceberg, pytest, Ruff, GitHub Actions.

## Author

Yash Ladlapure, B.Tech CSE, MIT World Peace University, Pune.
[GitHub](https://github.com/YashLadlapure) | [Portfolio](https://yashladlapure.github.io/portfolio-website/)

## License

[MIT](LICENSE)
