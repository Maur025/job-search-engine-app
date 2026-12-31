from collections.abc import AsyncGenerator
from contextlib import asynccontextmanager

from fastapi import FastAPI

from app_server.database.engine import create_database_engine
from app_server.database.schema_check import check_schema_is_current
from app_server.settings import Settings


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncGenerator[None]:
    engine = create_database_engine(Settings().database_url)
    try:
        check_schema_is_current(engine)
    finally:
        engine.dispose()
    yield


app = FastAPI(lifespan=lifespan)


@app.get("/api/health")
def read_health():
    return {"status": "ok"}
