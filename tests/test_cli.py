import pytest

from pg_pipeline import cli
from pg_pipeline.errors import ExitCode, PipelineError, ValidationFailed


@pytest.fixture
def calls(monkeypatch):
    """Replace every stage with a stub that records its name."""
    seen: list[str] = []
    stubbed = {
        name: (lambda _s, name=name: seen.append(name), help_)
        for name, (_, help_) in cli.STAGES.items()
    }
    monkeypatch.setattr(cli, "STAGES", stubbed)
    monkeypatch.setattr(cli, "iceberg_available", lambda: True)
    return seen


def fail_with(exc):
    def stage(_settings):
        raise exc

    return stage


def test_run_executes_stages_in_order(calls):
    assert cli.main(["run"]) == ExitCode.OK
    assert calls == list(cli.RUN_ORDER)


def test_single_stage(calls):
    assert cli.main(["export"]) == ExitCode.OK
    assert calls == ["export"]


def test_run_skips_iceberg_when_not_installed(calls, monkeypatch):
    monkeypatch.setattr(cli, "iceberg_available", lambda: False)
    assert cli.main(["run"]) == ExitCode.OK
    assert "iceberg-load" not in calls


def test_validation_failure_stops_before_export(calls, monkeypatch):
    monkeypatch.setitem(cli.STAGES, "validate", (fail_with(ValidationFailed("bad")), ""))
    assert cli.main(["run"]) == ExitCode.VALIDATION_FAILED
    assert calls == ["init-db", "generate"]


@pytest.mark.parametrize(
    ("exc", "code"),
    [
        (PipelineError("db down"), ExitCode.RUNTIME_ERROR),
        (RuntimeError("boom"), ExitCode.RUNTIME_ERROR),
    ],
)
def test_errors_map_to_exit_codes(calls, monkeypatch, exc, code):
    monkeypatch.setitem(cli.STAGES, "export", (fail_with(exc), ""))
    assert cli.main(["export"]) == code


def test_bad_config_exits_with_config_error(monkeypatch):
    monkeypatch.setenv("DB_PORT", "not-a-port")
    assert cli.main(["validate"]) == ExitCode.CONFIG_ERROR
