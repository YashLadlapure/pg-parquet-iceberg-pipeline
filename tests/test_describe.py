from datetime import datetime

import pyarrow.parquet as pq
import pytest

from pg_pipeline.describe import inspect_parquet
from pg_pipeline.export import SCHEMAS, rows_to_table


def test_missing_directory_raises(tmp_path):
    with pytest.raises(FileNotFoundError, match="run the export step first"):
        inspect_parquet(tmp_path / "nothing-here")


def test_lists_exported_tables(tmp_path):
    rows = [(1, 7, "pending", datetime(2026, 1, 1), None)]
    pq.write_table(rows_to_table(rows, SCHEMAS["orders"]), tmp_path / "orders.parquet")
    assert inspect_parquet(tmp_path) == ["orders"]
