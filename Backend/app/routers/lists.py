from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import Facility, Product, ProductPart, Shipment, Supplier

router = APIRouter(tags=["lists"])


def _as_dict(obj) -> dict:
    return {c.name: getattr(obj, c.name) for c in obj.__table__.columns}


def _page(db: Session, query, order_col, limit: int, offset: int) -> dict:
    total = db.scalar(select(func.count()).select_from(query.subquery()))
    rows = db.scalars(query.order_by(order_col).limit(limit).offset(offset)).all()
    return {"total": total, "limit": limit, "offset": offset, "rows": rows}


@router.get("/suppliers")
def list_suppliers(
    country: str | None = None,
    tier: str | None = None,
    risk: str | None = None,
    active_status: str | None = None,
    limit: int = Query(50, ge=1, le=500),
    offset: int = Query(0, ge=0),
    db: Session = Depends(get_db),
):
    query = select(Supplier)
    if country:
        query = query.where(Supplier.country == country)
    if tier:
        query = query.where(Supplier.supplier_tier == tier)
    if risk:
        query = query.where(Supplier.risk_rating == risk)
    if active_status:
        query = query.where(Supplier.active_status == active_status)
    page = _page(db, query, Supplier.supplier_id, limit, offset)
    page["items"] = [_as_dict(r) for r in page.pop("rows")]
    return page


@router.get("/suppliers/{supplier_id}")
def get_supplier(supplier_id: str, db: Session = Depends(get_db)):
    supplier = db.get(Supplier, supplier_id)
    if supplier is None:
        raise HTTPException(404, f"Supplier '{supplier_id}' not found")
    return _as_dict(supplier)


def _parts_for(db: Session, skus: list[str]) -> dict[str, list[str]]:
    parts: dict[str, list[str]] = {sku: [] for sku in skus}
    rows = db.execute(
        select(ProductPart.sku, ProductPart.part_number)
        .where(ProductPart.sku.in_(skus))
        .order_by(ProductPart.part_number)
    )
    for sku, part in rows:
        parts[sku].append(part)
    return parts


@router.get("/products")
def list_products(
    category: str | None = None,
    lifecycle: str | None = None,
    limit: int = Query(50, ge=1, le=500),
    offset: int = Query(0, ge=0),
    db: Session = Depends(get_db),
):
    query = select(Product)
    if category:
        query = query.where(Product.product_category == category)
    if lifecycle:
        query = query.where(Product.lifecycle_status == lifecycle)
    page = _page(db, query, Product.sku, limit, offset)
    rows = page.pop("rows")
    parts = _parts_for(db, [r.sku for r in rows])
    page["items"] = [{**_as_dict(r), "parts": parts[r.sku]} for r in rows]
    return page


@router.get("/products/{sku}")
def get_product(sku: str, db: Session = Depends(get_db)):
    product = db.get(Product, sku)
    if product is None:
        raise HTTPException(404, f"Product '{sku}' not found")
    return {**_as_dict(product), "parts": _parts_for(db, [sku])[sku]}


@router.get("/facilities")
def list_facilities(
    country: str | None = None,
    facility_type: str | None = None,
    operational_status: str | None = None,
    limit: int = Query(50, ge=1, le=500),
    offset: int = Query(0, ge=0),
    db: Session = Depends(get_db),
):
    query = select(Facility)
    if country:
        query = query.where(Facility.country == country)
    if facility_type:
        query = query.where(Facility.facility_type == facility_type)
    if operational_status:
        query = query.where(Facility.operational_status == operational_status)
    page = _page(db, query, Facility.facility_id, limit, offset)
    page["items"] = [_as_dict(r) for r in page.pop("rows")]
    return page


@router.get("/facilities/{facility_id}")
def get_facility(facility_id: str, db: Session = Depends(get_db)):
    facility = db.get(Facility, facility_id)
    if facility is None:
        raise HTTPException(404, f"Facility '{facility_id}' not found")
    return _as_dict(facility)


@router.get("/components")
def list_components(
    limit: int = Query(50, ge=1, le=500),
    offset: int = Query(0, ge=0),
    db: Session = Depends(get_db),
):
    """Derive component inventory/usage across product BOMs and shipments."""
    used_in = dict(
        db.execute(
            select(ProductPart.part_number, func.count(func.distinct(ProductPart.sku)))
            .group_by(ProductPart.part_number)
        ).all()
    )
    shipped = dict(
        db.execute(
            select(Shipment.part_number, func.count(Shipment.shipment_id))
            .group_by(Shipment.part_number)
        ).all()
    )
    items = [
        {
            "part_number": part,
            "used_in_products": used_in.get(part, 0),
            "shipments": shipped.get(part, 0),
        }
        for part in sorted(set(used_in) | set(shipped))
    ]
    return {"total": len(items), "limit": limit, "offset": offset, "items": items[offset : offset + limit]}