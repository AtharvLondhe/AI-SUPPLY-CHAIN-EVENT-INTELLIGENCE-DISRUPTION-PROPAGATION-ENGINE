import os
from pathlib import Path

# Set before importing app so tests use local SQLite and in-memory eager Celery tasks
TEST_DB = Path(__file__).resolve().parent / "test.db"
os.environ["DATABASE_URL"] = f"sqlite:///{TEST_DB.as_posix()}"
os.environ.setdefault("CELERY_ALWAYS_EAGER", "1")

import pytest
from fastapi.testclient import TestClient

from app.database import engine
from app.main import app
from app.models import Base

RAW_DIR = Path(__file__).resolve().parents[2] / "data" / "raw"


@pytest.fixture()
def client():
    """Pratyek test la rikama database."""
    Base.metadata.drop_all(engine)
    Base.metadata.create_all(engine)
    return TestClient(app)


def upload(client, dataset, content=None, filename=None, **params):
    """Helper: CSV upload kar. content nasel tar data/raw madhli file vapar."""
    if content is None:
        content = (RAW_DIR / f"{dataset}.csv").read_bytes()
    name = filename or f"{dataset}.csv"
    return client.post(f"/ingest/{dataset}", params=params, files={"file": (name, content, "text/csv")})