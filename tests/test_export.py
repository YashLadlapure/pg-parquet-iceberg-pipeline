from datetime import datetime
from decimal import Decimal

import pyarrow.parquet as pq

from pg_pipeline.export import SCHEMAS, rows_to_table


def test_rows_to_table_respects_schema():
    rows = [(1, "A", "Books", Decimal("9.99"), 5, datetime(2026, 1, 1))]
    table = rows_to_table(rows, SCHEMAS["products"])
    assert table.schema.equals(SCHEMAS["products"])
    assert table.num_rows == 1


def test_empty_batch_yields_empty_table():
    assert rows_to_table([], SCHEMAS["orders"]).num_rows == 0


def test_nullable_columns_accept_none(tmp_path):
    rows = [(1, 1, "pending", datetime(2026, 1, 1), None)]
    path = tmp_path / "orders.parquet"
    pq.write_table(rows_to_table(rows, SCHEMAS["orders"]), path)
    assert pq.read_table(path).column("shipped_at").null_count == 1
