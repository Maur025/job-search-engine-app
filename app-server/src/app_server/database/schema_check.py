from pathlib import Path

from alembic.runtime.migration import MigrationContext
from alembic.script import ScriptDirectory
from sqlalchemy import Engine

MIGRATIONS_DIR = Path(__file__).resolve().parent / "migrations"


class OutdatedSchemaError(RuntimeError):
    pass


def check_schema_is_current(engine: Engine) -> None:
    """Fails unless the database is at the latest revision. Never changes it."""
    expected_revision = ScriptDirectory(str(MIGRATIONS_DIR)).get_current_head()
    with engine.connect() as connection:
        current_revision = MigrationContext.configure(connection).get_current_revision()

    if current_revision != expected_revision:
        raise OutdatedSchemaError(
            f"Database schema is not up to date. Current revision: "
            f"{current_revision or 'none'}, expected: {expected_revision}. "
            f"Run: uv run alembic upgrade head"
        )
