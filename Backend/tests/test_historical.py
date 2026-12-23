def test_historical_summary_and_patterns(client):
    summary = client.get("/historical/summary")
    assert summary.status_code == 200
    body = summary.json()
    assert body["total_events"] == 150
    assert body["facilities_affected"] >= 1
    assert isinstance(body["average_duration_days"], float)
    assert isinstance(body["average_confidence"], float)
    assert len(body["top_affected_facilities"]) <= 10

    patterns = client.get("/historical/patterns")
    assert patterns.status_code == 200
    pat_body = patterns.json()
    assert len(pat_body) >= 1
    first = next(iter(pat_body.values()))
    assert {"TotalEvents", "AverageSeverity", "AverageDuration", "AverageConfidence"}.issubset(first.keys())


def test_historical_events_filter_and_detail(client):
    listed = client.get("/historical/events", params={"limit": 10})
    assert listed.status_code == 200
    data = listed.json()
    assert data["total"] == 150
    assert len(data["items"]) == 10

    sample_id = data["items"][0]["event_id"]
    detail = client.get(f"/historical/events/{sample_id}")
    assert detail.status_code == 200
    assert detail.json()["event_id"] == sample_id

    missing = client.get("/historical/events/EVT99999")
    assert missing.status_code == 404


def test_historical_single_event_propagation(client):
    resp = client.get("/historical/events/EVT00001/propagate", params={"max_depth": 4, "limit": 25})
    assert resp.status_code == 200
    body = resp.json()
    assert body["engine"] == "csv_rule_baseline_v1"
    assert body["event"]["event_id"] == "EVT00001"
    assert body["summary"]["total_affected"] >= 1
    assert body["summary"]["direct_count"] == 1

    # Verify attenuation, confidence, exposure tier, and explainable path fields
    first = body["affected_entities"][0]
    assert first["exposure_type"] == "direct"
    assert first["hops"] == 1
    assert 0.0 <= first["impact_score"] <= 1.0
    assert 0.0 <= first["confidence"] <= 1.0
    assert first["basis"] == "model_derived_rule_baseline"
    assert "OCCURS_AT" in first["path_explanation"]
    assert len(first["path"]) == 1

    # Deeper indirect entities must exist or be cleanly bounded; score cannot exceed root_impact
    for item in body["affected_entities"]:
        assert item["impact_score"] <= body["parameters"]["root_impact"] + 1e-6

    missing = client.get("/historical/events/EVT99999/propagate")
    assert missing.status_code == 404


def test_historical_batch_propagation_filtered(client):
    resp = client.get(
        "/historical/propagate",
        params={"severity": "High", "max_events": 10, "max_depth": 4},
    )
    assert resp.status_code == 200
    body = resp.json()
    assert body["engine"] == "csv_rule_baseline_v1"
    assert body["analysed_events"] <= 10
    assert body["analysed_events"] + body["skipped_events"] == min(body["total_matching_events"], 10)
    assert len(body["events"]) == body["analysed_events"] + body["skipped_events"]
    assert isinstance(body["affected_entities_by_type"], dict)
