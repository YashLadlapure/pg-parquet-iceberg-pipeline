"""Export PostgreSQL tables to Parquet with explicit, stable schemas."""

from __future__ import annotations

import logging
from collections.abc import Sequence
from pathlib import Path

import pyarrow as pa
import pyarrow.parquet as pq
from psycopg2.extensions import connection as Connection

from pg_pipeline.config import Settings
from pg_pipeline.db import connect

log = logging.getLogger(__name__)

BATCH_SIZE = 50_000

SCHEMAS: dict[str, pa.Schema] = {
    "customers": pa.schema(
        [
            pa.field("customer_id", pa.int32(), nullable=False),
            pa.field("first_name", pa.string(), nullable=False),
            pa.field("last_name", pa.string(), nullable=False),
            pa.field("email", pa.string(), nullable=False),
            pa.field("city", pa.string()),
            pa.field("country", pa.string()),
            pa.field("created_at", pa.timestamp("us"), nullable=False),
        ]
    ),
    "products": pa.schema(
        [
            pa.field("product_id", pa.int32(), nullable=False),
            pa.field("name", pa.string(), nullable=False),
            pa.field("category", pa.string()),
            pa.field("unit_price", pa.decimal128(10, 2), nullable=False),
            pa.field("stock", pa.int32(), nullable=False),
            pa.field("created_at", pa.timestamp("us"), nullable=False),
        ]
    ),
    "orders": pa.schema(
        [
            pa.field("order_id", pa.int32(), nullable=False),
            pa.field("customer_id", pa.int32(), nullable=False),
            pa.field("status", pa.string(), nullable=False),
            pa.field("ordered_at", pa.timestamp("us"), nullable=False),
            pa.field("shipped_at", pa.timestamp("us")),
        ]
    ),
    "order_items": pa.schema(
        [
            pa.field("item_id", pa.int32(), nullable=False),
            pa.field("order_id", pa.int32(), nullable=False),
            pa.field("product_id", pa.int32(), nullable=False),
            pa.field("quantity", pa.int32(), nullable=False),
            pa.field("unit_price", pa.decimal128(10, 2), nullable=False),
        ]
    ),
}


def rows_to_table(rows: Sequence[tuple], schema: pa.Schema) -> pa.Table:
    """Convert row tuples (in schema column order) to an Arrow table."""
    columns = list(zip(*rows, strict=True)) if rows else [()] * len(schema)
    return pa.table(
        {f.name: pa.array(col, type=f.type) for f, col in zip(schema, columns, strict=True)},
        schema=schema,
    )


def export_table(conn: Connection, table: str, out_dir: Path) -> int:
    """Stream one table into ``<out_dir>/<table>.parquet``. Returns the row count."""
    schema = SCHEMAS[table]
    columns = ", ".join(schema.names)
    path = out_dir / f"{table}.parquet"
    total = 0
    with (
        conn.cursor(name=f"export_{table}") as cur,
        pq.ParquetWriter(path, schema, compression="zstd") as writer,
    ):
        cur.execute(f"SELECT {columns} FROM {table} ORDER BY 1")  # noqa: S608
        while batch := cur.fetchmany(BATCH_SIZE):
            writer.write_table(rows_to_table(batch, schema))
            total += len(batch)
    log.info("Exported %-12s %7d rows -> %s", table, total, path)
    return total


def export_all(settings: Settings) -> dict[str, int]:
    """Export every table in SCHEMAS. Returns row counts per table."""
    settings.output_dir.mkdir(parents=True, exist_ok=True)
    with connect(settings) as conn:
        return {t: export_table(conn, t, settings.output_dir) for t in SCHEMAS}
