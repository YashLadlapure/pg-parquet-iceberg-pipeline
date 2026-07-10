"""
Step 4: Export all tables to Parquet format using pandas + pyarrow.
Output directory: parquet_output/ (at project root)
"""
import os
import pandas as pd
from db_connection import get_connection

OUTPUT_DIR = os.path.join(os.path.dirname(__file__), "..", "parquet_output")

TABLES = [
    "customers",
    "products",
    "orders",
    "order_items",
]


def export_table(table_name: str, conn) -> None:
    print(f"  Exporting '{table_name}'...")
    df = pd.read_sql(f"SELECT * FROM {table_name}", conn)
    os.makedirs(OUTPUT_DIR, exist_ok=True)
    out_path = os.path.join(OUTPUT_DIR, f"{table_name}.parquet")
    df.to_parquet(out_path, engine="pyarrow", index=False)
    size_kb = os.path.getsize(out_path) / 1024
    print(f"    -> {out_path}  ({len(df)} rows, {size_kb:.1f} KB)")


def main():
    print("[STEP 4] Exporting tables to Parquet...")
    conn = get_connection()
    for table in TABLES:
        export_table(table, conn)
    conn.close()
    print(f"[OK] All tables exported to: {os.path.abspath(OUTPUT_DIR)}")


if __name__ == "__main__":
    main()
