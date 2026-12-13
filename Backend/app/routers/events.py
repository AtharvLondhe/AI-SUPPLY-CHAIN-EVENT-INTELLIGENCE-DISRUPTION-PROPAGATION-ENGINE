from datetime import date, datetime, time, timedelta
from typing import Literal

from fastapi import APIRouter, Depends, HTTPException, Query
from pydantic import BaseModel, Field
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import Event, Facility
from app.nlp_adapter import extract_event_fields

router = APIRouter(prefix="/events", tags=["events"])

Severity = Literal["Low", "Medium", "High", "Critical"]
Credibility = Literal["Low", "Medium", "High"]
Status = Literal["Detected", "Normalized", "Validated", "Geolocated", "Monitoring", "Closed"]


class EventIn(BaseModel):
    event_id: str | None = Field(None, max_length=20)  # Auto-generated (e.g., EVT00151) if omitted
    event_type: str = Field(min_length=2, max_length=50)
    event_timestamp: datetime | None = None
    location_facility_id: str | None = None
    city: str | None = None
    country: str | None = None
    severity: Severity | None = None
    source: str | None = None
    source_credibility: Credibility | None = None
    raw_event_text: str | None = None
    event_status: Status = "Detected"
    duration_estimate_days: int | None = Field(None, ge=0)


def _as_dict(obj) -> dict:
    return {c.name: getattr(obj, c.name) for c in obj.__table__.columns}


def _next_event_id(db: Session) -> str:
    last = db.scalar(select(func.max(Event.event_id)))
    number = int(last[3:]) + 1 if last and last[3:].isdigit() else 1
    return f"EVT{number:05d}"


def save_event(db: Session, payload: EventIn) -> dict:
    """Persist an event record; shared by POST /events and POST /events/from-text."""
    data = payload.model_dump()
    facility_id = data["location_facility_id"]
    if facility_id:
        facility = db.get(Facility, facility_id)
        if facility is None:
            raise HTTPException(422, f"Facility '{facility_id}' does not exist in facilities")
        data["city"] = data["city"] or facility.city
        data["country"] = data["country"] or facility.country
    if data["event_id"]:
        if db.get(Event, data["event_id"]):
            raise HTTPException(409, f"Event '{data['event_id']}' already exists")
    else:
        data["event_id"] = _next_event_id(db)
    event = Event(**data)
    db.add(event)
    db.commit()
    return _as_dict(event)


@router.post("", status_code=201)
def create_event(payload: EventIn, db: Session = Depends(get_db)):
    return save_event(db, payload)


@router.get("")
def list_events(
    severity: Severity | None = None,
    status: Status | None = None,
    event_type: str | None = None,
    country: str | None = None,
    city: str | None = None,
    facility_id: str | None = None,
    date_from: date | None = None,
    date_to: date | None = None,
    q: str | None = Query(None, description="Search inside raw event text"),
    sort: Literal["newest", "oldest"] = "newest",
    limit: int = Query(50, ge=1, le=500),
    offset: int = Query(0, ge=0),
    db: Session = Depends(get_db),
):
    query = select(Event)
    if severity:
        query = query.where(Event.severity == severity)
    if status:
        query = query.where(Event.event_status == status)
    if event_type:
        query = query.where(Event.event_type == event_type)
    if country:
        query = query.where(Event.country == country)
    if city:
        query = query.where(Event.city == city)
    if facility_id:
        query = query.where(Event.location_facility_id == facility_id)
    if date_from:
        query = query.where(Event.event_timestamp >= datetime.combine(date_from, time.min))
    if date_to:  # Include the full end date
        query = query.where(Event.event_timestamp < datetime.combine(date_to + timedelta(days=1), time.min))
    if q:
        query = query.where(Event.raw_event_text.ilike(f"%{q}%"))

    total = db.scalar(select(func.count()).select_from(query.subquery()))
    order = Event.event_timestamp.asc() if sort == "oldest" else Event.event_timestamp.desc()
    rows = db.scalars(query.order_by(order).limit(limit).offset(offset)).all()
    return {"total": total, "limit": limit, "offset": offset, "items": [_as_dict(r) for r in rows]}


@router.get("/{event_id}")
def get_event(event_id: str, db: Session = Depends(get_db)):
    event = db.get(Event, event_id)
    if event is None:
        raise HTTPException(404, f"Event '{event_id}' not found")
    return _as_dict(event)


class TextIn(BaseModel):
    text: str = Field(min_length=10)


class FromTextIn(TextIn):
    source: str | None = None
    source_credibility: Credibility | None = None
    event_timestamp: datetime | None = None


def _extract(db: Session, text: str) -> dict:
    cities = [c for (c,) in db.execute(select(Facility.city).distinct()) if c]
    fields = extract_event_fields(text, cities)
    facility = None
    if fields.get("city"):
        facility = db.scalars(
            select(Facility).where(Facility.city == fields["city"]).order_by(Facility.facility_id)
        ).first()
    fields["location_facility_id"] = facility.facility_id if facility else None
    fields["country"] = facility.country if facility else None
    return fields


@router.post("/extract")
def extract_from_text(body: TextIn, db: Session = Depends(get_db)):
    """Extract event type, city, severity, and duration from unstructured text without saving."""
    return _extract(db, body.text)


@router.post("/from-text", status_code=201)
def create_event_from_text(body: FromTextIn, db: Session = Depends(get_db)):
    """Extract structured event fields from text via NLP/rules and save the event."""
    fields = _extract(db, body.text)
    if not fields.get("event_type"):
        raise HTTPException(422, "Could not detect a known event type from the provided text")
    payload = EventIn(
        event_type=fields["event_type"],
        event_timestamp=body.event_timestamp or datetime.now().replace(microsecond=0),
        location_facility_id=fields["location_facility_id"],
        city=fields.get("city"),
        country=fields.get("country"),
        severity=fields.get("severity"),
        source=body.source,
        source_credibility=body.source_credibility,
        raw_event_text=body.text,
        duration_estimate_days=fields.get("duration_estimate_days"),
    )
    return {**save_event(db, payload), "extracted_by": fields["method"]}