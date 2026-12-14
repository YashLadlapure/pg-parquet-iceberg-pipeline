import pytest

from pg_pipeline.config import Settings
from pg_pipeline.errors import ConfigError


def test_defaults_when_env_is_empty():
    assert Settings.from_env({}) == Settings()


def test_env_overrides():
    s = Settings.from_env({"DB_PORT": "6543", "DB_NAME": "other", "LOG_FORMAT": "JSON"})
    assert (s.db_port, s.db_name, s.log_format) == (6543, "other", "json")


def test_blank_integer_falls_back_to_default():
    assert Settings.from_env({"SEED": ""}).seed == Settings.seed


@pytest.mark.parametrize(
    ("env", "message"),
    [
        ({"DB_PORT": "abc"}, "DB_PORT must be an integer"),
        ({"DB_PORT": "70000"}, "DB_PORT must be between"),
        ({"DB_CONNECT_TIMEOUT": "0"}, "DB_CONNECT_TIMEOUT"),
        ({"LOG_LEVEL": "loud"}, "LOG_LEVEL"),
        ({"LOG_FORMAT": "xml"}, "LOG_FORMAT"),
    ],
)
def test_invalid_values_raise(env, message):
    with pytest.raises(ConfigError, match=message):
        Settings.from_env(env)


def test_describe_never_includes_password():
    described = Settings.from_env({"DB_PASSWORD": "s3cret"}).describe()
    assert "s3cret" not in str(described)
