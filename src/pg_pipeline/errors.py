"""Exceptions raised by the pipeline and the exit codes the CLI maps them to."""

from __future__ import annotations

from enum import IntEnum


class ExitCode(IntEnum):
    OK = 0
    VALIDATION_FAILED = 1
    RUNTIME_ERROR = 2
    CONFIG_ERROR = 3


class PipelineError(Exception):
    """Base class for errors the CLI reports without a traceback."""

    exit_code = ExitCode.RUNTIME_ERROR


class ConfigError(PipelineError):
    exit_code = ExitCode.CONFIG_ERROR


class DatabaseUnavailable(PipelineError):
    pass


class ValidationFailed(PipelineError):
    exit_code = ExitCode.VALIDATION_FAILED
