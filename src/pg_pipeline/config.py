"""Runtime configuration, read from environment variables and an optional .env file."""

from __future__ import annotations

import os
from collections.abc import Mapping
from dataclasses import dataclass
from pathlib import Path

from dotenv import load_dotenv

from pg_pipeline.errors import ConfigError

SCHEMA_PATH = Path(__file__).with_name("schema.sql")

LOG_LEVELS = ("DEBUG", "INFO", "WARNING", "ERROR")
LOG_FORMATS = ("text", "json")


@dataclass(frozen=True)
class Settings:
    db_host: str = "localhost"
    db_port: int = 5432
    db_name: str = "pipeline_db"
    db_user: str = "pipeline_user"
    db_password: str = ""
    db_connect_timeout: int = 10
    output_dir: Path = Path("parquet_output")
    warehouse_dir: Path = Path("warehouse")
    seed: int = 42
    log_level: str = "INFO"
    log_format: str = "text"

    @classmethod
    def from_env(cls, env: Mapping[str, str] | None = None) -> Settings:
        if env is None:
            load_dotenv()
            env = os.environ

        settings = cls(
            db_host=env.get("DB_HOST", cls.db_host),
            db_port=_int(env, "DB_PORT", cls.db_port),
            db_name=env.get("DB_NAME", cls.db_name),
            db_user=env.get("DB_USER", cls.db_user),
            db_password=env.get("DB_PASSWORD", cls.db_password),
            db_connect_timeout=_int(env, "DB_CONNECT_TIMEOUT", cls.db_connect_timeout),
            output_dir=Path(env.get("OUTPUT_DIR", cls.output_dir)),
            warehouse_dir=Path(env.get("WAREHOUSE_DIR", cls.warehouse_dir)),
            seed=_int(env, "SEED", cls.seed),
            log_level=env.get("LOG_LEVEL", cls.log_level).upper(),
            log_format=env.get("LOG_FORMAT", cls.log_format).lower(),
        )
        settings.check()
        return settings

    def check(self) -> None:
        """Raise ConfigError if any value is out of range."""
        if not 1 <= self.db_port <= 65535:
            raise ConfigError(f"DB_PORT must be between 1 and 65535, got {self.db_port}")
        if self.db_connect_timeout <= 0:
            raise ConfigError("DB_CONNECT_TIMEOUT must be a positive number of seconds")
        if self.log_level not in LOG_LEVELS:
            raise ConfigError(f"LOG_LEVEL must be one of {', '.join(LOG_LEVELS)}")
        if self.log_format not in LOG_FORMATS:
            raise ConfigError(f"LOG_FORMAT must be one of {', '.join(LOG_FORMATS)}")

    def describe(self) -> dict[str, object]:
        """Settings safe to log: everything except the password."""
        return {
            "db": f"{self.db_user}@{self.db_host}:{self.db_port}/{self.db_name}",
            "output_dir": str(self.output_dir),
            "warehouse_dir": str(self.warehouse_dir),
            "seed": self.seed,
        }


def _int(env: Mapping[str, str], key: str, default: int) -> int:
    raw = env.get(key)
    if raw is None or raw == "":
        return default
    try:
        return int(raw)
    except ValueError:
        raise ConfigError(f"{key} must be an integer, got {raw!r}") from None
