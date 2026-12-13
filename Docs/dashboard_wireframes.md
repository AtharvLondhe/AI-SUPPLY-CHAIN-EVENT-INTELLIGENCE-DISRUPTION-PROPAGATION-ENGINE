# Dashboard Wireframes & Navigation Architecture

Owner: Atharv Londhe  
Target Milestone: Phase 4 (10 Dec 2026) — Aligned with PRD Section 11 (Dashboard & User Experience)

## Layout Shell

```text
+----------------------------------------------------------------------------------+
| [Supply Chain Event Intelligence]              API Status: Connected   [Sync DB] |
+---------------------+------------------------------------------------------------+
| NAVIGATION          | MAIN WORKSPACE                                             |
|                     |                                                            |
| - Overview          |  Page Header + Action Controls                             |
| - Events            |  KPI Cards / Filters                                       |
| - Entities          |  Data Table / Resolver / Interactive Dependency Graph      |
| - Graph & Paths     |  Evidence & Path Explanation Panel                         |
| - Scenarios (Soon)  |                                                            |
+---------------------+------------------------------------------------------------+
```

## Main Pages

### 1. Global Supply-Chain Overview (`/`)
- **KPI Strip:** Total Suppliers, Facilities, Products, Orders, Shipments, Active Events, High-Risk Suppliers, Canonical Entities.
- **Event Severity Breakdown:** Bar breakdown (`Critical`, `High`, `Medium`, `Low`).
- **Active External Events Feed:** Quick list of latest non-closed events with direct links to inspect graph downstream exposure.
- **Quick NLP Event Test:** Paste an unstructured disruption alert, preview extracted `event_type`, `city`, `severity`, `duration_estimate_days`, and optionally save it.

### 2. Event Intelligence (`/events`)
- **Filter Bar:** Search text (`q`), Severity (`Critical`/`High`/`Medium`/`Low`), Status (`Detected`/`Validated`/`Monitoring`/`Closed`), Sort (`newest`/`oldest`).
- **Event Table & Detail Panel:** Select any event to view raw text, source credibility, timestamp, linked facility, and a one-click jump to Graph Explorer.
- **Ingest from Text Modal/Drawer:** Uses `POST /events/extract` and `POST /events/from-text`.

### 3. Entity Resolution & Network Directory (`/entities`)
- **Tabs:** Canonical Entities | Suppliers | Facilities | Products.
- **Name Resolver Tool:** Input a noisy supplier/facility name (e.g., `"Vertex Electronics Inc"` + optional city/type) -> calls `POST /entities/resolve` -> displays canonical match, confidence badge (`High`/`Medium`/`Low`), match method, and evidence trail.
- **Alias Manager:** Register new aliases via `POST /entities/aliases` and trigger `POST /entities/sync`.

### 4. Supply-Chain Graph & Dependency Paths (`/graph`)
- **Graph Summary Strip:** Total nodes & edges across suppliers, facilities, components, products, orders, and events.
- **Entity Inspector:** Enter or click an entity ID (e.g., `EVT00001`, `FAC0001`, `SUP0001`, `SKU-00001`) to view direct incoming/outgoing neighbors and multi-hop downstream exposure.
- **Dependency Path Finder:** Select `source_id` and `target_id` -> calls `GET /graph/path` -> renders step-by-step visual nodes, relationship edges (`DISRUPTS`, `DISPATCHES`, `USED_IN`, `FULFILLS`), and human-readable path explanation.

### 5. What-If Scenario Workspace (`/scenarios`)
- **Status:** UI wireframe ready for Phase 7–9 integration (Propagation Engine + Scenario Comparison).
- **Planned Controls:** Event selector, duration/severity overrides, alternative supplier toggle, baseline vs scenario comparison table.
