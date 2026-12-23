# Neo4j Downstream Disruption Propagation Plan

**Project:** AI Supply Chain Event Intelligence & Disruption Propagation Engine  
**Scope:** PRD Phases 6–7 (Historical Disruption Reconstruction & Baseline Propagation) — AC-04, AC-05, AC-06, AC-07, AC-08  
**Companion Implementation:** `Propagation/historical_disruption_service.py` & `Backend/app/routers/historical.py`

---

## 1. Objective

Trace how a disruption `Event` propagates downstream through the Neo4j supply-chain graph—identifying **directly** and **indirectly** exposed facilities, shipments, components, products, orders, and customer segments—while preserving:

- The exact **dependency path** (nodes, relationship types, directions)
- **Impact score** (attenuated by edge weight, hop decay, severity, and duration)
- **Confidence score** (propagated from event credibility and edge confidence)
- **Observed vs. model-derived separation** (PRD AC-12)

---

## 2. Schema Audit & Discrepancies to Resolve First

Before querying the live Neo4j database from FastAPI, reconcile the differences between `load_graph.cypher` and `Docs/Neo4j_Graph_Model_Documentation.md`:

| Item | `load_graph.cypher` | `Neo4j_Graph_Model_Documentation.md` | Action Required |
|---|---|---|---|
| Supplier → Shipment | `[:DISPATCHED]` | `[:SENT]` and `[:SUPPLIES]` (duplicate 150 pairs) | Standardize on one relationship (`DISPATCHED` or `SENT`); remove duplicate Supplier→Shipment `SUPPLIES` so `SUPPLIES` means **Supplier → Component** only. |
| Product → Facility | `[:PRODUCED_AT]` | Not listed in docs | Verify whether `PRODUCED_AT` exists in the live Neo4j instance; if missing, load it from `products.csv` (`ProductionLocation`). |
| Customer node | `(:Customer {segment})` + `[:PLACED_BY]` | Unique constraint listed, 0 nodes reported | Load `Customer` nodes & `[:PLACED_BY]` edges if customer-segment impact is required. |
| `SAME_LOCATION` | Not created | `458` edges `(Supplier)-[:SAME_LOCATION]->(Supplier)` | **Exclude from propagation traversals**—it only indicates geographic co-location, not supply dependency. |
| Facility coords | Root `facilities.csv` (unvalidated coords) | Notes approximate coords | Switch `LOAD CSV` to `Processed/facilities_graph_ready.csv` for accurate geospatial overlays. |

---

## 3. Causal Downstream Propagation Model

Neo4j stores **ownership/structural** directions, so several downstream *impact* hops traverse **reverse** structural edges:

```text
(e:Event)
  -[:OCCURS_AT]-> (f:Facility)                 # Hop 1: Direct facility exposure
     <-[:PRODUCED_AT]- (p:Product)             # Hop 2: Products manufactured at facility
        <-[:FOR_PRODUCT]- (o:Order)            # Hop 3: Customer orders for exposed SKU
           -[:PLACED_BY]-> (cu:Customer)       # Hop 4: Customer segment exposed
     <-[:DELIVER_TO]- (o:Order)                # Hop 2: Orders destined for facility
     <-[:ORIGINATES_AT]- (sh:Shipment)         # Hop 2: Outbound shipments from facility
        -[:DELIVERS_TO]-> (f2:Facility)        # Hop 3: Downstream receiving facility
        -[:CARRIES]-> (c:Component)            # Hop 3: Components delayed in transit
           -[:USED_IN]-> (p2:Product)          # Hop 4: Products whose BOM needs component
              <-[:FOR_PRODUCT]- (o2:Order)     # Hop 5: Downstream orders at risk
```

### Non-Causal / Guardrailed Edges (Do NOT Traverse Automatically)
- `SAME_LOCATION` — co-location metadata only (would create false contagion across unrelated suppliers).
- Backward `OCCURS_AT` — avoids jumping from one `Facility` to unrelated historical `Event` nodes.
- Backward `USED_IN` / `SUPPLIES` — unless running a separate **upstream root-cause** query.

---

## 4. Parameterized Cypher Queries

### 4.1 Direct Exposure (Hop 1)
```cypher
MATCH (e:Event {event_id: $event_id})-[occ:OCCURS_AT]->(f:Facility)
RETURN e.event_id AS event_id,
       e.event_type AS event_type,
       e.severity AS severity,
       e.duration_days AS duration_days,
       f.facility_id AS facility_id,
       f.name AS facility_name,
       f.facility_type AS facility_type,
       coalesce(occ.confidence, e.source_credibility_score, 0.7) AS confidence;
```

### 4.2 Production & Direct Order Exposure (Branch A)
```cypher
MATCH path = (e:Event {event_id: $event_id})-[:OCCURS_AT]->(f:Facility)
             <-[:PRODUCED_AT]-(p:Product)<-[:FOR_PRODUCT]-(o:Order)
OPTIONAL MATCH (o)-[:PLACED_BY]->(cu:Customer)
RETURN f.facility_id AS facility_id,
       p.sku AS sku,
       p.name AS product_name,
       o.order_id AS order_id,
       o.quantity AS quantity,
       o.status AS order_status,
       o.priority AS priority,
       cu.segment AS customer_segment,
       [n IN nodes(path) | coalesce(n.event_id, n.facility_id, n.sku, n.order_id)] AS path_ids,
       [r IN relationships(path) | type(r)] AS path_rels;
```

### 4.3 Outbound Shipment → Component → BOM → Product → Order Ripple (Branch B)
Includes a **temporal filter** so historical events only hit shipments whose active window overlaps the disruption:
```cypher
MATCH (e:Event {event_id: $event_id})-[occ:OCCURS_AT]->(f:Facility)
WITH e, occ, f,
     datetime(e.timestamp) AS evt_start,
     datetime(e.timestamp) + duration({days: coalesce(e.duration_days, 7)}) AS evt_end
MATCH (f)<-[:ORIGINATES_AT]-(sh:Shipment)
WHERE sh.status <> 'Cancelled'
  AND (
    sh.dispatch_date IS NULL OR sh.eta IS NULL
    OR (sh.dispatch_date <= date(evt_end) AND sh.eta >= date(evt_start))
  )
OPTIONAL MATCH (sh)-[:DELIVERS_TO]->(dest:Facility)
OPTIONAL MATCH (sh)-[car:CARRIES]->(c:Component)-[u:USED_IN]->(p:Product)
OPTIONAL MATCH (p)<-[:FOR_PRODUCT]-(o:Order)
WHERE o IS NULL OR o.status <> 'Cancelled'
RETURN sh.shipment_id AS shipment_id,
       sh.status AS shipment_status,
       dest.facility_id AS destination_facility_id,
       c.part_number AS component_id,
       u.weight AS bom_weight,
       p.sku AS impacted_sku,
       o.order_id AS impacted_order_id,
       o.quantity AS order_qty;
```

### 4.4 Generalized Multi-Hop Path Query (Inspectable Explainability)
Use APOC (`apoc.path.expandConfig`) or Neo4j 5 Quantified Path Patterns / bounded UNION queries so edge directions stay exact without leaking onto non-causal relationships:
```cypher
// Neo4j 5 bounded causal traversal via typed UNION branches (zero APOC dependency)
MATCH path = (e:Event {event_id: $event_id})-[:OCCURS_AT]->(f:Facility)
RETURN 'direct' AS exposure_type, 1 AS hops,
       labels(f)[0] AS target_type, f.facility_id AS target_id,
       [n IN nodes(path) | coalesce(n.event_id, n.facility_id, n.shipment_id, n.part_number, n.sku, n.order_id, n.segment)] AS path_ids,
       [r IN relationships(path) | type(r)] AS path_rels,
       [r IN relationships(path) | coalesce(r.weight, 1.0)] AS edge_weights,
       [r IN relationships(path) | coalesce(r.confidence, 1.0)] AS edge_confidences
UNION
MATCH path = (e:Event {event_id: $event_id})-[:OCCURS_AT]->(:Facility)<-[:PRODUCED_AT]-(p:Product)
RETURN 'indirect' AS exposure_type, 2 AS hops,
       'Product' AS target_type, p.sku AS target_id,
       [n IN nodes(path) | coalesce(n.event_id, n.facility_id, n.sku)] AS path_ids,
       [r IN relationships(path) | type(r)] AS path_rels,
       [r IN relationships(path) | coalesce(r.weight, 1.0)] AS edge_weights,
       [r IN relationships(path) | coalesce(r.confidence, 1.0)] AS edge_confidences
UNION
MATCH path = (e:Event {event_id: $event_id})-[:OCCURS_AT]->(:Facility)<-[:ORIGINATES_AT]-(sh:Shipment)-[:CARRIES]->(c:Component)-[:USED_IN]->(p:Product)
WHERE sh.status <> 'Cancelled'
RETURN 'indirect' AS exposure_type, 4 AS hops,
       'Product' AS target_type, p.sku AS target_id,
       [n IN nodes(path) | coalesce(n.event_id, n.facility_id, n.shipment_id, n.part_number, n.sku)] AS path_ids,
       [r IN relationships(path) | type(r)] AS path_rels,
       [r IN relationships(path) | coalesce(r.weight, 1.0)] AS edge_weights,
       [r IN relationships(path) | coalesce(r.confidence, 1.0)] AS edge_confidences;
```

### 4.5 Recommended Indexes for Performance
```cypher
CREATE INDEX event_timestamp_idx IF NOT EXISTS FOR (e:Event) ON (e.timestamp);
CREATE INDEX event_severity_idx  IF NOT EXISTS FOR (e:Event) ON (e.severity);
CREATE INDEX shipment_status_idx IF NOT EXISTS FOR (s:Shipment) ON (s.status);
CREATE INDEX order_status_idx    IF NOT EXISTS FOR (o:Order) ON (o.status);
```

---

## 5. Consistent Scoring & Attenuation Formula

Both the **Python CSV baseline** (`Propagation/historical_disruption_service.py`) and the future **Neo4j Cypher/driver service** share the same formula so results are directly comparable:

```text
root_impact      = severity_weight(event.severity) * duration_factor(event.duration_days)
root_confidence  = event.confidence  (fallback: 0.70)

severity_weight  = { Low: 0.25, Medium: 0.50, High: 0.75, Critical: 1.00 }
duration_factor  = min(1.0, 0.35 + (duration_days / 30.0) * 0.65)

At hop k (k >= 1):
  impact_k       = impact_{k-1} * edge.weight * (decay_factor if k > 1 else 1.0)
  confidence_k   = confidence_{k-1} * edge.confidence
```

- When multiple paths reach the same entity, keep the **highest `impact_score` path** as the primary explanation (and optionally store secondary paths for redundancy analysis).
- Add **single-source vs. alternate-supplier adjustment** in Phase 7b by checking in Neo4j:
  ```cypher
  MATCH (c:Component {part_number: $part_number})<-[sup:SUPPLIES]-(s:Supplier)
  WHERE s.active_status = 'Active'
  RETURN count(DISTINCT s) AS supplier_count, max(sup.weight) AS max_share;
  ```
  If `supplier_count == 1`, boost downstream impact (single point of failure); if multiple active suppliers exist, attenuate impact proportionally to `max_share`.

---

## 6. Backend Integration Architecture

1. **Add dependency:** add `neo4j>=5.20` to `Backend/requirements.txt`.
2. **Environment config (`.env` / `Backend/app/config.py`):**
   - `NEO4J_URI=bolt://localhost:7687`
   - `NEO4J_USER=neo4j`
   - `NEO4J_PASSWORD=...`
   - `GRAPH_BACKEND=auto` (`neo4j` | `csv` | `auto`)
3. **Create adapter:** `Backend/app/neo4j_client.py` (singleton `GraphDatabase.driver`, health check `GET /health/neo4j`, clean shutdown on FastAPI lifespan).
4. **Repository interface:** define `propagate_event(event_id, max_depth, decay_factor, min_impact, limit)` with two interchangeable backends:
   - `CsvRulePropagationEngine` (implemented now in `Propagation/historical_disruption_service.py`)
   - `Neo4jPropagationEngine` (runs Section 4 Cypher queries, normalizes rows into the **exact same JSON response contract**)
5. **Graceful fallback:** in `auto` mode, use Neo4j when reachable and fall back to the CSV baseline with `"engine": "csv_rule_baseline_v1"` so API callers always know which backend produced the answer (AC-11 traceability).

---

## 7. Validation & Phased Rollout

1. **Schema parity check:** Run discrepancy queries from Section 2 against the live Neo4j instance; verify counts match `load_graph.cypher`.
2. **Parity test:** Compare `/historical/events/EVT00001/propagate` output between `csv_rule_baseline_v1` and `neo4j_rule_baseline_v1` (same reached entities, hop counts, and scores within `1e-3`).
3. **Temporal overlap calibration:** Compare hit counts with and without the shipment/order date-overlap filter on all 150 historical events.
4. **Single-source & buffer enrichment:** Layer in `supplier_part_edges.csv` `supplier_count`, lead times, and inventory buffer days.
5. **Evaluation (PRD Section 15):** Create labeled historical disruption test cases and compute affected-entity **precision / recall** and ranking stability.
6. **Frontend hookup:** Add a *Historical Propagation* panel to `EventsPage.jsx` / `GraphPage.jsx` showing `exposure_type`, `impact_score`, `confidence_level`, `estimated_delay_range`, and `path_explanation`.
