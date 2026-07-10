"""
Master runner: executes all 5 pipeline steps in sequence.
Run from the scripts/ directory:
    python run_pipeline.py
"""
import subprocess
import sys
import os

STEPS = [
    "01_create_schema.py",
    "02_generate_data.py",
    "03_validate_integrity.py",
    "04_export_parquet.py",
    "05_iceberg_prep.py",
]


def run_step(script: str):
    print(f"\n{'='*55}")
    print(f"  RUNNING: {script}")
    print(f"{'='*55}")
    result = subprocess.run(
        [sys.executable, os.path.join(os.path.dirname(__file__), script)],
        check=False,
    )
    if result.returncode != 0:
        print(f"\n[ABORT] Step '{script}' failed with exit code {result.returncode}.")
        sys.exit(result.returncode)


if __name__ == "__main__":
    print("\n[PIPELINE START] PostgreSQL -> Parquet -> Iceberg Prep")
    for step in STEPS:
        run_step(step)
    print("\n[PIPELINE COMPLETE] All steps finished successfully.")
