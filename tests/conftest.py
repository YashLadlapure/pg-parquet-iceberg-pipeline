from dataclasses import replace

import pytest

from pg_pipeline.config import Settings
from pg_pipeline.db import connect


@pytest.fixture
def settings(tmp_path):
    return replace(
        Settings.from_env(),
        output_dir=tmp_path / "parquet",
        warehouse_dir=tmp_path / "warehouse",
    )


@pytest.fixture
def pg_settings(settings):
    try:
        with connect(settings):
            pass
    except Exception as exc:  # noqa: BLE001
        pytest.skip(f"PostgreSQL not reachable: {exc}")
    return settings
