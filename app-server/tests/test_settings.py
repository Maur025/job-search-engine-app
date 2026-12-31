# cspell:words delenv setenv postgresql
from pathlib import Path

import pytest
from pydantic import ValidationError

from app_server.settings import APP_SERVER_DIR, Settings


@pytest.fixture
def env_file(tmp_path: Path) -> Path:
    env_file = tmp_path / ".env"
    env_file.write_text("DATABASE_URL=sqlite:///data/from_env_file.db\n")
    return env_file


def load_settings(env_file: Path | None) -> Settings:
    # Pylance does not see the `_env_file` argument that BaseSettings accepts.
    return Settings(_env_file=env_file)  # pyright: ignore[reportCallIssue]


def url_of(relative_path: str) -> str:
    return f"sqlite:///{APP_SERVER_DIR / relative_path}"


def test_reads_the_env_file_of_the_server() -> None:
    assert Settings.model_config.get("env_file") == APP_SERVER_DIR / ".env"


def test_uses_the_default_url(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.delenv("DATABASE_URL")

    assert load_settings(None).database_url == url_of("data/job_search.db")


def test_env_file_overrides_the_default(
    monkeypatch: pytest.MonkeyPatch, env_file: Path
) -> None:
    monkeypatch.delenv("DATABASE_URL")

    settings = load_settings(env_file)

    assert settings.database_url == url_of("data/from_env_file.db")


def test_environment_variable_overrides_the_env_file(
    database_url: str, env_file: Path
) -> None:
    assert load_settings(env_file).database_url == database_url


def test_relative_path_does_not_depend_on_the_current_directory(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    monkeypatch.setenv("DATABASE_URL", "sqlite:///data/relative.db")
    monkeypatch.chdir(tmp_path)

    assert Settings().database_url == url_of("data/relative.db")


@pytest.mark.parametrize(
    "invalid_url", ["postgresql://user:secret@host/db", "data/job_search.db"]
)
def test_rejects_urls_that_are_not_sqlite(
    monkeypatch: pytest.MonkeyPatch, invalid_url: str
) -> None:
    monkeypatch.setenv("DATABASE_URL", invalid_url)

    with pytest.raises(ValidationError, match="must be a SQLite URL") as error:
        Settings()

    assert "secret" not in str(error.value)
