# Changelog

## 1.1.0

- Settings are validated at start-up; new `DB_CONNECT_TIMEOUT`, `LOG_LEVEL` and `LOG_FORMAT` options.
- Distinct exit codes for failed checks (1), runtime errors (2) and bad configuration (3).
- Optional JSON logs, with per-stage timings and per-check results as fields.
- Clear error message when PostgreSQL can't be reached.
- Dockerfile for the pipeline and a `pipeline` service in Docker Compose.
- Tests for every integrity check, CLI exit codes, config parsing and logging; coverage in CI.
- CI builds the image and runs the full pipeline in containers.

## 1.0.0

- Restructured into an installable package (`pg_pipeline`) with a single CLI.
- Explicit Arrow schemas, zstd Parquet output and streaming export.
- Real Iceberg load through PyIceberg's SQL catalog.
- Additional integrity checks; data generation is now atomic and batched.
- Line-item prices now snapshot the product price.
- Added tests, Ruff linting, Docker Compose for PostgreSQL and a GitHub Actions workflow.

## 0.1.0

- Initial script-based pipeline: schema, synthetic data, validation, Parquet export.
