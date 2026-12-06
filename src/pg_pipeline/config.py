"""Runtime configuration, read from environment variables (and an optional .env file)."""

from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path

from dotenv import load_dotenv

PROJECT_ROOT = Path(__file__).resolve().parents[2]
SCHEMA_PATH = PROJECT_ROOT / "sql" / "schema.sql"


@dataclass(frozen=True)
class Settings:
    db_host: str = "localhost"
    db_port: int = 5432
    db_name: str = "pipeline_db"
    db_user: str = "pipeline_user"
    db_password: str = ""
    output_dir: Path = PROJECT_ROOT / "parquet_output"
    warehouse_dir: Path = PROJECT_ROOT / "warehouse"
    seed: int = 42

    @classmethod
    def from_env(cls) -> Settings:
        load_dotenv()
        env = os.environ
        return cls(
            db_host=env.get("DB_HOST", cls.db_host),
            db_port=int(env.get("DB_PORT", cls.db_port)),
            db_name=env.get("DB_NAME", cls.db_name),
            db_user=env.get("DB_USER", cls.db_user),
            db_password=env.get("DB_PASSWORD", cls.db_password),
            output_dir=Path(env.get("OUTPUT_DIR", cls.output_dir)),
            warehouse_dir=Path(env.get("WAREHOUSE_DIR", cls.warehouse_dir)),
            seed=int(env.get("SEED", cls.seed)),
        )
