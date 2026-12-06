import pyarrow.parquet as pq
import pytest

from pg_pipeline import db, export, generate, validate

pytestmark = pytest.mark.integration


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


def test_validation_detects_bad_data(pg_settings):
    db.create_schema(pg_settings)
    generate.generate(pg_settings, generate.Volumes(5, 5, 5))
    with db.connect(pg_settings) as conn, conn.cursor() as cur:
        cur.execute("UPDATE orders SET status='shipped', shipped_at=NULL WHERE order_id=1")
    assert not validate.validate(pg_settings)
