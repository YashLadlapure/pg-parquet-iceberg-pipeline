"""Inspect exported Parquet files and suggest Iceberg partitioning."""

from __future__ import annotations

import logging
from pathlib import Path

import pyarrow.parquet as pq

log = logging.getLogger(__name__)

PARTITION_HINTS = {
    "orders": "month(ordered_at): time-series access pattern",
    "order_items": "none; join through orders for date pruning",
    "customers": "none; small dimension table",
    "products": "none; small dimension table",
}


def inspect_parquet(directory: Path) -> list[str]:
    """Log schema, row counts and partition hints. Returns the tables found."""
    files = sorted(directory.glob("*.parquet"))
    if not files:
        raise FileNotFoundError(f"No .parquet files in {directory}; run the export step first.")
    for path in files:
        meta = pq.ParquetFile(path)
        log.info(
            "%s: %d rows, %d columns", path.stem, meta.metadata.num_rows, len(meta.schema_arrow)
        )
        for field in meta.schema_arrow:
            log.info(
                "    %-14s %s%s", field.name, field.type, "" if field.nullable else " NOT NULL"
            )
        log.info("    partitioning: %s", PARTITION_HINTS.get(path.stem, "n/a"))
    return [p.stem for p in files]
