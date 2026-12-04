--CREATE DATABASE SupplyChainDB;

USE SupplyChainDB;
--Created tables to import data from .csv files

-- 1. Suppliers (150 rows) 
CREATE TABLE dbo.suppliers (
    SupplierID VARCHAR(255) PRIMARY KEY,
    SupplierName VARCHAR(255),
    City VARCHAR(255),
    Country VARCHAR(255),
    Capabilities VARCHAR(255),
    SupplierTier VARCHAR(255),
    LeadTimeDays INT,
    RiskRating VARCHAR(255),
    Certification VARCHAR(255),
    ActiveStatus VARCHAR(255)
);

-- 2. Facilities (150 rows)
CREATE TABLE dbo.facilities (
    FacilityID VARCHAR(255) PRIMARY KEY,
    FacilityName VARCHAR(255),
    FacilityType VARCHAR(255),
    City VARCHAR(255),
    Country VARCHAR(255),
    CapacityUnitsPerDay INT,
    StorageCapacityUnits INT,
    OperationalStatus VARCHAR(255),
    Latitude DECIMAL(12,4),
    Longitude DECIMAL(12,4)
);

-- 3. Components (150 rows)
CREATE TABLE dbo.components (
    PartNumber VARCHAR(255) PRIMARY KEY,
    ComponentName VARCHAR(255),
    Category VARCHAR(255),
    SupplierID VARCHAR(255),
    UnitCostUSD DECIMAL(12,2),
    Criticality VARCHAR(255),
    StandardLeadTimeDays INT,
    ApprovedAlternativeAvailable VARCHAR(255)
);

-- 4. Products (150 rows)
CREATE TABLE dbo.products (
    SKU VARCHAR(255) PRIMARY KEY,
    ProductName VARCHAR(255),
    ProductCategory VARCHAR(255),
    ModelYear INT,
    BOM_PartNumbers VARCHAR(255),
    ProductionLocation VARCHAR(255),
    UnitSellingPriceUSD DECIMAL(12,2),
    TargetDailyProduction INT,
    LifecycleStatus VARCHAR(255)
);

-- 5. Shipments (150 rows)
CREATE TABLE dbo.shipments (
    ShipmentID VARCHAR(255) PRIMARY KEY,
    SupplierID VARCHAR(255),
    PartNumber VARCHAR(255),
    OriginFacilityID VARCHAR(255),
    DestinationFacilityID VARCHAR(255),
    TransportMode VARCHAR(255),
    DispatchDate VARCHAR(255),
    ETA VARCHAR(255),
    ShipmentStatus VARCHAR(255),
    Quantity INT,
    FreightCostUSD DECIMAL(12,2)
);

-- 6. Events (150 rows)
CREATE TABLE dbo.events (
    EventID VARCHAR(255) PRIMARY KEY,
    EventType VARCHAR(255),
    EventTimestamp VARCHAR(255),
    LocationFacilityID VARCHAR(255),
    City VARCHAR(255),
    Country VARCHAR(255),
    Severity VARCHAR(255),
    Source VARCHAR(255),
    SourceCredibility VARCHAR(255),
    RawEventText VARCHAR(255),
    EventStatus VARCHAR(255),
    DurationEstimateDays INT
);

-- 7. Orders (150 rows)
CREATE TABLE dbo.orders (
    OrderID VARCHAR(255) PRIMARY KEY,
    SKU VARCHAR(255),
    Quantity INT,
    DestinationFacilityID VARCHAR(255),
    OrderDate VARCHAR(255),
    RequiredDate VARCHAR(255),
    Priority VARCHAR(255),
    OrderStatus VARCHAR(255),
    CustomerSegment VARCHAR(255)
);

-- 8. Dependencies (150 rows)
CREATE TABLE dbo.dependencies (
    DependencyID VARCHAR(255) PRIMARY KEY,
    SourceEntityType VARCHAR(255),
    SourceEntityID VARCHAR(255),
    TargetEntityType VARCHAR(255),
    TargetEntityID VARCHAR(255),
    RelationshipType VARCHAR(255),
    ConfidenceScore DECIMAL(12,2),
    DependencyStrength VARCHAR(255),
    ValidFrom VARCHAR(255),
    EvidenceSource VARCHAR(255),
    IsInferred VARCHAR(255)
);



-- From here I added Foregin keys in tables
   
   --1.Now Component table connected with Supplier table. 
        
          ALTER TABLE Components
          ADD CONSTRAINT FK_Component_Supplier
          FOREIGN KEY (SupplierID)
          REFERENCES Suppliers(supplierId);
        
   --2. Now Products table connected with Facilities. 
        
          ALTER TABLE Products
          ADD CONSTRAINT FK_Product_Facility
          FOREIGN KEY (ProductionLocation)
          REFERENCES Facilities(FacilityID);
        
   --3. Here I linked shipments table with 4 tables (Suppliers, Components, OriginFacility, DestinationFacility)
    --(a) Linked with supplier
         
          ALTER TABLE Shipments
          ADD CONSTRAINT FK_Shipments_Supplier
          FOREIGN KEY (SupplierID)
          REFERENCES Suppliers(supplierId);
        
   --(b)Linked with Components
        
         ALTER TABLE Shipments
         ADD CONSTRAINT FK_Shipments_Component
         FOREIGN KEY (PartNumber)
         REFERENCES Components(PartNumber);
       
  --(c) Linked with OriginFacility column (Facilities).
       
         ALTER TABLE Shipments
         ADD CONSTRAINT FK_Shipments_OriginFacility  
         FOREIGN KEY (OriginFacilityID)
         REFERENCES Facilities(FacilityID);
       
 --(d) Linked with DestinationFacility column (Facilities).
       
          ALTER TABLE Shipments
          ADD CONSTRAINT FK_Shipments_DestinationFacility 
          FOREIGN KEY (DestinationFacilityID)
          REFERENCES Facilities(FacilityID);
       
  --4. Here I connected Events table with Facilities table.
       
        ALTER TABLE Events
        ADD CONSTRAINT FK_Events_Facility
        FOREIGN KEY (LocationFacilityID)
        REFERENCES Facilities(FacilityID);
       
 --5.Here I linked Orders table with 2 tables (product, facilities)
   --(a).Linked with Products table
          
        ALTER TABLE Orders
        ADD CONSTRAINT FK_Orders_Product
        FOREIGN KEY (SKU)
        REFERENCES Products(SKU);
        
   --(b).Linked with facilities
         
        ALTER TABLE Orders
        ADD CONSTRAINT FK_Orders_Facility
        FOREIGN KEY (DestinationFacilityID)
        REFERENCES Facilities(FacilityID);
        