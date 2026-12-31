from pathlib import Path

from pydantic import Field, field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict

APP_SERVER_DIR = Path(__file__).resolve().parents[2]

SQLITE_SCHEMES = ("sqlite", "sqlite+pysqlite")


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=APP_SERVER_DIR / ".env",
        env_file_encoding="utf-8",
        extra="ignore",
        hide_input_in_errors=True,
    )

    database_url: str = Field(
        default="sqlite:///data/job_search.db",
        validate_default=True,
    )

    @field_validator("database_url")
    @classmethod
    def resolve_sqlite_url(cls, database_url: str) -> str:
        scheme, separator, location = database_url.partition("://")
        is_sqlite = separator and scheme in SQLITE_SCHEMES
        if not is_sqlite or (location and not location.startswith("/")):
            raise ValueError(
                "DATABASE_URL must be a SQLite URL, such as "
                "sqlite:///data/job_search.db"
            )

        if location in ("", "/:memory:"):
            return database_url

        file_path, query_separator, query = location.removeprefix("/").partition("?")
        resolved_path = APP_SERVER_DIR / file_path
        return f"{scheme}:///{resolved_path}{query_separator}{query}"
