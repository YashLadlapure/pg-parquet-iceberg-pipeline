# pg-parquet-iceberg-pipeline

> **PostgreSQL → Parquet → Iceberg-ready analytics pipeline**  
> A data engineering project showcasing OLTP schema design, synthetic data generation, FK validation, and columnar export for lakehouse ingestion.

---

## Architecture Overview

```
PostgreSQL (OLTP)
  └── customers, products, orders, order_items (with FK constraints)
        │
        ├── [Step 1] Create Schema
        ├── [Step 2] Faker data generation (psycopg2)
        ├── [Step 3] FK & integrity validation
        ├── [Step 4] Export → Parquet (pyarrow)
        └── [Step 5] Iceberg-style metadata inspection
                          │
                    parquet_output/
                    (ready for PyIceberg / AWS Glue / Spark)
```

---

## Project Structure

```
pg-parquet-iceberg-pipeline/
├── schema/
│   └── create_schema.sql          # DDL: tables, PKs, FKs, indexes
├── scripts/
│   ├── db_connection.py           # Shared DB connection helper
│   ├── 01_create_schema.py        # Step 1: Execute schema SQL
│   ├── 02_generate_data.py        # Step 2: Insert Faker data
│   ├── 03_validate_integrity.py   # Step 3: FK & count checks
│   ├── 04_export_parquet.py       # Step 4: Export to .parquet
│   ├── 05_iceberg_prep.py         # Step 5: Inspect for Iceberg
│   └── run_pipeline.py            # Master runner (all steps)
├── parquet_output/                # Auto-created; gitignored
├── .env.example                   # Template for DB credentials
├── .gitignore
├── requirements.txt
└── README.md
```

---

## ⚙️ External Setup Steps (Execute OUTSIDE VS Code)

> These steps must be done in your **terminal / system shell** before running any Python scripts.

### 1. Install PostgreSQL

**macOS (Homebrew):**
```bash
brew install postgresql@15
brew services start postgresql@15
```

**Ubuntu/Debian:**
```bash
sudo apt update
sudo apt install postgresql postgresql-contrib -y
sudo systemctl start postgresql
sudo systemctl enable postgresql
```

**Windows:**  
Download installer from https://www.postgresql.org/download/windows/ and run it.

---

### 2. Create the Database and User

```bash
# Open the PostgreSQL shell
psql -U postgres
```

Inside the psql shell:
```sql
CREATE DATABASE pipeline_db;
CREATE USER pipeline_user WITH PASSWORD 'yourpassword';
GRANT ALL PRIVILEGES ON DATABASE pipeline_db TO pipeline_user;
\q
```

---

### 3. Clone This Repository

```bash
git clone https://github.com/YashLadlapure/pg-parquet-iceberg-pipeline.git
cd pg-parquet-iceberg-pipeline
```

---

### 4. Create and Activate Python Virtual Environment

**macOS/Linux:**
```bash
python3 -m venv venv
source venv/bin/activate
```

**Windows (PowerShell):**
```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
```

---

### 5. Install Python Dependencies

```bash
pip install -r requirements.txt
```

---

### 6. Configure Environment Variables

```bash
cp .env.example .env
```

Edit `.env` with your actual credentials:
```
DB_HOST=localhost
DB_PORT=5432
DB_NAME=pipeline_db
DB_USER=pipeline_user
DB_PASSWORD=yourpassword
```

---

## ▶️ Running the Pipeline

### Option A — Run all steps at once

```bash
cd scripts
python run_pipeline.py
```

### Option B — Run each step individually

```bash
cd scripts
python 01_create_schema.py       # Creates tables in PostgreSQL
python 02_generate_data.py       # Inserts 200 customers, 80 products, 500 orders
python 03_validate_integrity.py  # Validates FK integrity (exits 1 on failure)
python 04_export_parquet.py      # Exports tables to parquet_output/
python 05_iceberg_prep.py        # Inspects Parquet schema for Iceberg readiness
```

---

## Expected Output

After a successful run:
```
parquet_output/
├── customers.parquet
├── products.parquet
├── orders.parquet
└── order_items.parquet
```

Step 3 validation output example:
```
[PASS] Orphan orders (no matching customer): 0
[PASS] Orphan order_items (no matching order): 0
[PASS] Orphan order_items (no matching product): 0
[PASS] Duplicate customer emails: 0
[PASS] Negative unit_price in order_items: 0
[OK] All integrity checks passed.
```

---

## Next Steps: Real Iceberg Ingestion

Once the Parquet files are ready, you can ingest them into a real Iceberg catalog:

### Using PyIceberg (local catalog)
```bash
pip install pyiceberg[pyarrow]
```

```python
from pyiceberg.catalog import load_catalog
catalog = load_catalog("default", **{"type": "sql", "uri": "sqlite:///iceberg.db"})
# Create namespace and table from Parquet schema
```

### Using AWS Glue + S3
1. Upload Parquet files to an S3 bucket
2. Register a Glue Crawler to infer schema
3. Use Athena or EMR Spark to query via Iceberg table format

### Using Apache Spark locally
```bash
pip install pyspark
# Configure Spark with iceberg-spark-runtime JAR
```

---

## Tech Stack

| Layer | Technology |
|---|---|
| OLTP Database | PostgreSQL 15+ |
| DB Driver | psycopg2-binary |
| Data Generation | Faker 24 |
| Columnar Export | pandas + pyarrow |
| File Format | Apache Parquet |
| Analytics Target | Apache Iceberg (PyIceberg / Glue) |
| Language | Python 3.10+ |

---

## Author

**Yash Santosh Ladlapure**  
B.Tech CSE, MIT World Peace University, Pune  
[GitHub](https://github.com/YashLadlapure) | [Portfolio](https://yashladlapure.github.io/portfolio-website/)
