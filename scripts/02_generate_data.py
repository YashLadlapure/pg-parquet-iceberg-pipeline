"""
Step 2: Generate and insert realistic fake data using Faker.
Insert order: customers -> products -> orders -> order_items
"""
import random
from datetime import datetime, timedelta
from faker import Faker
from db_connection import get_connection

faker = Faker()
random.seed(42)
Faker.seed(42)

# ---- Tunable constants ------------------------------------------------
NUM_CUSTOMERS    = 200
NUM_PRODUCTS     = 80
NUM_ORDERS       = 500
MAX_ITEMS_PER_ORDER = 5
# -----------------------------------------------------------------------

CATEGORIES = ["Electronics", "Clothing", "Books", "Home & Kitchen", "Sports", "Toys"]
STATUSES   = ["pending", "shipped", "delivered", "cancelled"]


def insert_customers(cur) -> list[int]:
    emails_seen = set()
    ids = []
    inserted = 0
    while inserted < NUM_CUSTOMERS:
        email = faker.unique.email()
        if email in emails_seen:
            continue
        emails_seen.add(email)
        cur.execute(
            """
            INSERT INTO customers (first_name, last_name, email, city, country, created_at)
            VALUES (%s, %s, %s, %s, %s, %s)
            RETURNING customer_id
            """,
            (
                faker.first_name(),
                faker.last_name(),
                email,
                faker.city(),
                faker.country(),
                faker.date_time_between(start_date="-2y", end_date="now"),
            ),
        )
        ids.append(cur.fetchone()[0])
        inserted += 1
    print(f"  Inserted {len(ids)} customers.")
    return ids


def insert_products(cur) -> list[int]:
    ids = []
    for _ in range(NUM_PRODUCTS):
        cur.execute(
            """
            INSERT INTO products (name, category, unit_price, stock, created_at)
            VALUES (%s, %s, %s, %s, %s)
            RETURNING product_id
            """,
            (
                faker.catch_phrase()[:120],
                random.choice(CATEGORIES),
                round(random.uniform(5.0, 999.99), 2),
                random.randint(0, 500),
                faker.date_time_between(start_date="-3y", end_date="-1y"),
            ),
        )
        ids.append(cur.fetchone()[0])
    print(f"  Inserted {len(ids)} products.")
    return ids


def insert_orders(cur, customer_ids: list[int]) -> list[int]:
    ids = []
    for _ in range(NUM_ORDERS):
        status = random.choice(STATUSES)
        ordered_at = faker.date_time_between(start_date="-1y", end_date="now")
        shipped_at = None
        if status in ("shipped", "delivered"):
            shipped_at = ordered_at + timedelta(days=random.randint(1, 7))
        cur.execute(
            """
            INSERT INTO orders (customer_id, status, ordered_at, shipped_at)
            VALUES (%s, %s, %s, %s)
            RETURNING order_id
            """,
            (
                random.choice(customer_ids),
                status,
                ordered_at,
                shipped_at,
            ),
        )
        ids.append(cur.fetchone()[0])
    print(f"  Inserted {len(ids)} orders.")
    return ids


def insert_order_items(cur, order_ids: list[int], product_ids: list[int]) -> int:
    count = 0
    for order_id in order_ids:
        num_items = random.randint(1, MAX_ITEMS_PER_ORDER)
        chosen_products = random.sample(product_ids, min(num_items, len(product_ids)))
        for product_id in chosen_products:
            cur.execute(
                """
                INSERT INTO order_items (order_id, product_id, quantity, unit_price)
                VALUES (%s, %s, %s, %s)
                """,
                (
                    order_id,
                    product_id,
                    random.randint(1, 10),
                    round(random.uniform(5.0, 999.99), 2),
                ),
            )
            count += 1
    print(f"  Inserted {count} order_items.")
    return count


def main():
    print("[STEP 2] Generating and inserting fake data...")
    conn = get_connection()
    cur = conn.cursor()

    customer_ids = insert_customers(cur)
    conn.commit()

    product_ids = insert_products(cur)
    conn.commit()

    order_ids = insert_orders(cur, customer_ids)
    conn.commit()

    insert_order_items(cur, order_ids, product_ids)
    conn.commit()

    cur.close()
    conn.close()
    print("[OK] Data generation complete.")


if __name__ == "__main__":
    main()
