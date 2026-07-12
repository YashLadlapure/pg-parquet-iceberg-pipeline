"""
Step 3: Validate row counts and referential (foreign key) integrity.
Exits with code 1 if any check fails.
"""
import sys
from db_connection import get_connection

ERRORS = []


def check(label: str, query: str, cur, expected=None, max_val=None):
    """
    Run query and assert result.
    - expected: exact match check
    - max_val:  result must be <= max_val (use max_val=0 to assert zero violations)
    """
    cur.execute(query)
    result = cur.fetchone()[0]
    if expected is not None and result != expected:
        msg = f"  [FAIL] {label}: expected {expected}, got {result}"
        ERRORS.append(msg)
        print(msg)
    elif max_val is not None and int(result) > max_val:
        msg = f"  [FAIL] {label}: {result} violations found (expected 0)"
        ERRORS.append(msg)
        print(msg)
    else:
        print(f"  [PASS] {label}: {result}")


def main():
    print("[STEP 3] Validating data integrity...")
    conn = get_connection()
    cur = conn.cursor()

    # ---- Row count checks --------------------------------------------
    cur.execute("SELECT COUNT(*) FROM customers")
    customer_count = cur.fetchone()[0]
    print(f"  [INFO] customers rows : {customer_count}")

    cur.execute("SELECT COUNT(*) FROM products")
    product_count = cur.fetchone()[0]
    print(f"  [INFO] products rows  : {product_count}")

    cur.execute("SELECT COUNT(*) FROM orders")
    order_count = cur.fetchone()[0]
    print(f"  [INFO] orders rows    : {order_count}")

    cur.execute("SELECT COUNT(*) FROM order_items")
    items_count = cur.fetchone()[0]
    print(f"  [INFO] order_items    : {items_count}")

    # ---- FK integrity: orders -> customers ---------------------------
    check(
        "Orphan orders (no matching customer)",
        """
        SELECT COUNT(*) FROM orders o
        LEFT JOIN customers c ON o.customer_id = c.customer_id
        WHERE c.customer_id IS NULL
        """,
        cur,
        max_val=0,
    )

    # ---- FK integrity: order_items -> orders -------------------------
    check(
        "Orphan order_items (no matching order)",
        """
        SELECT COUNT(*) FROM order_items oi
        LEFT JOIN orders ord ON oi.order_id = ord.order_id
        WHERE ord.order_id IS NULL
        """,
        cur,
        max_val=0,
    )

    # ---- FK integrity: order_items -> products -----------------------
    check(
        "Orphan order_items (no matching product)",
        """
        SELECT COUNT(*) FROM order_items oi
        LEFT JOIN products p ON oi.product_id = p.product_id
        WHERE p.product_id IS NULL
        """,
        cur,
        max_val=0,
    )

    # ---- Duplicate email check ---------------------------------------
    check(
        "Duplicate customer emails",
        "SELECT COUNT(*) - COUNT(DISTINCT email) FROM customers",
        cur,
        max_val=0,
    )

    # ---- Negative prices or quantities check -------------------------
    check(
        "Negative unit_price in order_items",
        "SELECT COUNT(*) FROM order_items WHERE unit_price < 0",
        cur,
        max_val=0,
    )

    cur.close()
    conn.close()

    if ERRORS:
        print(f"\n[FAIL] Validation failed with {len(ERRORS)} error(s). Fix before export.")
        sys.exit(1)
    else:
        print("\n[OK] All integrity checks passed.")


if __name__ == "__main__":
    main()
