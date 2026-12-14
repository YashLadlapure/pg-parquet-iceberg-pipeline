"""Row-count and referential-integrity validation."""

from __future__ import annotations

import logging
from dataclasses import dataclass

from pg_pipeline.config import Settings
from pg_pipeline.db import connect

log = logging.getLogger(__name__)

TABLES = ("customers", "products", "orders", "order_items")


@dataclass(frozen=True)
class Check:
    name: str
    sql: str  # must return a single integer: the number of violating rows


CHECKS: tuple[Check, ...] = (
    Check(
        "orders without a customer",
        "SELECT COUNT(*) FROM orders o "
        "LEFT JOIN customers c USING (customer_id) WHERE c.customer_id IS NULL",
    ),
    Check(
        "order_items without an order",
        "SELECT COUNT(*) FROM order_items i "
        "LEFT JOIN orders o USING (order_id) WHERE o.order_id IS NULL",
    ),
    Check(
        "order_items without a product",
        "SELECT COUNT(*) FROM order_items i "
        "LEFT JOIN products p USING (product_id) WHERE p.product_id IS NULL",
    ),
    Check(
        "duplicate customer emails",
        "SELECT COUNT(*) - COUNT(DISTINCT email) FROM customers",
    ),
    Check(
        "orders shipped before they were placed",
        "SELECT COUNT(*) FROM orders WHERE shipped_at < ordered_at",
    ),
    Check(
        "shipped/delivered orders without shipped_at",
        "SELECT COUNT(*) FROM orders "
        "WHERE status IN ('shipped', 'delivered') AND shipped_at IS NULL",
    ),
    Check(
        "orders without items",
        "SELECT COUNT(*) FROM orders o "
        "WHERE NOT EXISTS (SELECT 1 FROM order_items i WHERE i.order_id = o.order_id)",
    ),
)


@dataclass(frozen=True)
class Result:
    check: Check
    violations: int

    @property
    def passed(self) -> bool:
        return self.violations == 0


def run_checks(settings: Settings) -> list[Result]:
    """Log row counts, then run every check and return its result."""
    results: list[Result] = []
    with connect(settings) as conn, conn.cursor() as cur:
        for table in TABLES:
            cur.execute(f"SELECT COUNT(*) FROM {table}")  # noqa: S608 - fixed identifiers
            log.info("%-12s %d rows", table, cur.fetchone()[0])
        for check in CHECKS:
            cur.execute(check.sql)
            result = Result(check, int(cur.fetchone()[0]))
            level = logging.INFO if result.passed else logging.ERROR
            log.log(
                level,
                "[%s] %s: %d",
                "PASS" if result.passed else "FAIL",
                check.name,
                result.violations,
                extra={"check": check.name, "violations": result.violations},
            )
            results.append(result)
    return results


def validate(settings: Settings) -> bool:
    """Run all checks. Returns True when every check passes."""
    return all(r.passed for r in run_checks(settings))
