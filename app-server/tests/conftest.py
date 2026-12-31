from collections.abc import Generator
from datetime import UTC, datetime
from pathlib import Path

import pytest
from alembic import command
from alembic.config import Config
from sqlalchemy import Engine
from sqlalchemy.orm import Session

from app_server.database.engine import create_database_engine
from app_server.jobs.models import Source
from app_server.jobs.storage import JobData
from app_server.settings import APP_SERVER_DIR


@pytest.fixture(autouse=True)
def database_url(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> str:
    """Points every test to its own database, never to the developer's one."""
    url = f"sqlite:///{tmp_path / 'test.db'}"
    monkeypatch.setenv("DATABASE_URL", url)
    return url


@pytest.fixture
def alembic_config() -> Config:
    return Config(APP_SERVER_DIR / "alembic.ini")


@pytest.fixture
def engine(database_url: str) -> Generator[Engine]:
    engine = create_database_engine(database_url)
    yield engine
    engine.dispose()


@pytest.fixture
def migrated_engine(alembic_config: Config, engine: Engine) -> Engine:
    command.upgrade(alembic_config, "head")
    return engine


@pytest.fixture
def session(migrated_engine: Engine) -> Generator[Session]:
    with Session(migrated_engine) as session:
        yield session


@pytest.fixture
def source(session: Session) -> Source:
    source = Source(slug="sample-source", name="Sample source")
    session.add(source)
    session.commit()
    return source


@pytest.fixture
def seen_at() -> datetime:
    return datetime(2026, 1, 1, 12, tzinfo=UTC)


@pytest.fixture
def job_data(source: Source) -> JobData:
    return JobData(
        source_id=source.id,
        external_id="job-1",
        title="Backend developer",
        url="https://example.com/jobs/1",
        company="Example company",
    )
