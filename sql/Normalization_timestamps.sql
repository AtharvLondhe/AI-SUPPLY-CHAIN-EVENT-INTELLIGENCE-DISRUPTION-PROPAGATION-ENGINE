USE SupplyChainDB;

--Normalize IDs and timestamps, geocode locations.
  
--Check IDs
        
		    SELECT
                'Supplier' AS TableName,
                COUNT(*) AS TotalRecords,
                COUNT(DISTINCT supplierId) AS UniqueIDs
            FROM SupplierS

            UNION ALL

            SELECT
                'Components',
                COUNT(*),
                COUNT(DISTINCT PartNumber)
            FROM Components

            UNION ALL

            SELECT
                'Products',
                COUNT(*),
                COUNT(DISTINCT SKU)
            FROM Products

            UNION ALL

            SELECT
                'Shipments',
                COUNT(*),
                COUNT(DISTINCT ShipmentID)
            FROM Shipments

            UNION ALL

            SELECT
                'Events',
                COUNT(*),
                COUNT(DISTINCT EventID)
            FROM Events

            UNION ALL

            SELECT
                'Orders',
                COUNT(*),
                COUNT(DISTINCT OrderID)
            FROM Orders;
    
        --ID Format Check
   
            SELECT supplierId
            FROM Suppliers
            WHERE supplierId <> LTRIM(RTRIM(supplierId));
        --Check Components IDs
            SELECT PartNumber
            FROM Components
            WHERE PartNumber <> LTRIM(RTRIM(PartNumber));
        --Check Products IDs
            SELECT SKU
            FROM Products
            WHERE SKU <> LTRIM(RTRIM(SKU));
        --Check Shipments IDs
            SELECT ShipmentID
            FROM Shipments
            WHERE ShipmentID <> LTRIM(RTRIM(ShipmentID));
        --Check Events IDs
            SELECT EventID
            FROM Events
            WHERE EventID <> LTRIM(RTRIM(EventID));
        --Check Orders IDs
            SELECT OrderID
            FROM Orders
            WHERE OrderID <> LTRIM(RTRIM(OrderID));
        

--Timestamp Normalization
           
           SELECT TOP 10
                EventID,
                EventTimestamp
            FROM Events;
       
            --Check Invalid Event Timestamps
                    SELECT
                        EventID,
                        EventTimestamp
                    FROM Events
                    WHERE TRY_CONVERT(DATETIME, EventTimestamp, 105) IS NULL;
            
            --Preview Normalized Timestamps
                    SELECT TOP 10
                        EventID,
                        EventTimestamp AS OriginalTimestamp,
                        CONVERT(
                            VARCHAR(19),
                            TRY_CONVERT(DATETIME, EventTimestamp, 105),
                            120
                        ) AS NormalizedTimestamp
                    FROM Events;
            --Check Other Date Columns
                        SELECT TOP 10
                            OrderID,
                            OrderDate,
                            RequiredDate
                        FROM Orders;
            --Validate and Preview Order Dates
                        SELECT TOP 10
                            OrderID,
                            OrderDate AS OriginalOrderDate,
                            CONVERT(VARCHAR(10),
                                TRY_CONVERT(DATE, OrderDate, 23), 23
                            ) AS NormalizedOrderDate,
                            RequiredDate AS OriginalRequiredDate,
                            CONVERT(VARCHAR(10),
                                TRY_CONVERT(DATE, RequiredDate, 23), 23
                            ) AS NormalizedRequiredDate
                        FROM Orders;
            --Check Shipments Date Columns
                        SELECT TOP 10
                            ShipmentID,
                            DispatchDate AS OriginalDispatchDate,
                            CONVERT(VARCHAR(10),
                                TRY_CONVERT(DATE, DispatchDate, 105), 23
                            ) AS NormalizedDispatchDate,
                            ETA AS OriginalETA,
                            CONVERT(VARCHAR(10),
                                TRY_CONVERT(DATE, ETA, 105), 23
                            ) AS NormalizedETA
                        FROM Shipments;
                
--Facility Geolocation Validation
      
        --1.Checking how many coordinates are missing from facilities data. 
                SELECT
                    COUNT(*) AS TotalFacilities,
                    SUM(CASE WHEN Latitude IS NULL THEN 1 ELSE 0 END) AS MissingLatitude,
                    SUM(CASE WHEN Longitude IS NULL THEN 1 ELSE 0 END) AS MissingLongitude
                FROM Facilities;
        --2.Validate Latitude and Longitude
                SELECT
                    FacilityID,
                    FacilityName,
                    Latitude,
                    Longitude
                FROM Facilities
                WHERE Latitude NOT BETWEEN -90 AND 90
                   OR Longitude NOT BETWEEN -180 AND 180;
        --3.Preview Facility Coordinates
                SELECT TOP 10
                    FacilityID,
                    FacilityName,
                    City,
                    Country,
                    Latitude,
                    Longitude
                FROM Facilities;
          

--Timestamp Normalization Verification
        --Events timestamp check     
                
                SELECT
                    EventID,
                    EventTimestamp,
                    TRY_CONVERT(DATETIME, EventTimestamp, 105) AS NormalizedTimestamp
                FROM Events;
        --Orders ke timestamps check 
                SELECT
                    OrderID,
                    OrderDate,
                    TRY_CONVERT(DATE, OrderDate, 23) AS NormalizedOrderDate,
                    RequiredDate,
                    TRY_CONVERT(DATE, RequiredDate, 23) AS NormalizedRequiredDate
                FROM Orders;
        --Shipments ke timestamps check
                 SELECT
                    ShipmentID,
                    DispatchDate,
                    TRY_CONVERT(DATE, DispatchDate, 105) AS NormalizedDispatchDate,
                    ETA,
                    TRY_CONVERT(DATE, ETA, 105) AS NormalizedETA
                FROM Shipments;
        --Data types check
                SELECT
                    TABLE_NAME,
                    COLUMN_NAME,
                    DATA_TYPE
                FROM INFORMATION_SCHEMA.COLUMNS
                WHERE TABLE_NAME IN ('Events', 'Orders', 'Shipments')
                AND COLUMN_NAME IN (
                    'EventTimestamp',
                    'OrderDate',
                    'RequiredDate',
                    'DispatchDate',
                    'ETA'
                )
                    ORDER BY TABLE_NAME, COLUMN_NAME;
        

      --Entity Types identify
      
                    SELECT
                        SourceEntityType AS EntityType,
                        COUNT(*) AS TotalRecords,
                        'Source' AS RelationshipSide
                    FROM Dependencies
                    GROUP BY SourceEntityType

                    UNION ALL

                    SELECT
                        TargetEntityType,
                        COUNT(*),
                        'Target'
                    FROM Dependencies
                    GROUP BY TargetEntityType

                    ORDER BY EntityType;
        
            --SourceEntityID and TargetEntityID matching with respective master tables 
                  
                    WITH EntityMaster AS
                    (
                        SELECT 'Supplier' AS EntityType,
                               CAST(SupplierID AS VARCHAR(100)) AS EntityID
                        FROM Suppliers
                        UNION ALL
                        SELECT 'Facility',
                               CAST(FacilityID AS VARCHAR(100))
                        FROM Facilities
                        UNION ALL
                        SELECT 'Component',
                               CAST(PartNumber AS VARCHAR(100))
                        FROM Components
                        UNION ALL
                        SELECT 'Product',
                               CAST(SKU AS VARCHAR(100))
                        FROM Products
                        UNION ALL
                        SELECT 'Shipment',
                               CAST(ShipmentID AS VARCHAR(100))
                        FROM Shipments
                        UNION ALL
                        SELECT 'Event',
                               CAST(EventID AS VARCHAR(100))
                        FROM Events
                        UNION ALL
                        SELECT 'Order',
                               CAST(OrderID AS VARCHAR(100))
                        FROM Orders
                    ),
                    DependencyEntities AS
                    (
                        SELECT
                            DependencyID,
                            'Source' AS RelationshipSide,
                            SourceEntityType AS EntityType,
                            SourceEntityID AS EntityID
                        FROM Dependencies

                        UNION ALL

                        SELECT
                            DependencyID,
                            'Target',
                            TargetEntityType,
                            TargetEntityID
                        FROM Dependencies
                    )
                    SELECT
                        d.DependencyID,
                        d.RelationshipSide,
                        d.EntityType,
                        d.EntityID
                    FROM DependencyEntities d
                    LEFT JOIN EntityMaster e
                        ON d.EntityType = e.EntityType
                        AND d.EntityID = e.EntityID
                    WHERE e.EntityID IS NULL;
        
        --IDs verifing in  Master tables 
           -- 1. Facility IDs check
                  SELECT FacilityID
                    FROM Facilities
                    WHERE FacilityID IN (
                        'FAC0021',
                        'FAC0100',
                        'FAC0052'
                    );
        

    --2. Supplier IDs check
         SELECT SupplierID
            FROM Suppliers
            WHERE SupplierID IN (
                'SUP0132',
                'SUP0087',
                'SUP0116'
            );
    

    --EntityMaster mapping verifing second time
 
      SELECT 'Suppliers' AS EntityType,
                   COUNT(*) AS TotalRecords,
                   COUNT(DISTINCT SupplierID) AS UniqueIDs
            FROM Suppliers

            UNION ALL

            SELECT 'Facilities', COUNT(*), COUNT(DISTINCT FacilityID)
            FROM Facilities

            UNION ALL

            SELECT 'Component', COUNT(*), COUNT(DISTINCT PartNumber)
            FROM Components

            UNION ALL

            SELECT 'Product', COUNT(*), COUNT(DISTINCT SKU)
            FROM Products

            UNION ALL

            SELECT 'Shipment', COUNT(*), COUNT(DISTINCT ShipmentID)
            FROM Shipments

            UNION ALL

            SELECT 'Event', COUNT(*), COUNT(DISTINCT EventID)
            FROM Events

            UNION ALL

            SELECT 'Order', COUNT(*), COUNT(DISTINCT OrderID)
            FROM Orders;
   
      
     
      SELECT
                SourceEntityType,
                SourceEntityID,
                COUNT(*) AS TotalOccurrences
            FROM Dependencies
            GROUP BY SourceEntityType, SourceEntityID
            ORDER BY SourceEntityType;
    

        --Direct Facility ID check
        
                SELECT
                d.DependencyID,
                d.SourceEntityType,
                d.SourceEntityID,
                f.FacilityID AS MatchedFacilityID
            FROM Dependencies d
            LEFT JOIN Facilities f
                ON d.SourceEntityID = f.FacilityID
            WHERE d.DependencyID IN ('DEP00002', 'DEP00003', 'DEP00006');
            
            
            --Facility IDs verifing in CTE
                        WITH EntityMaster AS
                        (
                            SELECT 'Facilities' AS EntityType,
                                   CAST(FacilityID AS VARCHAR(100)) AS EntityID
                            FROM Facilities
                        )
                        SELECT *
                        FROM EntityMaster
                        WHERE EntityID IN ('FAC0021', 'FAC0100', 'FAC0052');
            
  
            SELECT 'Facility' AS EntityType,
                   CAST(FacilityID AS VARCHAR(100)) AS EntityID
            FROM Facilities
    

    