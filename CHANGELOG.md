# Changelog

## 1.0.0

- Restructured into an installable package (`pg_pipeline`) with a single CLI.
- Explicit Arrow schemas, zstd Parquet output and streaming export.
- Real Iceberg load through PyIceberg's SQL catalog.
- Additional integrity checks; data generation is now atomic and batched.
- Line-item prices now snapshot the product price.
- Added tests, Ruff linting, Docker Compose for PostgreSQL and a GitHub Actions workflow.

## 0.1.0

- Initial script-based pipeline: schema, synthetic data, validation, Parquet export.
