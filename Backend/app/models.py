from datetime import date, datetime

from sqlalchemy import Date, DateTime, Float, ForeignKey, Integer, String, Text, UniqueConstraint
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column


class Base(DeclarativeBase):
    pass


class Supplier(Base):
    __tablename__ = "suppliers"

    supplier_id: Mapped[str] = mapped_column(String(20), primary_key=True)
    supplier_name: Mapped[str] = mapped_column(String(150))
    city: Mapped[str | None] = mapped_column(String(100))
    country: Mapped[str | None] = mapped_column(String(100))
    capabilities: Mapped[str | None] = mapped_column(String(150))
    supplier_tier: Mapped[str | None] = mapped_column(String(20))
    lead_time_days: Mapped[int | None] = mapped_column(Integer)
    risk_rating: Mapped[str | None] = mapped_column(String(20))
    certification: Mapped[str | None] = mapped_column(String(50))
    active_status: Mapped[str | None] = mapped_column(String(30))


class Facility(Base):
    __tablename__ = "facilities"

    facility_id: Mapped[str] = mapped_column(String(20), primary_key=True)
    facility_name: Mapped[str] = mapped_column(String(150))
    facility_type: Mapped[str | None] = mapped_column(String(50))
    city: Mapped[str | None] = mapped_column(String(100))
    country: Mapped[str | None] = mapped_column(String(100))
    capacity_units_per_day: Mapped[int | None] = mapped_column(Integer)
    storage_capacity_units: Mapped[int | None] = mapped_column(Integer)
    operational_status: Mapped[str | None] = mapped_column(String(30))
    latitude: Mapped[float | None] = mapped_column(Float)
    longitude: Mapped[float | None] = mapped_column(Float)


class Product(Base):
    __tablename__ = "products"

    sku: Mapped[str] = mapped_column(String(20), primary_key=True)
    product_name: Mapped[str] = mapped_column(String(150))
    product_category: Mapped[str | None] = mapped_column(String(50))
    model_year: Mapped[int | None] = mapped_column(Integer)
    production_location: Mapped[str | None] = mapped_column(ForeignKey("facilities.facility_id"))
    unit_selling_price_usd: Mapped[float | None] = mapped_column(Float)
    target_daily_production: Mapped[int | None] = mapped_column(Integer)
    lifecycle_status: Mapped[str | None] = mapped_column(String(30))


class ProductPart(Base):
    """BOM: ek product madhe konte parts (CMP-xxxxx) aahet."""

    __tablename__ = "product_parts"
    __table_args__ = (UniqueConstraint("sku", "part_number", name="uq_product_part"),)

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    sku: Mapped[str] = mapped_column(ForeignKey("products.sku"), index=True)
    part_number: Mapped[str] = mapped_column(String(20), index=True)


class Order(Base):
    __tablename__ = "orders"

    order_id: Mapped[str] = mapped_column(String(20), primary_key=True)
    sku: Mapped[str] = mapped_column(ForeignKey("products.sku"), index=True)
    quantity: Mapped[int | None] = mapped_column(Integer)
    destination_facility_id: Mapped[str | None] = mapped_column(ForeignKey("facilities.facility_id"))
    order_date: Mapped[date | None] = mapped_column(Date)
    required_date: Mapped[date | None] = mapped_column(Date)
    priority: Mapped[str | None] = mapped_column(String(20))
    order_status: Mapped[str | None] = mapped_column(String(30))
    customer_segment: Mapped[str | None] = mapped_column(String(30))


class Shipment(Base):
    __tablename__ = "shipments"

    shipment_id: Mapped[str] = mapped_column(String(20), primary_key=True)
    supplier_id: Mapped[str] = mapped_column(ForeignKey("suppliers.supplier_id"), index=True)
    part_number: Mapped[str] = mapped_column(String(20), index=True)
    origin_facility_id: Mapped[str | None] = mapped_column(ForeignKey("facilities.facility_id"))
    destination_facility_id: Mapped[str | None] = mapped_column(ForeignKey("facilities.facility_id"))
    transport_mode: Mapped[str | None] = mapped_column(String(30))
    dispatch_date: Mapped[date | None] = mapped_column(Date)
    eta: Mapped[date | None] = mapped_column(Date)
    shipment_status: Mapped[str | None] = mapped_column(String(30))
    quantity: Mapped[int | None] = mapped_column(Integer)
    freight_cost_usd: Mapped[float | None] = mapped_column(Float)


class Event(Base):
    __tablename__ = "events"

    event_id: Mapped[str] = mapped_column(String(20), primary_key=True)
    event_type: Mapped[str] = mapped_column(String(50), index=True)
    event_timestamp: Mapped[datetime | None] = mapped_column(DateTime)
    location_facility_id: Mapped[str | None] = mapped_column(ForeignKey("facilities.facility_id"), index=True)
    city: Mapped[str | None] = mapped_column(String(100))
    country: Mapped[str | None] = mapped_column(String(100))
    severity: Mapped[str | None] = mapped_column(String(20))
    source: Mapped[str | None] = mapped_column(String(100))
    source_credibility: Mapped[str | None] = mapped_column(String(20))
    raw_event_text: Mapped[str | None] = mapped_column(Text)
    event_status: Mapped[str | None] = mapped_column(String(30))
    duration_estimate_days: Mapped[int | None] = mapped_column(Integer)


# dataset naav -> table class
MODELS = {
    "suppliers": Supplier,
    "facilities": Facility,
    "products": Product,
    "orders": Order,
    "shipments": Shipment,
    "events": Event,
}