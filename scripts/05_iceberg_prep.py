"""
Step 5: Iceberg-style analytics preparation.
Reads Parquet files, prints schema + sample rows, and shows partitioning strategy.
This step does NOT require a real Iceberg catalog - it simulates the metadata layer.
"""
import os
import sys

import pyarrow.parquet as pq

OUTPUT_DIR = os.path.join(os.path.dirname(__file__), "..", "parquet_output")

PARTITION_HINTS = {
    "orders": "Partition by: ordered_at (month/year) - typical time-series analytics.",
    "order_items": "Partition by: order_id range or join with orders for date partitioning.",
    "customers": "No time partition; small dimension table, usually broadcast in joins.",
    "products": "No time partition; small dimension table, usually broadcast in joins.",
}


def inspect_parquet(file_path: str, table_name: str):
    pf = pq.read_table(file_path)
    print(f"\n{'=' * 55}")
    print(f"  TABLE : {table_name}")
    print(f"  Rows  : {pf.num_rows}")
    print(f"  Cols  : {pf.num_columns}")
    print("  Schema:")
    for field in pf.schema:
        print(f"    {field.name:<25} {field.type}")
    print(f"  Iceberg hint: {PARTITION_HINTS.get(table_name, 'N/A')}")
    print("  Sample (first 3 rows):")
    sample = pf.slice(0, 3).to_pydict()
    for col, vals in sample.items():
        print(f"    {col}: {vals}")


def main():
    print("[STEP 5] Iceberg-style metadata inspection of Parquet files...")

    # Guard: ensure parquet_output/ exists before attempting to list it
    if not os.path.exists(OUTPUT_DIR):
        print("[ERROR] parquet_output/ directory not found. Run Step 4 (04_export_parquet.py) first.")
        sys.exit(1)

    parquet_files = [f for f in os.listdir(OUTPUT_DIR) if f.endswith(".parquet")]
    if not parquet_files:
        print("[ERROR] No .parquet files found in parquet_output/. Run Step 4 first.")
        sys.exit(1)

    for fname in parquet_files:
        table_name = fname.replace(".parquet", "")
        inspect_parquet(os.path.join(OUTPUT_DIR, fname), table_name)

    print("\n[OK] Iceberg prep complete. Files are ready for ingestion into PyIceberg or AWS Glue.")


if __name__ == "__main__":
    main()
