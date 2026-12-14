"""Database connection and schema management."""

from __future__ import annotations

import logging
from collections.abc import Iterator
from contextlib import contextmanager

import psycopg2
from psycopg2.extensions import connection as Connection

from pg_pipeline.config import SCHEMA_PATH, Settings
from pg_pipeline.errors import DatabaseUnavailable

log = logging.getLogger(__name__)


@contextmanager
def connect(settings: Settings) -> Iterator[Connection]:
    """Yield a connection that commits on success and rolls back on error."""
    try:
        conn = psycopg2.connect(
            host=settings.db_host,
            port=settings.db_port,
            dbname=settings.db_name,
            user=settings.db_user,
            password=settings.db_password,
            connect_timeout=settings.db_connect_timeout,
            application_name="pg_pipeline",
        )
    except psycopg2.OperationalError as exc:
        target = f"{settings.db_host}:{settings.db_port}/{settings.db_name}"
        reason = str(exc).strip().splitlines()[0] if str(exc).strip() else type(exc).__name__
        raise DatabaseUnavailable(f"cannot connect to PostgreSQL at {target}: {reason}") from exc
    try:
        with conn:
            yield conn
    finally:
        conn.close()


def create_schema(settings: Settings) -> None:
    """Drop and recreate all tables from the bundled schema.sql."""
    sql = SCHEMA_PATH.read_text(encoding="utf-8")
    with connect(settings) as conn, conn.cursor() as cur:
        cur.execute(sql)
    log.info("Schema created from %s", SCHEMA_PATH.name)
