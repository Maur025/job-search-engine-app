import pytest
from fastapi.testclient import TestClient
from sqlalchemy import Engine, inspect

from app_server.database.schema_check import OutdatedSchemaError
from app_server.main import app


def test_does_not_start_with_an_unmigrated_database(engine: Engine) -> None:
    with pytest.raises(OutdatedSchemaError, match="uv run alembic upgrade head"):
        with TestClient(app):
            pass

    assert inspect(engine).get_table_names() == []


def test_health_responds_with_a_migrated_database(migrated_engine: Engine) -> None:
    with TestClient(app) as client:
        response = client.get("/api/health")

    assert response.status_code == 200
    assert response.json() == {"status": "ok"}
