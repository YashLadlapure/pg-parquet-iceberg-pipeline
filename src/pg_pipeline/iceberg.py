"""Load exported Parquet files into a local Apache Iceberg warehouse (SQL catalog).

Requires the optional ``iceberg`` extra: ``pip install -e ".[iceberg]"``.
"""

from __future__ import annotations

import logging
from pathlib import Path
from typing import TYPE_CHECKING

import pyarrow.parquet as pq

from pg_pipeline.config import Settings

if TYPE_CHECKING:
    from pyiceberg.catalog.sql import SqlCatalog

log = logging.getLogger(__name__)

NAMESPACE = "ecommerce"


def _catalog(warehouse: Path) -> SqlCatalog:
    from pyiceberg.catalog.sql import SqlCatalog

    warehouse.mkdir(parents=True, exist_ok=True)
    return SqlCatalog(
        "local",
        uri=f"sqlite:///{(warehouse / 'catalog.db').as_posix()}",
        warehouse=f"file://{warehouse.resolve().as_posix()}",
    )


def load_iceberg(settings: Settings) -> dict[str, int]:
    """Create (or replace) one Iceberg table per Parquet file. Returns row counts."""
    catalog = _catalog(settings.warehouse_dir)
    catalog.create_namespace_if_not_exists(NAMESPACE)
    files = sorted(settings.output_dir.glob("*.parquet"))
    if not files:
        raise FileNotFoundError(f"No .parquet files in {settings.output_dir}; run export first.")

    counts: dict[str, int] = {}
    for path in files:
        identifier = f"{NAMESPACE}.{path.stem}"
        if catalog.table_exists(identifier):
            catalog.drop_table(identifier)
        data = pq.read_table(path)
        table = catalog.create_table(identifier, schema=data.schema)
        table.append(data)
        counts[path.stem] = int(table.current_snapshot().summary["total-records"])
        log.info("Loaded %s (%d rows)", identifier, counts[path.stem])
    return counts
