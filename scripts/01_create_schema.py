"""
Step 1: Create the PostgreSQL schema.
Reads schema/create_schema.sql and executes it.
"""
import os
from db_connection import get_connection

SCHEMA_PATH = os.path.join(os.path.dirname(__file__), "..", "schema", "create_schema.sql")

def create_schema():
    conn = get_connection()
    cur = conn.cursor()
    with open(SCHEMA_PATH, "r") as f:
        sql = f.read()
    cur.execute(sql)
    conn.commit()
    cur.close()
    conn.close()
    print("[OK] Schema created successfully.")

if __name__ == "__main__":
    create_schema()
