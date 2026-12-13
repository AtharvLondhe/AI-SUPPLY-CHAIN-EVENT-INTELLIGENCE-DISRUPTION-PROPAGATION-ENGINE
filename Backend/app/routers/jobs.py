import os

from celery.result import AsyncResult
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel

from app.celery_app import celery_app
from app.tasks import ingest_events_file

router = APIRouter(prefix="/jobs", tags=["jobs"])

REDIS_DOWN = "Could not connect to Redis/Celery. Make sure Redis is running (docker compose up -d)."


class IngestRequest(BaseModel):
    filename: str = "events.csv"


@router.get("/schedule")
def get_schedule():
    """Return the configured periodic event-ingestion schedule."""
    minutes = int(os.getenv("INGEST_EVERY_MINUTES", "0"))
    return {
        "enabled": minutes > 0,
        "interval_minutes": minutes,
        "default_filename": "events.csv",
    }


@router.post("/ingest-events", status_code=202)
def start_ingest(req: IngestRequest = IngestRequest()):
    """Queue a background job to ingest an events CSV from data/raw. Poll GET /jobs/{job_id} for status."""
    name = req.filename
    if name != name.replace("\\", "/").split("/")[-1] or not name.lower().endswith(".csv"):
        raise HTTPException(400, "Provide a plain .csv filename (for example, events.csv), not a path")
    try:
        result = ingest_events_file.apply_async(args=[name], retry=False)
    except Exception:
        raise HTTPException(503, REDIS_DOWN)
    return {"job_id": result.id, "status": "queued", "filename": name}


@router.get("/{job_id}")
def job_status(job_id: str):
    try:
        res = AsyncResult(job_id, app=celery_app)
        out = {"job_id": job_id, "state": res.state}
        if res.successful():
            out["result"] = res.result
        elif res.failed():
            out["error"] = str(res.result)
    except Exception:
        raise HTTPException(503, REDIS_DOWN)
    return out