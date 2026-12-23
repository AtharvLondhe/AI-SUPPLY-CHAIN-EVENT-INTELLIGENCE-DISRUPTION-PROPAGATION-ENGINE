from datetime import date
import sys

from fastapi import APIRouter, HTTPException, Query

from app.config import ROOT_DIR

if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from Propagation.historical_disruption_service import (  # noqa: E402
    analyze_disruption_patterns,
    analyze_historical_events,
    get_historical_event,
    list_historical_events,
    propagate_event_impact,
    propagate_historical_disruptions,
)

router = APIRouter(
    prefix="/historical",
    tags=["Historical Disruptions"],
)


@router.get("/summary")
def historical_summary():
    """Aggregate KPIs across the historical disruption dataset (events.csv)."""
    try:
        return analyze_historical_events()
    except (FileNotFoundError, ValueError) as exc:
        raise HTTPException(status_code=500, detail=str(exc))


@router.get("/patterns")
def historical_patterns():
    """Average severity, duration, and confidence grouped by event type."""
    try:
        patterns = analyze_disruption_patterns()
        return {
            str(event_type): row
            for event_type, row in patterns.to_dict(orient="index").items()
        }
    except (FileNotFoundError, ValueError) as exc:
        raise HTTPException(status_code=500, detail=str(exc))


@router.get("/events")
def historical_events(
    event_type: str | None = None,
    severity: str | None = None,
    status: str | None = None,
    facility_id: str | None = None,
    date_from: date | None = None,
    date_to: date | None = None,
    limit: int = Query(50, ge=1, le=500),
    offset: int = Query(0, ge=0),
):
    """List and filter historical disruption events from events.csv."""
    try:
        return list_historical_events(
            event_type=event_type,
            severity=severity,
            status=status,
            facility_id=facility_id,
            date_from=date_from,
            date_to=date_to,
            limit=limit,
            offset=offset,
        )
    except (FileNotFoundError, ValueError) as exc:
        raise HTTPException(status_code=500, detail=str(exc))


@router.get("/events/{event_id}")
def historical_event_detail(event_id: str):
    """Retrieve a single historical disruption record by EventID."""
    try:
        event = get_historical_event(event_id)
    except (FileNotFoundError, ValueError) as exc:
        raise HTTPException(status_code=500, detail=str(exc))
    if event is None:
        raise HTTPException(status_code=404, detail=f"Historical event '{event_id}' not found")
    return event


@router.get("/events/{event_id}/propagate")
def propagate_single_historical_event(
    event_id: str,
    max_depth: int = Query(4, ge=1, le=6),
    decay_factor: float = Query(0.85, gt=0.0, le=1.0),
    min_impact: float = Query(0.05, ge=0.0, le=1.0),
    limit: int = Query(100, ge=1, le=500),
):
    """Trace downstream impact and inspectable paths for one historical event."""
    try:
        result = propagate_event_impact(
            event_id,
            max_depth=max_depth,
            decay_factor=decay_factor,
            min_impact=min_impact,
            limit=limit,
        )
    except (FileNotFoundError, ValueError) as exc:
        raise HTTPException(status_code=500, detail=str(exc))
    if result is None:
        raise HTTPException(status_code=404, detail=f"Historical event '{event_id}' not found")
    return result


@router.get("/propagate")
def propagate_historical_batch(
    event_type: str | None = None,
    severity: str | None = None,
    status: str | None = None,
    facility_id: str | None = None,
    date_from: date | None = None,
    date_to: date | None = None,
    max_depth: int = Query(4, ge=1, le=6),
    decay_factor: float = Query(0.85, gt=0.0, le=1.0),
    min_impact: float = Query(0.05, ge=0.0, le=1.0),
    per_event_limit: int = Query(50, ge=1, le=200),
    max_events: int = Query(150, ge=1, le=500),
    include_entities: bool = False,
):
    """Run baseline downstream propagation across filtered historical events."""
    try:
        return propagate_historical_disruptions(
            event_type=event_type,
            severity=severity,
            status=status,
            facility_id=facility_id,
            date_from=date_from,
            date_to=date_to,
            max_depth=max_depth,
            decay_factor=decay_factor,
            min_impact=min_impact,
            per_event_limit=per_event_limit,
            max_events=max_events,
            include_entities=include_entities,
        )
    except (FileNotFoundError, ValueError) as exc:
        raise HTTPException(status_code=500, detail=str(exc))
