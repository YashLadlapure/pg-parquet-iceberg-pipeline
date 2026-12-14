import pyarrow.parquet as pq
import pytest

from pg_pipeline import cli, db, export, generate, validate

pytestmark = pytest.mark.integration


@pytest.fixture
def seeded(pg_settings):
    db.create_schema(pg_settings)
    generate.generate(pg_settings, generate.Volumes(20, 10, 40))
    return pg_settings


def test_end_to_end(pg_settings):
    db.create_schema(pg_settings)
    counts = generate.generate(pg_settings, generate.Volumes(20, 10, 40))
    assert counts["customers"] == 20 and counts["orders"] == 40
    assert validate.validate(pg_settings)

    exported = export.export_all(pg_settings)
    assert exported == counts
    for table, schema in export.SCHEMAS.items():
        read = pq.read_table(pg_settings.output_dir / f"{table}.parquet")
        assert read.schema.equals(schema)


def test_generation_is_reproducible(pg_settings):
    def snapshot():
        db.create_schema(pg_settings)
        generate.generate(pg_settings, generate.Volumes(10, 5, 10))
        with db.connect(pg_settings) as conn, conn.cursor() as cur:
            cur.execute("SELECT email FROM customers ORDER BY customer_id")
            return cur.fetchall()

    assert snapshot() == snapshot()


# Each statement breaks exactly one check. Orphans and duplicates are blocked by
# constraints, so those cases switch off FK triggers or drop the unique index first.
BAD_DATA = {
    "orders without a customer": [
        "SET session_replication_role = replica",
        "DELETE FROM customers WHERE customer_id = (SELECT customer_id FROM orders LIMIT 1)",
    ],
    "order_items without an order": [
        "SET session_replication_role = replica",
        "DELETE FROM orders WHERE order_id = 1",
    ],
    "order_items without a product": [
        "SET session_replication_role = replica",
        "DELETE FROM products WHERE product_id = (SELECT product_id FROM order_items LIMIT 1)",
    ],
    "duplicate customer emails": [
        "ALTER TABLE customers DROP CONSTRAINT customers_email_key",
        "UPDATE customers SET email = (SELECT email FROM customers WHERE customer_id = 1) "
        "WHERE customer_id = 2",
    ],
    "orders shipped before they were placed": [
        "UPDATE orders SET status = 'shipped', shipped_at = ordered_at - INTERVAL '1 day' "
        "WHERE order_id = 1",
    ],
    "shipped/delivered orders without shipped_at": [
        "UPDATE orders SET status = 'shipped', shipped_at = NULL WHERE order_id = 1",
    ],
    "orders without items": ["DELETE FROM order_items WHERE order_id = 1"],
}


@pytest.mark.parametrize("check_name", sorted(BAD_DATA))
def test_each_check_catches_its_violation(seeded, check_name):
    with db.connect(seeded) as conn, conn.cursor() as cur:
        for statement in BAD_DATA[check_name]:
            cur.execute(statement)

    failed = {r.check.name for r in validate.run_checks(seeded) if not r.passed}
    assert check_name in failed


def test_cli_run_end_to_end(pg_settings, monkeypatch):
    pytest.importorskip("pyiceberg")
    monkeypatch.setenv("OUTPUT_DIR", str(pg_settings.output_dir))
    monkeypatch.setenv("WAREHOUSE_DIR", str(pg_settings.warehouse_dir))

    assert cli.main(["run"]) == 0
    assert sorted(p.stem for p in pg_settings.output_dir.glob("*.parquet")) == sorted(
        export.SCHEMAS
    )
    assert (pg_settings.warehouse_dir / "catalog.db").exists()
