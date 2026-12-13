from collections import defaultdict, deque
from dataclasses import dataclass, field

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models import Event, Facility, Order, Product, ProductPart, Shipment, Supplier


@dataclass
class GraphEdge:
    source: str
    target: str
    relationship: str
    weight: float = 1.0
    confidence: float = 1.0
    metadata: dict = field(default_factory=dict)

    def to_dict(self) -> dict:
        return {
            "source": self.source,
            "target": self.target,
            "relationship": self.relationship,
            "weight": round(self.weight, 3),
            "confidence": round(self.confidence, 3),
            "metadata": self.metadata,
        }


class SupplyChainGraph:
    """In-memory multi-tier supply-chain graph built from relational database tables."""

    def __init__(self):
        self.nodes: dict[str, dict] = {}
        self.outgoing: dict[str, list[GraphEdge]] = defaultdict(list)
        self.incoming: dict[str, list[GraphEdge]] = defaultdict(list)
        self.edges: list[GraphEdge] = []

    def add_node(self, node_id: str, node_type: str, label: str, **attrs) -> None:
        self.nodes[node_id] = {
            "id": node_id,
            "type": node_type,
            "label": label,
            **attrs,
        }

    def add_edge(self, edge: GraphEdge) -> None:
        if edge.source not in self.nodes or edge.target not in self.nodes:
            return
        self.edges.append(edge)
        self.outgoing[edge.source].append(edge)
        self.incoming[edge.target].append(edge)


def build_graph(db: Session) -> SupplyChainGraph:
    """Construct the directed multi-tier dependency graph from current database rows."""
    g = SupplyChainGraph()

    for sup in db.scalars(select(Supplier)).all():
        g.add_node(
            sup.supplier_id,
            "supplier",
            sup.supplier_name,
            city=sup.city,
            country=sup.country,
            tier=sup.supplier_tier,
            risk_rating=sup.risk_rating,
            lead_time_days=sup.lead_time_days,
        )

    for fac in db.scalars(select(Facility)).all():
        g.add_node(
            fac.facility_id,
            "facility",
            fac.facility_name,
            facility_type=fac.facility_type,
            city=fac.city,
            country=fac.country,
            operational_status=fac.operational_status,
        )

    for prod in db.scalars(select(Product)).all():
        g.add_node(
            prod.sku,
            "product",
            prod.product_name,
            category=prod.product_category,
            lifecycle_status=prod.lifecycle_status,
            production_location=prod.production_location,
        )
        if prod.production_location:
            g.add_edge(
                GraphEdge(
                    source=prod.production_location,
                    target=prod.sku,
                    relationship="PRODUCES",
                    weight=1.0,
                    confidence=1.0,
                    metadata={"source": "products.production_location"},
                )
            )

    bom_rows = db.scalars(select(ProductPart)).all()
    for part_num in sorted({r.part_number for r in bom_rows}):
        g.add_node(part_num, "component", part_num)

    for row in bom_rows:
        g.add_edge(
            GraphEdge(
                source=row.part_number,
                target=row.sku,
                relationship="USED_IN",
                weight=0.9,
                confidence=1.0,
                metadata={"source": "product_parts"},
            )
        )

    shipments = db.scalars(select(Shipment)).all()
    for part_num in sorted({s.part_number for s in shipments}):
        if part_num not in g.nodes:
            g.add_node(part_num, "component", part_num)

    sup_part_stats: dict[tuple[str, str], dict] = {}
    fac_part_stats: dict[tuple[str, str], dict] = {}
    lane_stats: dict[tuple[str, str], dict] = {}

    for shp in shipments:
        sp_key = (shp.supplier_id, shp.part_number)
        sp_entry = sup_part_stats.setdefault(sp_key, {"shipments": 0, "quantity": 0})
        sp_entry["shipments"] += 1
        sp_entry["quantity"] += shp.quantity or 0

        if shp.origin_facility_id:
            fp_key = (shp.origin_facility_id, shp.part_number)
            fp_entry = fac_part_stats.setdefault(fp_key, {"shipments": 0, "quantity": 0})
            fp_entry["shipments"] += 1
            fp_entry["quantity"] += shp.quantity or 0

        if shp.origin_facility_id and shp.destination_facility_id:
            lane_key = (shp.origin_facility_id, shp.destination_facility_id)
            lane_entry = lane_stats.setdefault(lane_key, {"shipments": 0, "quantity": 0, "modes": set()})
            lane_entry["shipments"] += 1
            lane_entry["quantity"] += shp.quantity or 0
            if shp.transport_mode:
                lane_entry["modes"].add(shp.transport_mode)

    for (sup_id, part_num), stats in sup_part_stats.items():
        g.add_edge(
            GraphEdge(
                source=sup_id,
                target=part_num,
                relationship="SUPPLIES",
                weight=min(1.0, 0.5 + 0.1 * stats["shipments"]),
                confidence=1.0,
                metadata=stats,
            )
        )

    for (fac_id, part_num), stats in fac_part_stats.items():
        g.add_edge(
            GraphEdge(
                source=fac_id,
                target=part_num,
                relationship="DISPATCHES",
                weight=min(1.0, 0.4 + 0.1 * stats["shipments"]),
                confidence=0.95,
                metadata=stats,
            )
        )

    for (orig_id, dest_id), stats in lane_stats.items():
        g.add_edge(
            GraphEdge(
                source=orig_id,
                target=dest_id,
                relationship="SHIPS_TO",
                weight=min(1.0, 0.4 + 0.1 * stats["shipments"]),
                confidence=1.0,
                metadata={
                    "shipments": stats["shipments"],
                    "quantity": stats["quantity"],
                    "transport_modes": sorted(stats["modes"]),
                },
            )
        )

    for order in db.scalars(select(Order)).all():
        g.add_node(
            order.order_id,
            "order",
            f"Order {order.order_id} ({order.sku})",
            sku=order.sku,
            quantity=order.quantity,
            priority=order.priority,
            order_status=order.order_status,
            customer_segment=order.customer_segment,
        )
        g.add_edge(
            GraphEdge(
                source=order.sku,
                target=order.order_id,
                relationship="FULFILLS",
                weight=1.0,
                confidence=1.0,
                metadata={"quantity": order.quantity, "priority": order.priority},
            )
        )
        if order.destination_facility_id:
            g.add_edge(
                GraphEdge(
                    source=order.destination_facility_id,
                    target=order.order_id,
                    relationship="RECEIVES_ORDER",
                    weight=0.8,
                    confidence=1.0,
                    metadata={"source": "orders.destination_facility_id"},
                )
            )

    for evt in db.scalars(select(Event)).all():
        g.add_node(
            evt.event_id,
            "event",
            f"{evt.event_type} ({evt.city or evt.location_facility_id or 'Unknown'})",
            event_type=evt.event_type,
            severity=evt.severity,
            city=evt.city,
            country=evt.country,
            event_status=evt.event_status,
            duration_estimate_days=evt.duration_estimate_days,
        )
        if evt.location_facility_id:
            g.add_edge(
                GraphEdge(
                    source=evt.event_id,
                    target=evt.location_facility_id,
                    relationship="DISRUPTS",
                    weight=1.0,
                    confidence=0.95,
                    metadata={"severity": evt.severity, "duration_days": evt.duration_estimate_days},
                )
            )

    return g


def graph_summary(g: SupplyChainGraph) -> dict:
    node_counts: dict[str, int] = defaultdict(int)
    for node in g.nodes.values():
        node_counts[node["type"]] += 1

    edge_counts: dict[str, int] = defaultdict(int)
    for edge in g.edges:
        edge_counts[edge.relationship] += 1

    return {
        "total_nodes": len(g.nodes),
        "total_edges": len(g.edges),
        "nodes_by_type": dict(sorted(node_counts.items())),
        "edges_by_relationship": dict(sorted(edge_counts.items())),
    }


def get_neighbors(g: SupplyChainGraph, entity_id: str) -> dict | None:
    node = g.nodes.get(entity_id)
    if node is None:
        return None
    incoming = [
        {"node": g.nodes[e.source], "edge": e.to_dict()}
        for e in g.incoming.get(entity_id, [])
    ]
    outgoing = [
        {"node": g.nodes[e.target], "edge": e.to_dict()}
        for e in g.outgoing.get(entity_id, [])
    ]
    return {
        "entity": node,
        "incoming_count": len(incoming),
        "outgoing_count": len(outgoing),
        "incoming": incoming,
        "outgoing": outgoing,
    }


def traverse(g: SupplyChainGraph, entity_id: str, direction: str, max_depth: int = 3, limit: int = 100) -> dict | None:
    """BFS traversal upstream or downstream from entity_id, preserving one shortest path per reached node."""
    start = g.nodes.get(entity_id)
    if start is None:
        return None

    adj = g.outgoing if direction == "downstream" else g.incoming
    visited_depth: dict[str, int] = {entity_id: 0}
    queue: deque[tuple[str, list[GraphEdge]]] = deque([(entity_id, [])])
    reached: list[dict] = []

    while queue and len(reached) < limit:
        current, path_edges = queue.popleft()
        if len(path_edges) >= max_depth:
            continue
        for edge in adj.get(current, []):
            nxt = edge.target if direction == "downstream" else edge.source
            if nxt in visited_depth:
                continue
            new_path = [*path_edges, edge]
            visited_depth[nxt] = len(new_path)
            reached.append(
                {
                    "entity": g.nodes[nxt],
                    "hops": len(new_path),
                    "path": [e.to_dict() for e in new_path],
                }
            )
            queue.append((nxt, new_path))
            if len(reached) >= limit:
                break

    return {
        "root": start,
        "direction": direction,
        "max_depth": max_depth,
        "total_reached": len(reached),
        "entities": reached,
    }


def find_dependency_paths(
    g: SupplyChainGraph,
    source_id: str,
    target_id: str,
    max_depth: int = 6,
    max_paths: int = 5,
) -> dict:
    """Find directed dependency paths between source_id and target_id using BFS."""
    if source_id not in g.nodes or target_id not in g.nodes:
        missing = [nid for nid in (source_id, target_id) if nid not in g.nodes]
        return {"found": False, "missing": missing, "paths": []}

    if source_id == target_id:
        return {
            "found": True,
            "source": g.nodes[source_id],
            "target": g.nodes[target_id],
            "path_count": 1,
            "paths": [
                {
                    "hops": 0,
                    "nodes": [g.nodes[source_id]],
                    "edges": [],
                    "explanation": f"{source_id} is the same entity",
                }
            ],
        }

    found_paths: list[list[GraphEdge]] = []
    queue: deque[tuple[str, list[GraphEdge], set[str]]] = deque([(source_id, [], {source_id})])

    while queue and len(found_paths) < max_paths:
        current, path_edges, seen = queue.popleft()
        if len(path_edges) >= max_depth:
            continue
        for edge in g.outgoing.get(current, []):
            if edge.target in seen:
                continue
            new_edges = [*path_edges, edge]
            if edge.target == target_id:
                found_paths.append(new_edges)
                if len(found_paths) >= max_paths:
                    break
                continue
            queue.append((edge.target, new_edges, seen | {edge.target}))

    formatted = []
    for edge_list in found_paths:
        node_ids = [edge_list[0].source, *[e.target for e in edge_list]]
        nodes = [g.nodes[nid] for nid in node_ids]
        parts = [f"{edge_list[0].source}"]
        for e in edge_list:
            parts.append(f"--[{e.relationship}]--> {e.target}")
        formatted.append(
            {
                "hops": len(edge_list),
                "nodes": nodes,
                "edges": [e.to_dict() for e in edge_list],
                "explanation": " ".join(parts),
            }
        )

    return {
        "found": len(formatted) > 0,
        "source": g.nodes[source_id],
        "target": g.nodes[target_id],
        "path_count": len(formatted),
        "paths": formatted,
    }
