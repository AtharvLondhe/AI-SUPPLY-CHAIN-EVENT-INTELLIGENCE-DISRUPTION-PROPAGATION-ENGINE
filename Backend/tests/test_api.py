import pytest

from tests.conftest import RAW_DIR, upload

needs_data = pytest.mark.skipif(not RAW_DIR.exists(), reason="data/raw folder nahi")

LOAD_ORDER = ["facilities", "suppliers", "products", "orders", "shipments", "events"]


def load_everything(client):
    for name in LOAD_ORDER:
        assert upload(client, name).status_code == 200


def test_health(client):
    assert client.get("/health").json() == {"status": "ok"}


def test_health_db(client):
    assert client.get("/health/db").json() == {"database": "connected"}


def test_unknown_dataset_is_404(client):
    assert upload(client, "foo", content=b"a,b").status_code == 404


def test_non_csv_file_is_400(client):
    r = upload(client, "suppliers", content=b"a,b", filename="suppliers.txt")
    assert r.status_code == 400


def test_missing_columns_is_422(client):
    r = upload(client, "suppliers", content=b"SupplierID,City\nSUP1,Pune\n")
    assert r.status_code == 422
    assert "SupplierName" in r.json()["errors"][0]


def test_bad_number_and_date_are_reported_with_row_number(client):
    header = (
        "OrderID,SKU,Quantity,DestinationFacilityID,OrderDate,RequiredDate,"
        "Priority,OrderStatus,CustomerSegment\n"
    )
    row = "ORD1,SKU-1,abc,FAC1,2026-13-45,2026-01-01,High,Open,Retail\n"
    r = upload(client, "orders", content=(header + row).encode())
    assert r.status_code == 422
    errors = " ".join(r.json()["errors"])
    assert "Row 2" in errors and "quantity" in errors and "order_date" in errors


@needs_data
def test_dry_run_does_not_write(client):
    r = upload(client, "facilities", dry_run="true")
    assert r.status_code == 200
    assert r.json()["rows"] == 150 and r.json()["dry_run"] is True
    assert client.get("/suppliers").json()["total"] == 0


@needs_data
def test_events_before_facilities_is_rejected(client):
    r = upload(client, "events")
    assert r.status_code == 422
    assert "facilities" in r.json()["errors"][0]


@needs_data
def test_load_suppliers_and_list(client):
    load_everything(client)
    data = client.get("/suppliers", params={"country": "India", "limit": 5}).json()
    assert data["total"] > 0 and len(data["items"]) == 5


@needs_data
def test_loading_twice_updates_not_duplicates(client):
    upload(client, "facilities")
    again = upload(client, "facilities").json()
    assert again["inserted"] == 0 and again["updated"] == 150


@needs_data
def test_product_has_parts_and_components_list(client):
    load_everything(client)
    product = client.get("/products/SKU-00001").json()
    assert product["parts"] == ["CMP-00012", "CMP-00026"]
    components = client.get("/components", params={"limit": 3}).json()
    assert components["total"] > 100 and len(components["items"]) == 3


def test_unknown_supplier_is_404(client):
    assert client.get("/suppliers/SUP9999").status_code == 404


def test_invalid_limit_is_422(client):
    assert client.get("/suppliers", params={"limit": 0}).status_code == 422