# Architecture

```
PostgreSQL (OLTP)  --validate-->  Parquet (zstd, fixed schema)  --append-->  Iceberg (SQL catalog)
```

## Design decisions

**Single package, one CLI.** Each stage is a plain function in its own module and is exposed as a subcommand, so stages can be run independently or composed by `run`. Failures return a non-zero exit code: `1` for failed validation, `2` for runtime errors such as an unreachable database, and `3` for invalid configuration.

**Atomic data generation.** All inserts happen in one transaction. A failure leaves the database as it was after `init-db`, never with partial data. Inserts are batched with `execute_values`.

**Realistic line items.** `order_items.unit_price` is copied from the product price at order time, mirroring how price snapshots work in production order systems.

**Validation before export.** `run` stops before writing any Parquet if an integrity check fails, so bad data never reaches the lake.

**Explicit Arrow schemas.** Parquet types are declared in `export.SCHEMAS` rather than inferred, so the output schema is stable across runs and independent of the data in a given batch. `NUMERIC(10,2)` becomes `decimal128(10,2)` to avoid floating-point money values, and non-null columns are marked required, which Iceberg preserves.

**Streaming export.** Tables are read through server-side cursors and written in batches of 50,000 rows, so memory use does not grow with table size.

**Iceberg load.** Tables are created in the `ecommerce` namespace of a SQLite-backed SQL catalog. Loading drops and recreates each table, so repeated runs are idempotent. Swapping in another catalog (REST, Glue) means changing `iceberg._catalog`.

**Fail fast on configuration.** Settings are parsed and range-checked once at start-up, and the password is never logged.

**Logs that machines can read.** Every stage logs its start and its duration. With `LOG_FORMAT=json` each line is a JSON object with fields like `stage`, `seconds`, `check` and `violations`, which log tools can filter without regex parsing.

**Container image.** The image installs the package with the Iceberg extra, runs as a non-root user and writes to `/data`. Compose waits for the PostgreSQL health check before starting it.

## Partitioning guidance

| Table | Suggested Iceberg partitioning | Reason |
|---|---|---|
| `orders` | `month(ordered_at)` | Time-range queries dominate |
| `order_items` | none | Prune by joining to `orders` |
| `customers`, `products` | none | Small dimension tables |

The local load creates unpartitioned tables; partition specs are recommended for production-sized data.

## Known limits

- Full-table export on every run; there is no incremental or CDC extraction.
- The local SQLite catalog is for single-writer development use.
