from datetime import datetime
from decimal import Decimal

import pyarrow.parquet as pq
import pytest

from pg_pipeline.export import SCHEMAS, rows_to_table
from pg_pipeline.iceberg import load_iceberg

pytest.importorskip("pyiceberg")


def test_load_iceberg_roundtrip(settings):
    settings.output_dir.mkdir(parents=True)
    rows = [(1, "Widget", "Toys", Decimal("12.50"), 3, datetime(2026, 1, 1))]
    pq.write_table(
        rows_to_table(rows, SCHEMAS["products"]), settings.output_dir / "products.parquet"
    )
    assert load_iceberg(settings) == {"products": 1}
    # Idempotent: a second load replaces rather than duplicates.
    assert load_iceberg(settings) == {"products": 1}
