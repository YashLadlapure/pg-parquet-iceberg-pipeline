"""Synthetic e-commerce data generation."""

from __future__ import annotations

import logging
import random
from dataclasses import dataclass
from datetime import timedelta

from faker import Faker
from psycopg2.extras import execute_values

from pg_pipeline.config import Settings
from pg_pipeline.db import connect

log = logging.getLogger(__name__)

CATEGORIES = ("Electronics", "Clothing", "Books", "Home & Kitchen", "Sports", "Toys")
STATUSES = ("pending", "shipped", "delivered", "cancelled")


@dataclass(frozen=True)
class Volumes:
    customers: int = 200
    products: int = 80
    orders: int = 500
    max_items_per_order: int = 5


def generate(settings: Settings, volumes: Volumes = Volumes()) -> dict[str, int]:
    """Populate all tables in a single transaction. Returns row counts per table."""
    rng = random.Random(settings.seed)
    fake = Faker()
    Faker.seed(settings.seed)

    with connect(settings) as conn, conn.cursor() as cur:
        customer_ids = [
            row[0]
            for row in execute_values(
                cur,
                "INSERT INTO customers (first_name, last_name, email, city, country, created_at) "
                "VALUES %s RETURNING customer_id",
                [
                    (
                        fake.first_name(),
                        fake.last_name(),
                        fake.unique.email(),
                        fake.city(),
                        fake.country(),
                        fake.date_time_between(start_date="-2y", end_date="now"),
                    )
                    for _ in range(volumes.customers)
                ],
                fetch=True,
            )
        ]

        product_rows = execute_values(
            cur,
            "INSERT INTO products (name, category, unit_price, stock, created_at) "
            "VALUES %s RETURNING product_id, unit_price",
            [
                (
                    fake.catch_phrase()[:120],
                    rng.choice(CATEGORIES),
                    round(rng.uniform(5.0, 999.99), 2),
                    rng.randint(0, 500),
                    fake.date_time_between(start_date="-3y", end_date="-1y"),
                )
                for _ in range(volumes.products)
            ],
            fetch=True,
        )
        price_by_product = dict(product_rows)

        order_values = []
        for _ in range(volumes.orders):
            status = rng.choice(STATUSES)
            ordered_at = fake.date_time_between(start_date="-1y", end_date="now")
            shipped_at = (
                ordered_at + timedelta(days=rng.randint(1, 7))
                if status in ("shipped", "delivered")
                else None
            )
            order_values.append((rng.choice(customer_ids), status, ordered_at, shipped_at))
        order_ids = [
            row[0]
            for row in execute_values(
                cur,
                "INSERT INTO orders (customer_id, status, ordered_at, shipped_at) "
                "VALUES %s RETURNING order_id",
                order_values,
                fetch=True,
            )
        ]

        item_values = []
        for order_id in order_ids:
            count = min(rng.randint(1, volumes.max_items_per_order), len(price_by_product))
            for product_id in rng.sample(sorted(price_by_product), count):
                item_values.append(
                    (order_id, product_id, rng.randint(1, 10), price_by_product[product_id])
                )
        execute_values(
            cur,
            "INSERT INTO order_items (order_id, product_id, quantity, unit_price) VALUES %s",
            item_values,
        )

    counts = {
        "customers": len(customer_ids),
        "products": len(price_by_product),
        "orders": len(order_ids),
        "order_items": len(item_values),
    }
    log.info("Inserted rows: %s", counts)
    return counts
