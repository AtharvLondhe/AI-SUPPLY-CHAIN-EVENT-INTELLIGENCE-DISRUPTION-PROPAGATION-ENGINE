import logging

from app.celery_app import celery_app
from app.config import RAW_DIR
from app.database import SessionLocal
from app.datasets import read_csv_bytes
from app.errors import DataValidationError
from app.loader import load_dataset

log = logging.getLogger(__name__)


@celery_app.task(name="app.tasks.ingest_events_file")
def ingest_events_file(filename: str = "events.csv") -> dict:
    """Load an events CSV file from data/raw into the database in the background."""
    path = (RAW_DIR / filename).resolve()
    if path.parent != RAW_DIR.resolve() or path.suffix.lower() != ".csv":
        raise ValueError("Only .csv files inside data/raw are allowed")
    if not path.exists():
        raise FileNotFoundError(f"{filename} was not found in data/raw")
    try:
        df = read_csv_bytes("events", path.read_bytes())
        with SessionLocal() as db:
            result = load_dataset(db, "events", df)
    except DataValidationError as exc:
        log.warning("events ingest validation failed: %s", exc.errors[:3])
        return {"status": "validation_failed", "errors": exc.errors}
    log.info("events ingest completed: %s", result)
    return {"status": "ok", **result}