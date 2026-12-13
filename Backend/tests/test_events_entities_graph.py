from tests.conftest import RAW_DIR, upload
from tests.test_api import load_everything, needs_data


def _seed_supply_chain(client):
    fac_csv = (
        "FacilityID,FacilityName,FacilityType,City,Country,CapacityUnitsPerDay,"
        "StorageCapacityUnits,OperationalStatus,Latitude,Longitude\n"
        "FAC0001,Taipei Distribution Center,Distribution Center,Taipei,Taiwan,1000,5000,Operational,25.03,121.56\n"
        "FAC0002,Penang Assembly Plant,Assembly Plant,Penang,Malaysia,2000,8000,Operational,5.41,100.33\n"
    ).encode()
    sup_csv = (
        "SupplierID,SupplierName,City,Country,Capabilities,SupplierTier,"
        "LeadTimeDays,RiskRating,Certification,ActiveStatus\n"
        "SUP0001,Vertex Electronics Corp,Austin,USA,Semiconductors,Tier 1,14,High,ISO 9001,Active\n"
    ).encode()
    prod_csv = (
        "SKU,ProductName,ProductCategory,ModelYear,BOM_PartNumbers,ProductionLocation,"
        "UnitSellingPriceUSD,TargetDailyProduction,LifecycleStatus\n"
        "SKU-00001,Pulse Mobile 001,Mobile,2026,CMP-00012|CMP-00026,FAC0002,899.0,500,Active\n"
    ).encode()
    ord_csv = (
        "OrderID,SKU,Quantity,DestinationFacilityID,OrderDate,RequiredDate,Priority,OrderStatus,CustomerSegment\n"
        "ORD00001,SKU-00001,250,FAC0002,2026-12-01,2026-12-20,High,Open,Enterprise\n"
    ).encode()
    shp_csv = (
        "ShipmentID,SupplierID,PartNumber,OriginFacilityID,DestinationFacilityID,TransportMode,"
        "DispatchDate,ETA,ShipmentStatus,Quantity,FreightCostUSD\n"
        "SHP00001,SUP0001,CMP-00012,FAC0001,FAC0002,Ocean,01-12-2026,10-12-2026,In Transit,1200,4500.0\n"
    ).encode()
    evt_csv = (
        "EventID,EventType,EventTimestamp,LocationFacilityID,City,Country,Severity,Source,"
        "SourceCredibility,RawEventText,EventStatus,DurationEstimateDays\n"
        "EVT00001,Port Closure,02-12-2026 08:30,FAC0001,Taipei,Taiwan,Critical,Port Authority,"
        "High,Port closure in Taipei suspended container departures for 5 days.,Monitoring,5\n"
    ).encode()

    for name, data in [
        ("facilities", fac_csv),
        ("suppliers", sup_csv),
        ("products", prod_csv),
        ("orders", ord_csv),
        ("shipments", shp_csv),
        ("events", evt_csv),
    ]:
        resp = upload(client, name, content=data)
        assert resp.status_code == 200, resp.text


def test_event_crud_filters_and_nlp_extraction(client):
    _seed_supply_chain(client)

    # List & filter events
    listed = client.get("/events", params={"severity": "Critical", "q": "Taipei"})
    assert listed.status_code == 200
    assert listed.json()["total"] == 1
    assert listed.json()["items"][0]["event_id"] == "EVT00001"

    # Extract only (does not persist)
    extract_resp = client.post(
        "/events/extract",
        json={"text": "Severe typhoon and flood hit Taipei port operations for 2 weeks."},
    )
    assert extract_resp.status_code == 200
    ext = extract_resp.json()
    assert ext["event_type"] == "Severe Weather"
    assert ext["city"] == "Taipei"
    assert ext["location_facility_id"] == "FAC0001"
    assert ext["duration_estimate_days"] == 14

    # Create from unstructured text
    created_resp = client.post(
        "/events/from-text",
        json={
            "text": "Operations at Taipei facility shut down due to blackout for 3 days.",
            "source": "Grid Monitor",
            "source_credibility": "High",
        },
    )
    assert created_resp.status_code == 201
    created = created_resp.json()
    assert created["event_id"] == "EVT00002"
    assert created["event_type"] == "Power Disruption"
    assert created["location_facility_id"] == "FAC0001"


def test_job_schedule_and_eager_events_ingest(client):
    # Facilities must exist before events FK check passes
    fac_csv = (RAW_DIR / "facilities.csv").read_bytes()
    assert upload(client, "facilities", content=fac_csv).status_code == 200

    sched = client.get("/jobs/schedule")
    assert sched.status_code == 200
    assert "enabled" in sched.json()

    queued = client.post("/jobs/ingest-events", json={"filename": "events.csv"})
    assert queued.status_code == 202
    job_id = queued.json()["job_id"]

    status = client.get(f"/jobs/{job_id}")
    assert status.status_code == 200
    body = status.json()
    assert body["state"] == "SUCCESS"
    assert body["result"]["status"] == "ok"
    assert body["result"]["rows"] == 150


def test_entity_resolution_sync_alias_and_resolve(client):
    _seed_supply_chain(client)

    sync = client.post("/entities/sync")
    assert sync.status_code == 200
    assert sync.json()["synced"] >= 6

    # Fuzzy resolution with corporate suffix & city signal
    fuzzy = client.post(
        "/entities/resolve",
        json={"name": "Vertex Electronics Inc", "entity_type": "supplier", "city": "Austin"},
    )
    assert fuzzy.status_code == 200
    res = fuzzy.json()
    assert res["resolved"] is True
    assert res["match"]["canonical_id"] == "ENT-SUP0001"
    assert res["match"]["confidence"] >= 0.75

    # Register custom alias and verify alias resolution
    alias = client.post(
        "/entities/aliases",
        json={"canonical_id": "ENT-SUP0001", "alias_name": "VTX Semi", "source": "erp_import"},
    )
    assert alias.status_code == 201

    aliased = client.post("/entities/resolve", json={"name": "VTX Semi"})
    assert aliased.status_code == 200
    assert aliased.json()["match"]["canonical_id"] == "ENT-SUP0001"
    assert aliased.json()["match"]["match_method"] == "alias"


def test_graph_neighbors_downstream_and_dependency_path(client):
    _seed_supply_chain(client)

    summary = client.get("/graph/summary")
    assert summary.status_code == 200
    assert summary.json()["total_nodes"] >= 7
    assert summary.json()["total_edges"] >= 6

    neighbors = client.get("/graph/neighbors/FAC0001")
    assert neighbors.status_code == 200
    assert neighbors.json()["incoming_count"] >= 1
    assert neighbors.json()["outgoing_count"] >= 1

    downstream = client.get("/graph/downstream/EVT00001", params={"max_depth": 4})
    assert downstream.status_code == 200
    reached_ids = {item["entity"]["id"] for item in downstream.json()["entities"]}
    assert "FAC0001" in reached_ids
    assert "SKU-00001" in reached_ids
    assert "ORD00001" in reached_ids

    path_resp = client.get("/graph/path", params={"source_id": "EVT00001", "target_id": "ORD00001"})
    assert path_resp.status_code == 200
    path_data = path_resp.json()
    assert path_data["found"] is True
    assert path_data["paths"][0]["hops"] >= 3
    assert "DISRUPTS" in path_data["paths"][0]["explanation"]


@needs_data
def test_full_csv_datasets_and_summary(client):
    load_everything(client)
    summary = client.get("/summary")
    assert summary.status_code == 200
    counts = summary.json()["counts"]
    assert counts["suppliers"] == 150
    assert counts["facilities"] == 150
    assert counts["products"] == 150
    assert counts["orders"] == 150
    assert counts["shipments"] == 150
    assert counts["events"] == 150
