from pathlib import Path

from sqlalchemy import Connection, Engine, create_engine, event, make_url


def create_database_engine(database_url: str) -> Engine:
    _create_database_directory(database_url)
    engine = create_engine(database_url)
    event.listen(engine, "connect", _configure_sqlite_connection)
    event.listen(engine, "begin", _begin_transaction)
    return engine


def _create_database_directory(database_url: str) -> None:
    database_path = make_url(database_url).database
    if database_path and database_path != ":memory:":
        Path(database_path).parent.mkdir(parents=True, exist_ok=True)


def _configure_sqlite_connection(dbapi_connection, connection_record) -> None:
    # Stop sqlite3 from managing transactions, so that schema changes are
    # part of the transaction and can be rolled back.
    dbapi_connection.isolation_level = None
    dbapi_connection.execute("PRAGMA foreign_keys = ON")


def _begin_transaction(connection: Connection) -> None:
    connection.exec_driver_sql("BEGIN")
