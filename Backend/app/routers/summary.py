from fastapi import APIRouter, Depends
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import CanonicalEntity, Event, Facility, Order, Product, ProductPart, Shipment, Supplier

router = APIRouter(tags=["summary"])


@router.get("/summary")
def dashboard_summary(db: Session = Depends(get_db)):
    """Return high-level supply-chain KPIs and event counts for the dashboard."""
    events_by_severity = dict(
        db.execute(select(Event.severity, func.count(Event.event_id)).group_by(Event.severity)).all()
    )
    events_by_status = dict(
        db.execute(select(Event.event_status, func.count(Event.event_id)).group_by(Event.event_status)).all()
    )
    high_risk_suppliers = db.scalar(
        select(func.count(Supplier.supplier_id)).where(Supplier.risk_rating.in_(["High", "Critical"]))
    ) or 0
    active_events = db.scalar(
        select(func.count(Event.event_id)).where(Event.event_status != "Closed")
    ) or 0

    return {
        "counts": {
            "suppliers": db.scalar(select(func.count(Supplier.supplier_id))) or 0,
            "facilities": db.scalar(select(func.count(Facility.facility_id))) or 0,
            "products": db.scalar(select(func.count(Product.sku))) or 0,
            "components": db.scalar(select(func.count(func.distinct(ProductPart.part_number)))) or 0,
            "orders": db.scalar(select(func.count(Order.order_id))) or 0,
            "shipments": db.scalar(select(func.count(Shipment.shipment_id))) or 0,
            "events": db.scalar(select(func.count(Event.event_id))) or 0,
            "canonical_entities": db.scalar(select(func.count(CanonicalEntity.canonical_id))) or 0,
        },
        "risk_highlights": {
            "active_events": active_events,
            "high_risk_suppliers": high_risk_suppliers,
            "events_by_severity": events_by_severity,
            "events_by_status": events_by_status,
        },
    }
