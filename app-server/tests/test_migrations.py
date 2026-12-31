from alembic import command
from alembic.config import Config
from sqlalchemy import Engine, inspect

DOMAIN_TABLES = {"sources", "jobs", "job_signals", "user_jobs"}


def table_names(engine: Engine) -> set[str]:
    return set(inspect(engine).get_table_names())


def test_upgrade_creates_the_domain_tables(migrated_engine: Engine) -> None:
    assert table_names(migrated_engine) == DOMAIN_TABLES | {"alembic_version"}


def test_every_domain_table_has_the_common_columns(migrated_engine: Engine) -> None:
    inspector = inspect(migrated_engine)

    for table_name in DOMAIN_TABLES:
        columns = {column["name"] for column in inspector.get_columns(table_name)}
        assert {"id", "created_at", "updated_at"} <= columns


def test_models_match_the_migrated_schema(
    alembic_config: Config, migrated_engine: Engine
) -> None:
    command.check(alembic_config)


def test_downgrade_and_upgrade_again(
    alembic_config: Config, migrated_engine: Engine
) -> None:
    command.downgrade(alembic_config, "base")
    assert table_names(migrated_engine) == {"alembic_version"}

    command.upgrade(alembic_config, "head")
    assert DOMAIN_TABLES <= table_names(migrated_engine)
