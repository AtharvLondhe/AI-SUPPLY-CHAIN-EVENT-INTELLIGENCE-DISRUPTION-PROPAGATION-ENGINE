"""Historical disruption analysis and baseline downstream propagation service.

Uses the repository's structured root CSV datasets (aligned with `load_graph.cypher`)
so historical summaries, disruption patterns, and rule-based downstream impact
propagation work standalone without requiring a live PostgreSQL or Neo4j connection.
"""

from __future__ import annotations

from collections import Counter, defaultdict, deque
from dataclasses import dataclass, field
from datetime import date, datetime, time, timedelta
import math
from pathlib import Path
from typing import Any

import pandas as pd

# Project root containing events.csv, facilities.csv, products.csv, etc.
BASE_DIR = Path(__file__).resolve().parent.parent
EVENTS_FILE = BASE_DIR / "events.csv"

SEVERITY_WEIGHTS: dict[str, float] = {
    "Low": 0.25,
    "Medium": 0.50,
    "High": 0.75,
    "Critical": 1.00,
}

SEVERITY_SCORES: dict[str, int] = {
    "Low": 1,
    "Medium": 2,
    "High": 3,
    "Critical": 4,
}

REQUIRED_EVENT_COLUMNS = [
    "EventID",
    "EventType",
    "EventTimestamp",
    "LocationFacilityID",
    "Severity",
    "EventStatus",
    "DurationEstimateDays",
    "Confidence",
]

# Active shipments/orders carry higher propagation relevance than completed ones.
SHIPMENT_STATUS_FACTOR: dict[str, float] = {
    "Delayed": 1.0,
    "In Transit": 0.9,
    "Dispatched": 0.85,
    "Scheduled": 0.7,
    "Delivered": 0.35,
    "Cancelled": 0.0,
}

ORDER_STATUS_FACTOR: dict[str, float] = {
    "Open": 1.0,
    "In Progress": 0.95,
    "Backordered": 1.0,
    "Delayed": 1.0,
    "Pending": 0.9,
    "Shipped": 0.4,
    "Delivered": 0.2,
    "Cancelled": 0.0,
}


def _clean_float(value: Any, decimals: int = 3) -> float | None:
    if value is None or (isinstance(value, float) and math.isnan(value)) or pd.isna(value):
        return None
    return round(float(value), decimals)


def _clean_int(value: Any) -> int | None:
    if value is None or (isinstance(value, float) and math.isnan(value)) or pd.isna(value):
        return None
    return int(value)


def _clean_str(value: Any) -> str | None:
    if value is None or (isinstance(value, float) and math.isnan(value)) or pd.isna(value):
        return None
    text = str(value).strip()
    return text or None


def _exposure_tier(impact_score: float) -> str:
    if impact_score >= 0.65:
        return "High"
    if impact_score >= 0.35:
        return "Medium"
    return "Low"


def _confidence_tier(confidence: float) -> str:
    if confidence >= 0.80:
        return "High"
    if confidence >= 0.55:
        return "Medium"
    return "Low"


def _duration_factor(duration_days: int | None) -> float:
    """Scale event impact by estimated disruption duration (saturating around 30 days)."""
    if duration_days is None or duration_days <= 0:
        return 0.5
    return round(min(1.0, 0.35 + (duration_days / 30.0) * 0.65), 3)


def load_historical_events(base_dir: Path = BASE_DIR) -> pd.DataFrame:
    """Load and validate historical disruption records from events.csv."""
    events_file = base_dir / "events.csv"
    if not events_file.exists():
        raise FileNotFoundError(f"Historical events file not found: {events_file}")

    events = pd.read_csv(events_file)
    missing = [col for col in REQUIRED_EVENT_COLUMNS if col not in events.columns]
    if missing:
        raise ValueError(f"Missing columns: {missing}")

    events = events.copy()
    events["EventTimestamp"] = pd.to_datetime(events["EventTimestamp"], errors="coerce")
    events["DurationEstimateDays"] = pd.to_numeric(events["DurationEstimateDays"], errors="coerce")
    events["Confidence"] = pd.to_numeric(events["Confidence"], errors="coerce")
    return events


def _filter_events(
    events: pd.DataFrame,
    *,
    event_type: str | None = None,
    severity: str | None = None,
    status: str | None = None,
    facility_id: str | None = None,
    date_from: date | None = None,
    date_to: date | None = None,
) -> pd.DataFrame:
    filtered = events
    if event_type:
        filtered = filtered[filtered["EventType"] == event_type]
    if severity:
        filtered = filtered[filtered["Severity"] == severity]
    if status:
        filtered = filtered[filtered["EventStatus"] == status]
    if facility_id:
        filtered = filtered[filtered["LocationFacilityID"] == facility_id]
    if date_from:
        filtered = filtered[filtered["EventTimestamp"] >= datetime.combine(date_from, time.min)]
    if date_to:
        filtered = filtered[
            filtered["EventTimestamp"] < datetime.combine(date_to + timedelta(days=1), time.min)
        ]
    return filtered


def _event_row_to_dict(row: pd.Series) -> dict[str, Any]:
    ts = row.get("EventTimestamp")
    return {
        "event_id": _clean_str(row.get("EventID")),
        "event_type": _clean_str(row.get("EventType")),
        "event_timestamp": ts.isoformat() if pd.notna(ts) else None,
        "location_facility_id": _clean_str(row.get("LocationFacilityID")),
        "city": _clean_str(row.get("City")),
        "country": _clean_str(row.get("Country")),
        "severity": _clean_str(row.get("Severity")),
        "source": _clean_str(row.get("Source")),
        "source_credibility": _clean_str(row.get("SourceCredibility")),
        "raw_event_text": _clean_str(row.get("RawEventText")),
        "event_status": _clean_str(row.get("EventStatus")),
        "duration_estimate_days": _clean_int(row.get("DurationEstimateDays")),
        "confidence": _clean_float(row.get("Confidence"), 3),
    }


def list_historical_events(
    *,
    event_type: str | None = None,
    severity: str | None = None,
    status: str | None = None,
    facility_id: str | None = None,
    date_from: date | None = None,
    date_to: date | None = None,
    limit: int = 50,
    offset: int = 0,
    base_dir: Path = BASE_DIR,
) -> dict[str, Any]:
    """Return filtered, paginated historical disruption records."""
    events = _filter_events(
        load_historical_events(base_dir),
        event_type=event_type,
        severity=severity,
        status=status,
        facility_id=facility_id,
        date_from=date_from,
        date_to=date_to,
    ).sort_values("EventTimestamp", ascending=False, na_position="last")

    total = len(events)
    page = events.iloc[offset : offset + limit]
    return {
        "total": total,
        "limit": limit,
        "offset": offset,
        "items": [_event_row_to_dict(row) for _, row in page.iterrows()],
    }


def get_historical_event(event_id: str, base_dir: Path = BASE_DIR) -> dict[str, Any] | None:
    """Fetch a single historical disruption event by EventID."""
    events = load_historical_events(base_dir)
    matched = events[events["EventID"] == event_id]
    if matched.empty:
        return None
    return _event_row_to_dict(matched.iloc[0])


def analyze_historical_events(base_dir: Path = BASE_DIR) -> dict[str, Any]:
    """Summarize historical disruption records."""
    events = load_historical_events(base_dir)
    top_facilities = (
        events["LocationFacilityID"].dropna().value_counts().head(10).to_dict()
    )

    return {
        "total_events": int(len(events)),
        "event_types": {str(k): int(v) for k, v in events["EventType"].value_counts().to_dict().items()},
        "severity_distribution": {
            str(k): int(v) for k, v in events["Severity"].value_counts().to_dict().items()
        },
        "status_distribution": {
            str(k): int(v) for k, v in events["EventStatus"].value_counts().to_dict().items()
        },
        "average_duration_days": _clean_float(events["DurationEstimateDays"].mean(), 2),
        "average_confidence": _clean_float(events["Confidence"].mean(), 3),
        "facilities_affected": int(events["LocationFacilityID"].nunique()),
        "top_affected_facilities": {str(k): int(v) for k, v in top_facilities.items()},
    }


def analyze_disruption_patterns(base_dir: Path = BASE_DIR) -> pd.DataFrame:
    """Aggregate disruption counts, severity, duration, and confidence by event type."""
    events = load_historical_events(base_dir)
    events["SeverityScore"] = events["Severity"].map(SEVERITY_SCORES)

    patterns = (
        events.groupby("EventType")
        .agg(
            TotalEvents=("EventID", "count"),
            AverageSeverity=("SeverityScore", "mean"),
            AverageDuration=("DurationEstimateDays", "mean"),
            AverageConfidence=("Confidence", "mean"),
        )
        .round(2)
        .sort_values("AverageSeverity", ascending=False)
    )
    return patterns


# ---------------------------------------------------------------------------
# Baseline downstream disruption propagation graph (aligned with load_graph.cypher)
# ---------------------------------------------------------------------------


@dataclass
class GraphEdge:
    source: str
    target: str
    relationship: str
    weight: float = 1.0
    confidence: float = 1.0
    basis: str = "observed"
    source_file: str = ""
    metadata: dict[str, Any] = field(default_factory=dict)

    def to_dict(self) -> dict[str, Any]:
        return {
            "source": self.source,
            "target": self.target,
            "relationship": self.relationship,
            "weight": round(self.weight, 3),
            "confidence": round(self.confidence, 3),
            "basis": self.basis,
            "source_file": self.source_file,
            "metadata": self.metadata,
        }


@dataclass
class SupplyNetworkGraph:
    nodes: dict[str, dict[str, Any]] = field(default_factory=dict)
    outgoing: dict[str, list[GraphEdge]] = field(default_factory=lambda: defaultdict(list))

    def add_node(self, node_id: str, node_type: str, label: str, **attrs: Any) -> None:
        self.nodes[node_id] = {"id": node_id, "type": node_type, "label": label, **attrs}

    def add_edge(self, edge: GraphEdge) -> None:
        if edge.source in self.nodes and edge.target in self.nodes:
            self.outgoing[edge.source].append(edge)


def _read_optional_csv(path: Path) -> pd.DataFrame | None:
    return pd.read_csv(path) if path.exists() else None


def build_propagation_graph(base_dir: Path = BASE_DIR) -> SupplyNetworkGraph:
    """Build a directed downstream-impact graph from the root CSV datasets.

    Edge directions reflect *disruption flow* (matching the Neo4j propagation plan):
      Event     --[OCCURS_AT]-->     Facility
      Facility  --[PRODUCES]-->      Product       (inverse of Neo4j PRODUCED_AT)
      Facility  --[ORIGIN_OF]-->     Shipment      (inverse of Neo4j ORIGINATES_AT)
      Facility  --[RECEIVES_ORDER]-> Order         (inverse of Neo4j DELIVER_TO)
      Shipment  --[CARRIES]-->       Component
      Shipment  --[DELIVERS_TO]-->   Facility
      Component --[USED_IN]-->       Product
      Product   --[FULFILLS]-->      Order         (inverse of Neo4j FOR_PRODUCT)
      Order     --[PLACED_BY]-->     Customer
    """
    graph = SupplyNetworkGraph()

    facilities = _read_optional_csv(base_dir / "facilities.csv")
    if facilities is not None:
        for _, r in facilities.iterrows():
            fid = _clean_str(r.get("FacilityID"))
            if not fid:
                continue
            graph.add_node(
                fid,
                "facility",
                _clean_str(r.get("FacilityName")) or fid,
                facility_type=_clean_str(r.get("FacilityType")),
                city=_clean_str(r.get("City")),
                country=_clean_str(r.get("Country")),
                operational_status=_clean_str(r.get("OperationalStatus")),
            )

    components = _read_optional_csv(base_dir / "components.csv")
    if components is not None:
        for _, r in components.iterrows():
            part = _clean_str(r.get("PartNumber"))
            if not part:
                continue
            graph.add_node(
                part,
                "component",
                part,
                in_bom=str(r.get("InBOM", "")).lower() == "true",
                has_known_supplier=str(r.get("HasSupplier", "")).lower() == "true",
            )

    products = _read_optional_csv(base_dir / "products.csv")
    if products is not None:
        for _, r in products.iterrows():
            sku = _clean_str(r.get("SKU"))
            if not sku:
                continue
            graph.add_node(
                sku,
                "product",
                _clean_str(r.get("ProductName")) or sku,
                category=_clean_str(r.get("ProductCategory")),
                unit_price_usd=_clean_float(r.get("UnitSellingPriceUSD"), 2),
                target_daily_production=_clean_int(r.get("TargetDailyProduction")),
                lifecycle_status=_clean_str(r.get("LifecycleStatus")),
            )
            prod_loc = _clean_str(r.get("ProductionLocation"))
            if prod_loc:
                graph.add_edge(
                    GraphEdge(
                        source=prod_loc,
                        target=sku,
                        relationship="PRODUCES",
                        weight=1.0,
                        confidence=1.0,
                        source_file="products.csv",
                        metadata={"neo4j_pattern": "(f)<-[:PRODUCED_AT]-(p)"},
                    )
                )

    bom_edges = _read_optional_csv(base_dir / "bom_edges.csv")
    if bom_edges is not None:
        for _, r in bom_edges.iterrows():
            sku = _clean_str(r.get("SKU"))
            part = _clean_str(r.get("PartNumber"))
            if not sku or not part:
                continue
            if part not in graph.nodes:
                graph.add_node(part, "component", part)
            weight = _clean_float(r.get("Weight"), 3) or 0.5
            graph.add_edge(
                GraphEdge(
                    source=part,
                    target=sku,
                    relationship="USED_IN",
                    weight=weight,
                    confidence=1.0,
                    source_file="bom_edges.csv",
                    metadata={"neo4j_pattern": "(c)-[:USED_IN]->(p)"},
                )
            )

    shipments = _read_optional_csv(base_dir / "shipments.csv")
    if shipments is not None:
        for _, r in shipments.iterrows():
            sh_id = _clean_str(r.get("ShipmentID"))
            if not sh_id:
                continue
            sh_status = _clean_str(r.get("ShipmentStatus")) or "In Transit"
            status_factor = SHIPMENT_STATUS_FACTOR.get(sh_status, 0.75)
            graph.add_node(
                sh_id,
                "shipment",
                sh_id,
                transport_mode=_clean_str(r.get("TransportMode")),
                status=sh_status,
                quantity=_clean_int(r.get("Quantity")),
                dispatch_date=_clean_str(r.get("DispatchDate")),
                eta=_clean_str(r.get("ETA")),
            )
            orig = _clean_str(r.get("OriginFacilityID"))
            dest = _clean_str(r.get("DestinationFacilityID"))
            part = _clean_str(r.get("PartNumber"))
            if orig:
                graph.add_edge(
                    GraphEdge(
                        source=orig,
                        target=sh_id,
                        relationship="ORIGIN_OF",
                        weight=round(0.85 * status_factor, 3),
                        confidence=0.95,
                        source_file="shipments.csv",
                        metadata={"neo4j_pattern": "(f)<-[:ORIGINATES_AT]-(sh)", "shipment_status": sh_status},
                    )
                )
            if part:
                if part not in graph.nodes:
                    graph.add_node(part, "component", part)
                graph.add_edge(
                    GraphEdge(
                        source=sh_id,
                        target=part,
                        relationship="CARRIES",
                        weight=0.90,
                        confidence=1.0,
                        source_file="shipments.csv",
                        metadata={"quantity": _clean_int(r.get("Quantity")), "neo4j_pattern": "(sh)-[:CARRIES]->(c)"},
                    )
                )
            if dest:
                graph.add_edge(
                    GraphEdge(
                        source=sh_id,
                        target=dest,
                        relationship="DELIVERS_TO",
                        weight=round(0.80 * status_factor, 3),
                        confidence=0.95,
                        source_file="shipments.csv",
                        metadata={"neo4j_pattern": "(sh)-[:DELIVERS_TO]->(f)", "shipment_status": sh_status},
                    )
                )

    orders = _read_optional_csv(base_dir / "orders.csv")
    if orders is not None:
        for _, r in orders.iterrows():
            ord_id = _clean_str(r.get("OrderID"))
            if not ord_id:
                continue
            ord_status = _clean_str(r.get("OrderStatus")) or "Open"
            status_factor = ORDER_STATUS_FACTOR.get(ord_status, 0.8)
            qty = _clean_int(r.get("Quantity"))
            graph.add_node(
                ord_id,
                "order",
                ord_id,
                sku=_clean_str(r.get("SKU")),
                quantity=qty,
                priority=_clean_str(r.get("Priority")),
                status=ord_status,
                order_date=_clean_str(r.get("OrderDate")),
                required_date=_clean_str(r.get("RequiredDate")),
                customer_segment=_clean_str(r.get("CustomerSegment")),
            )
            sku = _clean_str(r.get("SKU"))
            if sku:
                graph.add_edge(
                    GraphEdge(
                        source=sku,
                        target=ord_id,
                        relationship="FULFILLS",
                        weight=round(1.0 * status_factor, 3),
                        confidence=1.0,
                        source_file="orders.csv",
                        metadata={"neo4j_pattern": "(p)<-[:FOR_PRODUCT]-(o)", "order_status": ord_status},
                    )
                )
            dest = _clean_str(r.get("DestinationFacilityID"))
            if dest:
                graph.add_edge(
                    GraphEdge(
                        source=dest,
                        target=ord_id,
                        relationship="RECEIVES_ORDER",
                        weight=round(0.70 * status_factor, 3),
                        confidence=0.90,
                        source_file="orders.csv",
                        metadata={"neo4j_pattern": "(f)<-[:DELIVER_TO]-(o)", "order_status": ord_status},
                    )
                )
            seg = _clean_str(r.get("CustomerSegment"))
            if seg:
                cust_id = f"CUST-{seg}"
                if cust_id not in graph.nodes:
                    graph.add_node(cust_id, "customer", seg, segment=seg)
                graph.add_edge(
                    GraphEdge(
                        source=ord_id,
                        target=cust_id,
                        relationship="PLACED_BY",
                        weight=0.85,
                        confidence=1.0,
                        source_file="orders.csv",
                        metadata={"neo4j_pattern": "(o)-[:PLACED_BY]->(cu)"},
                    )
                )

    events = load_historical_events(base_dir)
    for _, r in events.iterrows():
        evt_id = _clean_str(r.get("EventID"))
        if not evt_id:
            continue
        conf = _clean_float(r.get("Confidence"), 3)
        fac_id = _clean_str(r.get("LocationFacilityID"))
        dur = _clean_int(r.get("DurationEstimateDays"))
        graph.add_node(
            evt_id,
            "event",
            f"{_clean_str(r.get('EventType')) or 'Event'} ({_clean_str(r.get('City')) or fac_id or 'Unknown'})",
            **_event_row_to_dict(r),
        )
        if fac_id:
            graph.add_edge(
                GraphEdge(
                    source=evt_id,
                    target=fac_id,
                    relationship="OCCURS_AT",
                    weight=1.0,
                    confidence=1.0,  # Event confidence is already applied at root_confidence
                    source_file="events.csv",
                    metadata={
                        "duration_days": dur,
                        "event_confidence": conf,
                        "neo4j_pattern": "(e)-[:OCCURS_AT]->(f)",
                    },
                )
            )

    return graph


def _estimate_delay_range(duration_days: int | None, impact_score: float, hops: int) -> dict[str, int] | None:
    """Rule-based baseline delay range (days) — replaces placeholder before ML Phase 8."""
    if duration_days is None or duration_days <= 0:
        return None
    low = max(1, round(duration_days * impact_score * 0.6))
    high = max(low + 1, round(duration_days * min(1.25, impact_score + 0.1 * hops)))
    return {"min_days": int(low), "max_days": int(high)}


def propagate_event_impact(
    event_id: str,
    *,
    max_depth: int = 4,
    decay_factor: float = 0.85,
    min_impact: float = 0.05,
    limit: int = 200,
    graph: SupplyNetworkGraph | None = None,
    base_dir: Path = BASE_DIR,
) -> dict[str, Any] | None:
    """Trace downstream impact of a single historical event with attenuated scoring.

    Score formula per hop:
        next_impact = current_impact * edge.weight * decay_factor
        next_confidence = current_confidence * edge.confidence

    Returns None if `event_id` does not exist.
    """
    g = graph if graph is not None else build_propagation_graph(base_dir)
    event_node = g.nodes.get(event_id)
    if event_node is None or event_node.get("type") != "event":
        return None

    severity = event_node.get("severity") or "Medium"
    duration_days = event_node.get("duration_estimate_days")
    base_conf = event_node.get("confidence")
    root_confidence = float(base_conf) if base_conf is not None else 0.7
    root_impact = round(SEVERITY_WEIGHTS.get(severity, 0.5) * _duration_factor(duration_days), 3)

    # Best-score Dijkstra-like tracking using BFS relaxation bounded by max_depth.
    best: dict[str, tuple[float, float, int, list[GraphEdge]]] = {}
    queue: deque[tuple[str, float, float, int, list[GraphEdge]]] = deque(
        [(event_id, root_impact, root_confidence, 0, [])]
    )

    while queue:
        current, impact, conf, depth, path = queue.popleft()
        if depth >= max_depth:
            continue
        for edge in g.outgoing.get(current, []):
            if edge.weight <= 0:
                continue
            next_depth = depth + 1
            next_impact = round(impact * edge.weight * (decay_factor if next_depth > 1 else 1.0), 4)
            next_conf = round(conf * edge.confidence, 4)
            if next_impact < min_impact:
                continue
            prev = best.get(edge.target)
            if prev is not None and prev[0] >= next_impact:
                continue
            new_path = [*path, edge]
            best[edge.target] = (next_impact, next_conf, next_depth, new_path)
            queue.append((edge.target, next_impact, next_conf, next_depth, new_path))

    ranked = sorted(best.items(), key=lambda kv: (-kv[1][0], kv[1][2], kv[0]))[:limit]

    affected_entities: list[dict[str, Any]] = []
    by_type: Counter[str] = Counter()
    exposed_orders_qty = 0
    exposed_revenue_usd = 0.0

    for node_id, (impact, conf, hops, path_edges) in ranked:
        node = g.nodes[node_id]
        by_type[node["type"]] += 1
        if node["type"] == "order":
            qty = node.get("quantity") or 0
            exposed_orders_qty += qty
            prod = g.nodes.get(node.get("sku") or "")
            if prod and prod.get("unit_price_usd"):
                exposed_revenue_usd += qty * float(prod["unit_price_usd"])

        explanation_parts = [event_id]
        for edge in path_edges:
            explanation_parts.append(f"--[{edge.relationship} w={edge.weight}]--> {edge.target}")

        affected_entities.append(
            {
                "entity": node,
                "exposure_type": "direct" if hops == 1 else "indirect",
                "hops": hops,
                "impact_score": round(impact, 3),
                "exposure_level": _exposure_tier(impact),
                "confidence": round(conf, 3),
                "confidence_level": _confidence_tier(conf),
                "estimated_delay_range": _estimate_delay_range(duration_days, impact, hops),
                "path": [e.to_dict() for e in path_edges],
                "path_explanation": " ".join(explanation_parts),
                "basis": "model_derived_rule_baseline",
            }
        )

    return {
        "event": event_node,
        "engine": "csv_rule_baseline_v1",
        "parameters": {
            "max_depth": max_depth,
            "decay_factor": decay_factor,
            "min_impact": min_impact,
            "root_impact": root_impact,
            "root_confidence": root_confidence,
        },
        "summary": {
            "total_affected": len(affected_entities),
            "direct_count": sum(1 for item in affected_entities if item["exposure_type"] == "direct"),
            "indirect_count": sum(1 for item in affected_entities if item["exposure_type"] == "indirect"),
            "affected_by_type": dict(sorted(by_type.items())),
            "exposed_order_units": int(exposed_orders_qty),
            "estimated_order_value_usd": round(exposed_revenue_usd, 2),
        },
        "assumptions": [
            "Observed graph links come from root CSV exports aligned with load_graph.cypher.",
            "Impact scores use deterministic hop attenuation (no inventory buffers or alternate-supplier mitigation yet).",
            "Delivered/cancelled shipments and orders receive reduced or zero active exposure weights.",
            "Propagation values are model-derived baseline estimates, distinct from observed event records.",
        ],
        "affected_entities": affected_entities,
    }


def propagate_historical_disruptions(
    *,
    event_type: str | None = None,
    severity: str | None = None,
    status: str | None = None,
    facility_id: str | None = None,
    date_from: date | None = None,
    date_to: date | None = None,
    max_depth: int = 4,
    decay_factor: float = 0.85,
    min_impact: float = 0.05,
    per_event_limit: int = 50,
    max_events: int = 150,
    include_entities: bool = False,
    base_dir: Path = BASE_DIR,
) -> dict[str, Any]:
    """Run baseline downstream propagation across a filtered set of historical events."""
    events_df = _filter_events(
        load_historical_events(base_dir),
        event_type=event_type,
        severity=severity,
        status=status,
        facility_id=facility_id,
        date_from=date_from,
        date_to=date_to,
    ).sort_values("EventTimestamp", ascending=True, na_position="last")

    graph = build_propagation_graph(base_dir)
    selected = events_df.head(max_events)

    results: list[dict[str, Any]] = []
    aggregate_by_type: Counter[str] = Counter()
    analysed = 0
    skipped = 0

    for _, row in selected.iterrows():
        event_id = _clean_str(row.get("EventID"))
        if not event_id:
            continue
        fac_id = _clean_str(row.get("LocationFacilityID"))
        if not fac_id or fac_id not in graph.nodes:
            skipped += 1
            results.append(
                {
                    "event_id": event_id,
                    "event_type": _clean_str(row.get("EventType")),
                    "status": "skipped",
                    "reason": "Missing or unknown LocationFacilityID",
                    "total_affected": 0,
                }
            )
            continue

        outcome = propagate_event_impact(
            event_id,
            max_depth=max_depth,
            decay_factor=decay_factor,
            min_impact=min_impact,
            limit=per_event_limit,
            graph=graph,
        )
        if outcome is None:
            skipped += 1
            continue

        analysed += 1
        for k, v in outcome["summary"]["affected_by_type"].items():
            aggregate_by_type[k] += v

        entry: dict[str, Any] = {
            "event_id": event_id,
            "event_type": outcome["event"].get("event_type"),
            "event_timestamp": outcome["event"].get("event_timestamp"),
            "facility_id": fac_id,
            "severity": outcome["event"].get("severity"),
            "duration_estimate_days": outcome["event"].get("duration_estimate_days"),
            "confidence": outcome["event"].get("confidence"),
            "status": "analysed",
            **outcome["summary"],
        }
        if include_entities:
            entry["affected_entities"] = outcome["affected_entities"]
        results.append(entry)

    return {
        "engine": "csv_rule_baseline_v1",
        "total_matching_events": int(len(events_df)),
        "analysed_events": analysed,
        "skipped_events": skipped,
        "parameters": {
            "max_depth": max_depth,
            "decay_factor": decay_factor,
            "min_impact": min_impact,
            "per_event_limit": per_event_limit,
        },
        "affected_entities_by_type": dict(sorted(aggregate_by_type.items())),
        "events": results,
    }


if __name__ == "__main__":
    summary = analyze_historical_events()
    print("\nHISTORICAL DISRUPTION ANALYSIS")
    print("=" * 40)
    for key, value in summary.items():
        print(f"{key}: {value}")

    print("\nDISRUPTION PATTERN ANALYSIS")
    print("=" * 40)
    print(analyze_disruption_patterns().to_string())

    sample = propagate_event_impact("EVT00001", max_depth=4, limit=10)
    if sample:
        print("\nSAMPLE DOWNSTREAM PROPAGATION (EVT00001)")
        print("=" * 40)
        print(sample["summary"])
        for item in sample["affected_entities"][:5]:
            print(
                f"  hop={item['hops']} score={item['impact_score']} "
                f"conf={item['confidence']} {item['path_explanation']}"
            )
