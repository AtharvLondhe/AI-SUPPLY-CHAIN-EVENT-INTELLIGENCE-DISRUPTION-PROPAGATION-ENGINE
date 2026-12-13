import io

import pandas as pd

from app.errors import DataValidationError

# Expected CSV schemas for the 6 core supply-chain datasets (CSV column -> DB column)
DATASETS = {
    "suppliers": {
        "key": "supplier_id",
        "columns": {
            "SupplierID": "supplier_id", "SupplierName": "supplier_name",
            "City": "city", "Country": "country", "Capabilities": "capabilities",
            "SupplierTier": "supplier_tier", "LeadTimeDays": "lead_time_days",
            "RiskRating": "risk_rating", "Certification": "certification",
            "ActiveStatus": "active_status",
        },
        "ints": ["lead_time_days"], "floats": [], "dates": {}, "datetimes": {},
        "min_zero": ["lead_time_days"], "date_order": [], "fks": [],
    },
    "facilities": {
        "key": "facility_id",
        "columns": {
            "FacilityID": "facility_id", "FacilityName": "facility_name",
            "FacilityType": "facility_type", "City": "city", "Country": "country",
            "CapacityUnitsPerDay": "capacity_units_per_day",
            "StorageCapacityUnits": "storage_capacity_units",
            "OperationalStatus": "operational_status",
            "Latitude": "latitude", "Longitude": "longitude",
        },
        "ints": ["capacity_units_per_day", "storage_capacity_units"],
        "floats": ["latitude", "longitude"], "dates": {}, "datetimes": {},
        "min_zero": ["capacity_units_per_day", "storage_capacity_units"],
        "date_order": [], "fks": [],
    },
    "products": {
        "key": "sku",
        "columns": {
            "SKU": "sku", "ProductName": "product_name",
            "ProductCategory": "product_category", "ModelYear": "model_year",
            "BOM_PartNumbers": "bom_part_numbers",
            "ProductionLocation": "production_location",
            "UnitSellingPriceUSD": "unit_selling_price_usd",
            "TargetDailyProduction": "target_daily_production",
            "LifecycleStatus": "lifecycle_status",
        },
        "ints": ["model_year", "target_daily_production"],
        "floats": ["unit_selling_price_usd"], "dates": {}, "datetimes": {},
        "min_zero": ["unit_selling_price_usd", "target_daily_production"],
        "date_order": [],
        "fks": [("production_location", "facilities", "facility_id")],
    },
    "orders": {
        "key": "order_id",
        "columns": {
            "OrderID": "order_id", "SKU": "sku", "Quantity": "quantity",
            "DestinationFacilityID": "destination_facility_id",
            "OrderDate": "order_date", "RequiredDate": "required_date",
            "Priority": "priority", "OrderStatus": "order_status",
            "CustomerSegment": "customer_segment",
        },
        "ints": ["quantity"], "floats": [],
        "dates": {
            "order_date": ["%Y-%m-%d", "%d.%m.%y", "%d-%m-%Y"],
            "required_date": ["%Y-%m-%d", "%d.%m.%y", "%d-%m-%Y"],
        },
        "datetimes": {}, "min_zero": ["quantity"],
        "date_order": [("order_date", "required_date")],
        "fks": [("sku", "products", "sku"),
                ("destination_facility_id", "facilities", "facility_id")],
    },
    "shipments": {
        "key": "shipment_id",
        "columns": {
            "ShipmentID": "shipment_id", "SupplierID": "supplier_id",
            "PartNumber": "part_number", "OriginFacilityID": "origin_facility_id",
            "DestinationFacilityID": "destination_facility_id",
            "TransportMode": "transport_mode", "DispatchDate": "dispatch_date",
            "ETA": "eta", "ShipmentStatus": "shipment_status",
            "Quantity": "quantity", "FreightCostUSD": "freight_cost_usd",
        },
        "ints": ["quantity"], "floats": ["freight_cost_usd"],
        "dates": {
            "dispatch_date": ["%d-%m-%Y", "%d.%m.%y", "%Y-%m-%d"],
            "eta": ["%d-%m-%Y", "%d.%m.%y", "%Y-%m-%d"],
        },
        "datetimes": {}, "min_zero": ["quantity", "freight_cost_usd"],
        "date_order": [("dispatch_date", "eta")],
        "fks": [("supplier_id", "suppliers", "supplier_id"),
                ("origin_facility_id", "facilities", "facility_id"),
                ("destination_facility_id", "facilities", "facility_id")],
    },
    "events": {
        "key": "event_id",
        "columns": {
            "EventID": "event_id", "EventType": "event_type",
            "EventTimestamp": "event_timestamp",
            "LocationFacilityID": "location_facility_id", "City": "city",
            "Country": "country", "Severity": "severity", "Source": "source",
            "SourceCredibility": "source_credibility",
            "RawEventText": "raw_event_text", "EventStatus": "event_status",
            "DurationEstimateDays": "duration_estimate_days",
        },
        "ints": ["duration_estimate_days"], "floats": [], "dates": {},
        "datetimes": {
            "event_timestamp": [
                "%d-%m-%Y %H:%M",
                "%d.%m.%y %H:%M",
                "%Y-%m-%d %H:%M:%S",
                "%Y-%m-%dT%H:%M:%S",
            ]
        },
        "min_zero": ["duration_estimate_days"], "date_order": [],
        "fks": [("location_facility_id", "facilities", "facility_id")],
    },
}

# Foreign-key dependencies require loading datasets in this order
LOAD_ORDER = ["facilities", "suppliers", "products", "orders", "shipments", "events"]


def read_csv_bytes(dataset: str, raw: bytes) -> pd.DataFrame:
    """Read uploaded CSV bytes and verify that all expected columns are present."""
    spec = DATASETS[dataset]
    try:
        df = pd.read_csv(io.BytesIO(raw), dtype=str, keep_default_na=False)
    except Exception as exc:
        raise DataValidationError([f"Could not read CSV file: {exc}"])
    df.columns = [str(c).strip() for c in df.columns]
    missing = [c for c in spec["columns"] if c not in df.columns]
    if missing:
        raise DataValidationError([f"Missing required columns: {', '.join(missing)}"])
    if df.empty:
        raise DataValidationError(["CSV file is empty"])
    df = df[list(spec["columns"])]
    return df.replace("", pd.NA)