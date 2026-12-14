# pg-parquet-iceberg-pipeline

[![CI](https://github.com/YashLadlapure/pg-parquet-iceberg-pipeline/actions/workflows/ci.yml/badge.svg)](https://github.com/YashLadlapure/pg-parquet-iceberg-pipeline/actions/workflows/ci.yml)

A batch pipeline that moves an e-commerce database from PostgreSQL into Parquet files and Apache Iceberg tables. Before anything is exported, the data is checked for broken relationships and impossible values; if a single check fails, the run stops and nothing is written.

![Pipeline run](docs/pipeline-run.gif)

## How it works

```
PostgreSQL ──► validate ──► Parquet (zstd) ──► Iceberg
 4 tables      7 checks      fixed schemas      SQL catalog
```

The pipeline is a set of stages. Each one can be run on its own, and `run` chains them:

1. **init-db** creates `customers`, `products`, `orders` and `order_items` with primary keys, foreign keys, `CHECK` constraints and indexes on the join columns.
2. **generate** fills the tables with seeded fake data in one transaction, so the same seed always gives the same rows.
3. **validate** runs the integrity checks listed below. Any violation stops the pipeline with exit code 1.
4. **export** streams each table through a server-side cursor into a Parquet file, 50,000 rows at a time, using a declared Arrow schema.
5. **inspect** prints each file's schema and row count, with a suggested Iceberg partitioning.
6. **iceberg-load** creates one Iceberg table per file in a local SQLite-backed catalog and appends the data.

More detail on the design is in [docs/architecture.md](docs/architecture.md).

## Running it

### With Docker

Needs Docker with Compose v2.

```bash
cp .env.example .env            # set DB_PASSWORD
make docker-run                 # same as: mkdir -p data && docker compose run --rm pipeline
```

Compose starts PostgreSQL, waits for its health check, then runs the pipeline image once. Output lands in `./data/parquet_output` and `./data/warehouse`.

### Locally

Needs Python 3.10+ and a PostgreSQL 14+ server (`make db-up` starts one in Docker).

```bash
python -m venv .venv && source .venv/bin/activate
pip install -e ".[iceberg]"
cp .env.example .env
make db-up
python -m pg_pipeline run
```

Run a single stage with `python -m pg_pipeline <stage>`. `-v` turns on debug logs and `--log-format json` prints one JSON object per line. If `pyiceberg` isn't installed, `run` finishes the Parquet stages and skips the Iceberg load with a warning.

## Configuration

Everything is read from environment variables, with an optional `.env` file. Values are checked at start-up, so a typo such as `DB_PORT=54x2` fails immediately with a clear message instead of halfway through a run.

| Variable | Default | |
|---|---|---|
| `DB_HOST` / `DB_PORT` | `localhost` / `5432` | PostgreSQL address |
| `DB_NAME` / `DB_USER` / `DB_PASSWORD` | `pipeline_db` / `pipeline_user` / empty | Credentials |
| `DB_CONNECT_TIMEOUT` | `10` | Seconds to wait for a connection |
| `OUTPUT_DIR` | `parquet_output` | Where Parquet files go |
| `WAREHOUSE_DIR` | `warehouse` | Iceberg catalog and table data |
| `SEED` | `42` | Seed for the generated data |
| `LOG_LEVEL` | `INFO` | `DEBUG`, `INFO`, `WARNING` or `ERROR` |
| `LOG_FORMAT` | `text` | `text`, or `json` for log collectors |

## Data quality checks

Each check is a SQL query that counts violating rows. The pipeline only continues when every count is zero.

| Check | Catches |
|---|---|
| orders without a customer | orphaned orders |
| order_items without an order | orphaned line items |
| order_items without a product | line items pointing at deleted products |
| duplicate customer emails | the same email on two customers |
| orders shipped before they were placed | `shipped_at` earlier than `ordered_at` |
| shipped/delivered orders without shipped_at | status and timestamp out of step |
| orders without items | empty orders |

The integration tests break the data in each of these ways and confirm that the matching check fails.

## Exit codes

| Code | Meaning |
|---|---|
| 0 | Success |
| 1 | An integrity check failed |
| 2 | Runtime error, e.g. the database is unreachable |
| 3 | Invalid configuration |

These make the pipeline safe to call from cron, Airflow or a CI job, since a failed run never looks like a successful one.

## Testing

```bash
pip install -e ".[dev]"
make lint         # ruff
make test-unit    # no database needed
make test         # unit + integration (needs PostgreSQL, skipped if unreachable)
make coverage
```

GitHub Actions runs lint and the full test suite on Python 3.10 and 3.12 against a PostgreSQL 16 service, then builds the Docker image and runs the whole pipeline in containers.

## Design decisions

- **Validate before export.** Bad data is cheapest to fix in the source system. Stopping before the first Parquet file is written means the lake never holds a half-checked load.
- **Declared Parquet schemas.** Types come from `export.SCHEMAS`, not from whatever the first batch looks like. Money stays `decimal128(10, 2)` instead of turning into floats, and `NOT NULL` columns stay required in Iceberg.
- **Streaming export.** A server-side cursor and batched writes keep memory flat as tables grow.
- **One transaction for data generation.** A failed insert leaves empty tables, never a partial dataset.
- **Idempotent Iceberg load.** Each run replaces the tables, so re-running gives the same result. Switching to a REST or Glue catalog only means changing `iceberg._catalog`.

## Limitations

- Every run is a full reload; there's no incremental or change-data-capture extraction yet.
- The SQLite catalog is for local, single-writer use.
- Iceberg tables are created unpartitioned; `inspect` suggests a spec (`month(ordered_at)` for `orders`) for larger data.

## Project layout

```
src/pg_pipeline/
  cli.py        stage registry, exit codes
  config.py     settings from env, with validation
  db.py         connections and schema setup
  generate.py   seeded fake data
  validate.py   integrity checks
  export.py     PostgreSQL → Parquet
  describe.py   Parquet inspection
  iceberg.py    Parquet → Iceberg
  logs.py       text and JSON logging
  schema.sql    DDL
tests/          unit and integration tests
```

## Tech stack

Python, PostgreSQL 16, psycopg2, PyArrow, PyIceberg, Faker, pytest, Ruff, Docker, GitHub Actions.

## License

[MIT](LICENSE)
