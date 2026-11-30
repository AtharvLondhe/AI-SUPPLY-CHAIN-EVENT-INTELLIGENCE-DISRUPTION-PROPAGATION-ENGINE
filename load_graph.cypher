// ===== Run each block separately in Neo4j Browser (blocks end with ;) =====
// STEP 0: wipe (optional, only if re-running)
// MATCH (n) DETACH DELETE n;

// STEP 1: constraints (unique IDs + speed)
CREATE CONSTRAINT supplier_id IF NOT EXISTS FOR (n:Supplier) REQUIRE n.supplier_id IS UNIQUE;
CREATE CONSTRAINT facility_id IF NOT EXISTS FOR (n:Facility) REQUIRE n.facility_id IS UNIQUE;
CREATE CONSTRAINT component_pn IF NOT EXISTS FOR (n:Component) REQUIRE n.part_number IS UNIQUE;
CREATE CONSTRAINT product_sku IF NOT EXISTS FOR (n:Product) REQUIRE n.sku IS UNIQUE;
CREATE CONSTRAINT order_id IF NOT EXISTS FOR (n:Order) REQUIRE n.order_id IS UNIQUE;
CREATE CONSTRAINT shipment_id IF NOT EXISTS FOR (n:Shipment) REQUIRE n.shipment_id IS UNIQUE;
CREATE CONSTRAINT event_id IF NOT EXISTS FOR (n:Event) REQUIRE n.event_id IS UNIQUE;
CREATE CONSTRAINT segment_name IF NOT EXISTS FOR (n:Customer) REQUIRE n.segment IS UNIQUE;

// STEP 2: nodes
LOAD CSV WITH HEADERS FROM 'file:///suppliers.csv' AS r
MERGE (s:Supplier {supplier_id: r.SupplierID})
SET s.name=r.SupplierName, s.city=r.City, s.country=r.Country, s.capabilities=r.Capabilities,
    s.tier=r.SupplierTier, s.lead_time_days=toInteger(r.LeadTimeDays), s.risk_rating=r.RiskRating,
    s.certification=r.Certification, s.active_status=r.ActiveStatus;

LOAD CSV WITH HEADERS FROM 'file:///facilities.csv' AS r
MERGE (f:Facility {facility_id: r.FacilityID})
SET f.name=r.FacilityName, f.facility_type=r.FacilityType, f.city=r.City, f.country=r.Country,
    f.capacity_per_day=toInteger(r.CapacityUnitsPerDay), f.storage_capacity=toInteger(r.StorageCapacityUnits),
    f.operational_status=r.OperationalStatus, f.latitude=toFloat(r.Latitude), f.longitude=toFloat(r.Longitude);

LOAD CSV WITH HEADERS FROM 'file:///components.csv' AS r
MERGE (c:Component {part_number: r.PartNumber})
SET c.in_bom=(r.InBOM='true'), c.has_known_supplier=(r.HasSupplier='true');

LOAD CSV WITH HEADERS FROM 'file:///products.csv' AS r
MERGE (p:Product {sku: r.SKU})
SET p.name=r.ProductName, p.category=r.ProductCategory, p.model_year=toInteger(r.ModelYear),
    p.unit_price_usd=toFloat(r.UnitSellingPriceUSD), p.target_daily_production=toInteger(r.TargetDailyProduction),
    p.lifecycle_status=r.LifecycleStatus;

LOAD CSV WITH HEADERS FROM 'file:///orders.csv' AS r
MERGE (o:Order {order_id: r.OrderID})
SET o.quantity=toInteger(r.Quantity), o.order_date=date(r.OrderDate), o.required_date=date(r.RequiredDate),
    o.priority=r.Priority, o.status=r.OrderStatus;

LOAD CSV WITH HEADERS FROM 'file:///orders.csv' AS r
MERGE (:Customer {segment: r.CustomerSegment});

LOAD CSV WITH HEADERS FROM 'file:///shipments.csv' AS r
MERGE (s:Shipment {shipment_id: r.ShipmentID})
SET s.transport_mode=r.TransportMode, s.dispatch_date=date(r.DispatchDate), s.eta=date(r.ETA),
    s.status=r.ShipmentStatus, s.quantity=toInteger(r.Quantity), s.freight_cost_usd=toFloat(r.FreightCostUSD);

LOAD CSV WITH HEADERS FROM 'file:///events.csv' AS r
MERGE (e:Event {event_id: r.EventID})
SET e.event_type=r.EventType, e.timestamp=datetime(r.EventTimestamp), e.severity=r.Severity,
    e.source=r.Source, e.source_credibility=r.SourceCredibility, e.raw_text=r.RawEventText,
    e.status=r.EventStatus, e.duration_days=toInteger(r.DurationEstimateDays);

// STEP 3: relationships (the dependency chain)
// Supplier -> Component  (weight = supplier's share of that part's shipped qty)
LOAD CSV WITH HEADERS FROM 'file:///supplier_part_edges.csv' AS r
MATCH (s:Supplier {supplier_id:r.SupplierID}), (c:Component {part_number:r.PartNumber})
MERGE (s)-[x:SUPPLIES]->(c)
SET x.weight=toFloat(r.Weight), x.confidence=toFloat(r.Confidence), x.shipment_count=toInteger(r.ShipmentCount),
    x.total_qty=toInteger(r.TotalQty), x.valid_from=date(r.FirstDispatch), x.valid_to=null,
    x.source='shipments.csv', x.basis='observed';

// Component -> Product (BOM; weight = equal share of the product's parts)
LOAD CSV WITH HEADERS FROM 'file:///bom_edges.csv' AS r
MATCH (c:Component {part_number:r.PartNumber}), (p:Product {sku:r.SKU})
MERGE (c)-[x:USED_IN]->(p)
SET x.weight=toFloat(r.Weight), x.confidence=1.0, x.valid_from=null, x.valid_to=null,
    x.source='products.BOM_PartNumbers', x.basis='observed';

// Product -> Facility (production location)
LOAD CSV WITH HEADERS FROM 'file:///products.csv' AS r
MATCH (p:Product {sku:r.SKU}), (f:Facility {facility_id:r.ProductionLocation})
MERGE (p)-[x:PRODUCED_AT]->(f)
SET x.weight=1.0, x.confidence=1.0, x.source='products.ProductionLocation', x.basis='observed';

// Order -> Product, Order -> Customer, Order -> Facility
LOAD CSV WITH HEADERS FROM 'file:///orders.csv' AS r
MATCH (o:Order {order_id:r.OrderID}), (p:Product {sku:r.SKU}), (c:Customer {segment:r.CustomerSegment}), (f:Facility {facility_id:r.DestinationFacilityID})
MERGE (o)-[a:FOR_PRODUCT]->(p) SET a.weight=1.0, a.confidence=1.0, a.basis='observed'
MERGE (o)-[b:PLACED_BY]->(c)   SET b.weight=1.0, b.confidence=1.0, b.basis='observed'
MERGE (o)-[d:DELIVER_TO]->(f)  SET d.weight=1.0, d.confidence=1.0, d.basis='observed';

// Shipment links
LOAD CSV WITH HEADERS FROM 'file:///shipments.csv' AS r
MATCH (sh:Shipment {shipment_id:r.ShipmentID}), (s:Supplier {supplier_id:r.SupplierID}),
      (o:Facility {facility_id:r.OriginFacilityID}), (d:Facility {facility_id:r.DestinationFacilityID})
MERGE (s)-[:DISPATCHED]->(sh)
MERGE (sh)-[:ORIGINATES_AT]->(o)
MERGE (sh)-[:DELIVERS_TO]->(d);
LOAD CSV WITH HEADERS FROM 'file:///shipments.csv' AS r
MATCH (sh:Shipment {shipment_id:r.ShipmentID}), (c:Component {part_number:r.PartNumber})
MERGE (sh)-[x:CARRIES]->(c) SET x.quantity=toInteger(r.Quantity);

// Event -> Facility (confidence from source credibility)
LOAD CSV WITH HEADERS FROM 'file:///events.csv' AS r
MATCH (e:Event {event_id:r.EventID}), (f:Facility {facility_id:r.LocationFacilityID})
MERGE (e)-[x:OCCURS_AT]->(f)
SET x.confidence=toFloat(r.Confidence), x.valid_from=datetime(r.EventTimestamp),
    x.valid_to=datetime(r.EventTimestamp)+duration({days: toInteger(r.DurationEstimateDays)}),
    x.source='events.csv', x.basis='observed';

// STEP 4: checks
MATCH (n) RETURN labels(n)[0] AS label, count(*) AS n ORDER BY n DESC;
MATCH ()-[r]->() RETURN type(r) AS rel, count(*) AS n ORDER BY n DESC;

// STEP 5: demo query - full chain Supplier -> Component -> Product -> Order -> Customer
MATCH path=(s:Supplier)-[:SUPPLIES]->(:Component)-[:USED_IN]->(:Product)<-[:FOR_PRODUCT]-(:Order)-[:PLACED_BY]->(:Customer)
RETURN path LIMIT 25;

// STEP 6: demo query - downstream impact of one event's facility
MATCH (e:Event {event_id:'EVT00001'})-[:OCCURS_AT]->(f:Facility)
OPTIONAL MATCH (f)<-[:PRODUCED_AT]-(p:Product)<-[:FOR_PRODUCT]-(o:Order)
RETURN e.event_type, f.name, collect(DISTINCT p.sku) AS products_at_facility, count(DISTINCT o) AS orders_exposed;
