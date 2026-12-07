from fastapi import APIRouter, Depends, File, HTTPException, UploadFile
from sqlalchemy.orm import Session

from app.config import MAX_UPLOAD_MB
from app.database import get_db
from app.datasets import DATASETS, read_csv_bytes
from app.loader import load_dataset  # type: ignore

router = APIRouter(prefix="/ingest", tags=["ingest"])


@router.post("/{dataset}")
async def ingest(
    dataset: str,
    file: UploadFile = File(...),
    dry_run: bool = False,
    db: Session = Depends(get_db),
):
    """CSV upload kar. dry_run=true kela tar fakt tapasto, database madhe lihit nahi."""
    if dataset not in DATASETS:
        raise HTTPException(404, f"Dataset '{dataset}' nahi. Options: {', '.join(DATASETS)}")
    if not (file.filename or "").lower().endswith(".csv"):
        raise HTTPException(400, "Fakt .csv file chalel")
    raw = await file.read()
    if len(raw) > MAX_UPLOAD_MB * 1024 * 1024:
        raise HTTPException(413, f"File {MAX_UPLOAD_MB} MB peksha mothi aahe")
    df = read_csv_bytes(dataset, raw)
    return load_dataset(db, dataset, df, dry_run=dry_run)