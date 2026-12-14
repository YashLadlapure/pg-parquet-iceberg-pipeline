"""Load an e-commerce dataset from PostgreSQL into Parquet and Apache Iceberg."""

from __future__ import annotations

import argparse
import importlib.util
import logging
import sys
import time
from collections.abc import Callable
from dataclasses import replace

from pg_pipeline import __version__, db, describe, export, generate, logs, validate
from pg_pipeline.config import LOG_FORMATS, Settings
from pg_pipeline.errors import ConfigError, ExitCode, PipelineError, ValidationFailed

log = logging.getLogger("pg_pipeline")


def _validate(settings: Settings) -> None:
    if not validate.validate(settings):
        raise ValidationFailed("integrity checks failed; nothing was exported")


def _iceberg_load(settings: Settings) -> None:
    if not iceberg_available():
        raise PipelineError("pyiceberg is not installed; pip install '.[iceberg]'")
    from pg_pipeline import iceberg  # optional dependency, imported only when needed

    iceberg.load_iceberg(settings)


def _inspect(settings: Settings) -> None:
    describe.inspect_parquet(settings.output_dir)


def iceberg_available() -> bool:
    return importlib.util.find_spec("pyiceberg") is not None


Stage = Callable[[Settings], object]

STAGES: dict[str, tuple[Stage, str]] = {
    "init-db": (db.create_schema, "create the schema (drops existing tables)"),
    "generate": (generate.generate, "insert synthetic data"),
    "validate": (_validate, "run integrity checks (exit 1 on failure)"),
    "export": (export.export_all, "export tables to Parquet"),
    "inspect": (_inspect, "show Parquet schemas and partition hints"),
    "iceberg-load": (_iceberg_load, "load Parquet into a local Iceberg warehouse"),
}
RUN_ORDER = ("init-db", "generate", "validate", "export", "inspect", "iceberg-load")


def run_stage(name: str, settings: Settings) -> None:
    func, _ = STAGES[name]
    started = time.perf_counter()
    log.info("stage %s started", name, extra={"stage": name})
    func(settings)
    elapsed = round(time.perf_counter() - started, 3)
    log.info("stage %s finished in %.2fs", name, elapsed, extra={"stage": name, "seconds": elapsed})


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="pg_pipeline", description=__doc__)
    parser.add_argument("--version", action="version", version=__version__)
    parser.add_argument("-v", "--verbose", action="store_true", help="enable debug logging")
    parser.add_argument("--log-format", choices=LOG_FORMATS, help="override LOG_FORMAT")
    sub = parser.add_subparsers(dest="command", required=True)
    for name, (_, help_) in STAGES.items():
        sub.add_parser(name, help=help_)
    sub.add_parser("run", help="run every stage in order; stops if validation fails")
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)

    try:
        settings = Settings.from_env()
    except ConfigError as exc:
        logs.configure()
        log.error("configuration error: %s", exc)
        return ExitCode.CONFIG_ERROR

    if args.verbose:
        settings = replace(settings, log_level="DEBUG")
    if args.log_format:
        settings = replace(settings, log_format=args.log_format)
    logs.configure(settings.log_level, settings.log_format)
    log.debug("settings: %s", settings.describe())

    stages = RUN_ORDER if args.command == "run" else (args.command,)
    if args.command == "run" and not iceberg_available():
        log.warning("pyiceberg not installed; skipping iceberg-load (pip install '.[iceberg]')")
        stages = tuple(s for s in stages if s != "iceberg-load")
    started = time.perf_counter()
    try:
        for name in stages:
            run_stage(name, settings)
    except PipelineError as exc:
        log.error("%s failed: %s", args.command, exc)
        return exc.exit_code
    except Exception as exc:  # noqa: BLE001 - last-resort handler so the CLI never dumps a trace
        log.error("%s failed: %s: %s", args.command, type(exc).__name__, exc)
        log.debug("traceback", exc_info=True)
        return ExitCode.RUNTIME_ERROR

    if args.command == "run":
        log.info("pipeline finished in %.2fs", time.perf_counter() - started)
    return ExitCode.OK


if __name__ == "__main__":
    sys.exit(main())
