import json
import logging

from pg_pipeline.logs import JsonFormatter


def test_json_formatter_includes_extra_fields():
    record = logging.makeLogRecord(
        {"name": "pg_pipeline", "levelname": "INFO", "msg": "stage %s done", "args": ("export",)}
    )
    record.stage = "export"
    record.seconds = 1.25

    payload = json.loads(JsonFormatter().format(record))

    assert payload["msg"] == "stage export done"
    assert payload["level"] == "INFO"
    assert payload["stage"] == "export"
    assert payload["seconds"] == 1.25
    assert payload["ts"].endswith("+00:00")
