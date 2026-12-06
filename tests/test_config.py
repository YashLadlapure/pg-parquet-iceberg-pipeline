from pg_pipeline.config import Settings


def test_env_overrides(monkeypatch):
    monkeypatch.setenv("DB_PORT", "6543")
    monkeypatch.setenv("DB_NAME", "other")
    s = Settings.from_env()
    assert (s.db_port, s.db_name) == (6543, "other")
