--Here I inserted all data from other tables to main tables

use SupplyChainDB;

INSERT INTO Suppliers
(
    supplierId,
    supplierName,
    city,
    country,
    capabilities,
    suppliertier,
    LeadTimeDays,
    RiskRating,
    Certification,
    ActiveStatus
)
SELECT
    supplierId,
    supplierName,
    city,
    country,
    capabilities,
    suppliertier,
    LeadTimeDays,
    RiskRating,
    Certification,
    ActiveStatus
FROM dbo.suppliers1;


INSERT INTO facilities
(
     FacilityID,
    FacilityName,
    FacilityType,
    City,
    Country,
    CapacityUnitsPerDay,
    StorageCapacityUnits,
    OperationalStatus,
    Latitude,
    Longitude
)
SELECT
 FacilityID,
    FacilityName,
    FacilityType,
    City,
    Country,
    CapacityUnitsPerDay,
    StorageCapacityUnits,
    OperationalStatus,
    Latitude,
    Longitude
FROM dbo.facilities1;



INSERT INTO Components
(
    PartNumber ,
    ComponentName ,
    Category,
    SupplierID,
    UnitCostUSD,
    Criticality,
    StandardLeadTimeDays,
    ApprovedAlternativeAvailable
)
SELECT
  PartNumber ,
    ComponentName ,
    Category,
    SupplierID,
    UnitCostUSD,
    Criticality,
    StandardLeadTimeDays,
    ApprovedAlternativeAvailable
FROM dbo.components1;


INSERT INTO Products
(
    SKU,
    ProductName,
    ProductCategory,
    ModelYear,
    BOM_PartNumbers,
    ProductionLocation,
    UnitSellingPriceUSD,
    TargetDailyProduction,
    LifecycleStatus
)
SELECT
  SKU,
    ProductName,
    ProductCategory,
    ModelYear,
    BOM_PartNumbers,
    ProductionLocation,
    UnitSellingPriceUSD,
    TargetDailyProduction,
    LifecycleStatus
FROM dbo.products1;



INSERT INTO shipments
(
    ShipmentID,
    SupplierID,
    PartNumber,
    OriginFacilityID,
    DestinationFacilityID,
    TransportMode,
    DispatchDate,
    ETA,
    ShipmentStatus,
    Quantity,
    FreightCostUSD
)
SELECT
  ShipmentID,
    SupplierID,
    PartNumber,
    OriginFacilityID,
    DestinationFacilityID,
    TransportMode,
    DispatchDate,
    ETA,
    ShipmentStatus,
    Quantity,
    FreightCostUSD
FROM dbo.shipments1;




INSERT INTO events
(
     EventID ,
    EventType,
    EventTimestamp,
    LocationFacilityID,
    City,
    Country,
    Severity,
    Source,
    SourceCredibility,
    RawEventText,
    EventStatus,
    DurationEstimateDays
)
SELECT
   EventID ,
    EventType,
    EventTimestamp,
    LocationFacilityID,
    City,
    Country,
    Severity,
    Source,
    SourceCredibility,
    RawEventText,
    EventStatus,
    DurationEstimateDays
FROM dbo.events1;



INSERT INTO orders
(
    OrderID ,
    SKU,
    Quantity,
    DestinationFacilityID,
    OrderDate,
    RequiredDate,
    Priority,
    OrderStatus,
    CustomerSegment
)
SELECT
    OrderID ,
    SKU,
    Quantity,
    DestinationFacilityID,
    OrderDate,
    RequiredDate,
    Priority,
    OrderStatus,
    CustomerSegment
FROM dbo.orders1;



INSERT INTO dependencies
(
    DependencyID,
    SourceEntityType ,
    SourceEntityID ,
    TargetEntityType ,
    TargetEntityID ,
    RelationshipType,
    ConfidenceScore,
    DependencyStrength,
    ValidFrom,
    EvidenceSource,
    IsInferred
)
SELECT
    DependencyID,
    SourceEntityType ,
    SourceEntityID ,
    TargetEntityType ,
    TargetEntityID ,
    RelationshipType,
    ConfidenceScore,
    DependencyStrength,
    ValidFrom,
    EvidenceSource,
    IsInferred
FROM dbo.dependencies1;

--Here I importes data from csv tables to main tables.
SELECT * From dependencies;
