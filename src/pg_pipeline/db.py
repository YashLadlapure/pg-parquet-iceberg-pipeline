"""Database connection and schema management."""

from __future__ import annotations

import logging
from collections.abc import Iterator
from contextlib import contextmanager

import psycopg2
from psycopg2.extensions import connection as Connection

from pg_pipeline.config import SCHEMA_PATH, Settings

log = logging.getLogger(__name__)


@contextmanager
def connect(settings: Settings) -> Iterator[Connection]:
    """Yield a connection that commits on success and rolls back on error."""
    conn = psycopg2.connect(
        host=settings.db_host,
        port=settings.db_port,
        dbname=settings.db_name,
        user=settings.db_user,
        password=settings.db_password,
    )
    try:
        with conn:
            yield conn
    finally:
        conn.close()


def create_schema(settings: Settings) -> None:
    """(Re)create all tables from the bundled schema.sql."""
    sql = SCHEMA_PATH.read_text(encoding="utf-8")
    with connect(settings) as conn, conn.cursor() as cur:
        cur.execute(sql)
    log.info("Schema created from %s", SCHEMA_PATH.name)
