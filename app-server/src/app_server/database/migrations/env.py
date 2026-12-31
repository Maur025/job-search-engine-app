from logging.config import fileConfig
from typing import Literal

from alembic import context
from sqlalchemy import Connection

import app_server.jobs.models  # noqa: F401  (registers the tables in Base.metadata)
from app_server.database.base import Base
from app_server.database.engine import create_database_engine
from app_server.database.types import UtcDateTime
from app_server.settings import Settings


def render_item(
    type_: str, item: object, autogen_context: object
) -> str | Literal[False]:
    # Migrations must not depend on application types, which can change later.
    if type_ == "type" and isinstance(item, UtcDateTime):
        return "sa.DateTime()"
    return False


def check_foreign_keys(connection: Connection) -> None:
    violations = connection.exec_driver_sql("PRAGMA foreign_key_check").fetchall()
    if violations:
        raise RuntimeError(f"Migration broke foreign keys: {violations}")


def run_migrations() -> None:
    engine = create_database_engine(Settings().database_url)
    with engine.connect() as connection:
        # Batch mode recreates tables: with foreign keys enabled, dropping the old
        # table would cascade. The pragma is ignored inside a transaction, so it
        # runs on the driver connection before one begins.
        connection.connection.execute("PRAGMA foreign_keys = OFF")

        with connection.begin():
            context.configure(
                connection=connection,
                target_metadata=Base.metadata,
                render_as_batch=True,
                render_item=render_item,
            )
            context.run_migrations()
            check_foreign_keys(connection)
    # Discards the connection that has foreign keys disabled.
    engine.dispose()


if context.config.config_file_name is not None:
    fileConfig(context.config.config_file_name, disable_existing_loggers=False)

if context.is_offline_mode():
    raise RuntimeError("Offline migrations (--sql) are not supported")

run_migrations()
