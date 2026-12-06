"""Command-line interface: ``python -m pg_pipeline <command>``."""

from __future__ import annotations

import argparse
import logging
import sys

from pg_pipeline import __version__
from pg_pipeline.config import Settings

log = logging.getLogger("pg_pipeline")


def _run_all(settings: Settings) -> int:
    from pg_pipeline import db, describe, export, generate, iceberg, validate

    db.create_schema(settings)
    generate.generate(settings)
    if not validate.validate(settings):
        log.error("Validation failed; aborting before export.")
        return 1
    export.export_all(settings)
    describe.inspect_parquet(settings.output_dir)
    try:
        iceberg.load_iceberg(settings)
    except ImportError:
        log.warning("pyiceberg not installed; skipping Iceberg load (pip install '.[iceberg]').")
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="pg_pipeline", description=__doc__)
    parser.add_argument("--version", action="version", version=__version__)
    parser.add_argument("-v", "--verbose", action="store_true", help="enable debug logging")
    sub = parser.add_subparsers(dest="command", required=True)
    for name, help_ in (
        ("init-db", "create the schema (drops existing tables)"),
        ("generate", "insert synthetic data"),
        ("validate", "run integrity checks (exit 1 on failure)"),
        ("export", "export tables to Parquet"),
        ("inspect", "inspect Parquet schemas and partition hints"),
        ("iceberg-load", "load Parquet into a local Iceberg warehouse"),
        ("run", "run the full pipeline"),
    ):
        sub.add_parser(name, help=help_)
    args = parser.parse_args(argv)

    logging.basicConfig(
        level=logging.DEBUG if args.verbose else logging.INFO,
        format="%(asctime)s %(levelname)-7s %(message)s",
        datefmt="%H:%M:%S",
    )
    settings = Settings.from_env()

    try:
        match args.command:
            case "init-db":
                from pg_pipeline import db

                db.create_schema(settings)
            case "generate":
                from pg_pipeline import generate

                generate.generate(settings)
            case "validate":
                from pg_pipeline import validate

                return 0 if validate.validate(settings) else 1
            case "export":
                from pg_pipeline import export

                export.export_all(settings)
            case "inspect":
                from pg_pipeline import describe

                describe.inspect_parquet(settings.output_dir)
            case "iceberg-load":
                from pg_pipeline import iceberg

                iceberg.load_iceberg(settings)
            case "run":
                return _run_all(settings)
    except Exception as exc:  # noqa: BLE001 - top-level error boundary
        log.error("%s failed: %s", args.command, exc)
        log.debug("Traceback", exc_info=True)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
