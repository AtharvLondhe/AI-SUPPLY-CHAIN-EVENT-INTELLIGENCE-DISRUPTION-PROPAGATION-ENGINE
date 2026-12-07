import logging
import time
import uuid

import pandas as pd
from fastapi import Depends, FastAPI, Request
from fastapi.responses import JSONResponse
from sqlalchemy import text
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import Session

from app.config import RAW_DIR
from app.database import get_db
from app.errors import DataValidationError
from app.logging_config import setup_logging
from app.routers import ingest, lists

setup_logging()
log = logging.getLogger("app")

app = FastAPI(title="Supply Chain Event Intelligence API", version="0.1.0")
app.include_router(ingest.router)
app.include_router(lists.router)

CSV_NAMES = ["suppliers", "facilities", "products", "orders", "shipments", "events"]


@app.middleware("http")
async def log_requests(request: Request, call_next):
    request_id = uuid.uuid4().hex[:8]
    start = time.perf_counter()
    try:
        response = await call_next(request)
    except Exception:
        log.exception("[%s] %s %s crash zala", request_id, request.method, request.url.path)
        return JSONResponse(
            status_code=500,
            content={"error": "internal_error", "request_id": request_id},
        )
    ms = (time.perf_counter() - start) * 1000
    log.info("[%s] %s %s -> %s (%.0f ms)", request_id, request.method, request.url.path, response.status_code, ms)
    response.headers["X-Request-ID"] = request_id
    return response


@app.exception_handler(DataValidationError)
async def validation_error_handler(request: Request, exc: DataValidationError):
    log.warning("Validation failed: %s", exc.errors[:3])
    return JSONResponse(status_code=422, content={"error": "validation_failed", "errors": exc.errors})


@app.exception_handler(SQLAlchemyError)
async def database_error_handler(request: Request, exc: SQLAlchemyError):
    log.error("Database error", exc_info=exc)
    return JSONResponse(
        status_code=503,
        content={"error": "database_error", "message": "Database sobat problem aahe. Docker chalu aahe ka?"},
    )


@app.get("/health")
def health():
    return {"status": "ok"}


@app.get("/health/db")
def health_db(db: Session = Depends(get_db)):
    db.execute(text("SELECT 1"))
    return {"database": "connected"}


@app.get("/data/files")
def data_files():
    result = {}
    for name in CSV_NAMES:
        path = RAW_DIR / f"{name}.csv"
        if path.exists():
            df = pd.read_csv(path)
            result[name] = {"rows": len(df), "columns": list(df.columns)}
        else:
            result[name] = {"error": "file sapadli nahi (data/raw madhe thev)"}
    return result