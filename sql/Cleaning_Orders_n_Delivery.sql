USE SupplyChainDB;

--Clean purchase orders and delivery history

    SELECT *
    FROM Orders;


--Columns, data types aur constraints show karegi.
        EXEC sp_help 'Orders';        */

--Total records check
    
        SELECT COUNT(*) AS Total_Orders
        FROM Orders;
    

--Check missing values
      
        SELECT
            COUNT(*) AS Total_Orders,

            SUM(CASE WHEN OrderID IS NULL OR LTRIM(RTRIM(OrderID)) = '' THEN 1 ELSE 0 END) AS Missing_OrderID,

            SUM(CASE WHEN SKU IS NULL OR LTRIM(RTRIM(SKU)) = '' THEN 1 ELSE 0 END) AS Missing_SKU,

            SUM(CASE WHEN Quantity IS NULL THEN 1 ELSE 0 END) AS Missing_Quantity,

            SUM(CASE WHEN DestinationFacilityID IS NULL OR LTRIM(RTRIM(DestinationFacilityID)) = '' THEN 1 ELSE 0 END) AS Missing_FacilityID,

            SUM(CASE WHEN OrderDate IS NULL OR LTRIM(RTRIM(OrderDate)) = '' THEN 1 ELSE 0 END) AS Missing_OrderDate,

            SUM(CASE WHEN RequiredDate IS NULL OR LTRIM(RTRIM(RequiredDate)) = '' THEN 1 ELSE 0 END) AS Missing_RequiredDate

        FROM Orders;
    

--Check duplicate OrderID

     SELECT
            OrderID,
        COUNT(*) AS Duplicate_Count
        FROM Orders
        GROUP BY OrderID
        HAVING COUNT(*) > 1;
    

--Validate Quantity
      
        SELECT *
        FROM Orders
        WHERE Quantity <= 0;
    

--To count total invalid records 
    
        SELECT
        COUNT(*) AS Invalid_Quantity_Count
        FROM Orders
        WHERE Quantity <= 0;
    


 -- Priority Validation
   
     -- 1. Check Priority Distribution
            
            SELECT Priority, COUNT(*) AS Total_Orders
            FROM Orders
            GROUP BY Priority
            ORDER BY Total_Orders DESC;

     -- 2. Initial check (incorrect assumption)
     -- Priority values did not include Urgent and Normal.

     -- 3. Final Priority Validation
 
            SELECT *
            FROM Orders
            WHERE Priority NOT IN ('Urgent', 'Normal', 'High', 'Low')
               OR Priority IS NULL;
   

--Check OrderStatus distribution
      
        SELECT
            OrderStatus,
        COUNT(*) AS Total_Orders
        FROM Orders
        GROUP BY OrderStatus;

      --Check missing or blank status
           
            SELECT *
            FROM Orders
            WHERE OrderStatus IS NULL
               OR LTRIM(RTRIM(OrderStatus)) = '';
     

--Check invalid OrderStatus
      
        SELECT *
        FROM Orders
        WHERE OrderStatus NOT IN (
            'At Risk',
            'Delivered',
            'In Production',
            'Open',
            'Shipped'
         )
            OR OrderStatus IS NULL;
    

--Check CustomerSegment distribution
  
    --1.Distribution
        SELECT
             CustomerSegment,
        COUNT(*) AS Total_Orders
        FROM Orders
        GROUP BY CustomerSegment;

    --2.Missing or blank values
         SELECT
             CustomerSegment,
         COUNT(*) AS Total_Orders
        FROM Orders
        GROUP BY CustomerSegment;
    

--Check invalid CustomerSegment
     
        SELECT *
        FROM Orders
        WHERE CustomerSegment NOT IN (
            'Distributor',
            'Enterprise',
            'Online',
            'Retail'
        )
          OR CustomerSegment IS NULL;
    
--Date format inspection

       -- Inspect OrderDate and RequiredDate
       
            SELECT TOP 10
                OrderID,
                OrderDate,
                RequiredDate
            FROM Orders;
        
--Check invalid dates
   
    --OrderDate check
        SELECT *
        FROM Orders
        WHERE TRY_CONVERT(DATE, OrderDate, 23) IS NULL;
    --RequiredDate check
        SELECT *
        FROM Orders
        WHERE TRY_CONVERT(DATE, RequiredDate, 23) IS NULL;
       
--Check date relationship
      
        SELECT
            OrderID,
            OrderDate,
            RequiredDate
        FROM Orders
        WHERE TRY_CONVERT(DATE, RequiredDate, 23)
            < TRY_CONVERT(DATE, OrderDate, 23);
    

--Validate Foreign Key relationships
     
        --Check unmatched SKU
          
          SELECT
                o.OrderID,
                o.SKU
            FROM Orders o
            LEFT JOIN Products p
                ON o.SKU = p.SKU
            WHERE p.SKU IS NULL;
        
         --Check unmatched FacilityID
              
              SELECT
                    o.OrderID,
                    o.DestinationFacilityID
                FROM Orders o
                LEFT JOIN Facilities f
                    ON o.DestinationFacilityID = f.FacilityID
                WHERE f.FacilityID IS NULL;
        
                
--Shipments table validation
     
        --Check table data
            SELECT *
            FROM Shipments;
        
        --Check table structure
            EXEC sp_help 'Shipments';

        --Check total records
          SELECT COUNT(*) AS Total_Shipments
          FROM Shipments;

        --Check total shipments
            SELECT COUNT(*) AS Total_Shipments
            FROM Shipments;
     
       --Check missing values
          SELECT
            COUNT(*) AS Total_Shipments,
            SUM(CASE WHEN ShipmentID IS NULL OR LTRIM(RTRIM(ShipmentID)) = '' THEN 1 ELSE 0 END) AS Missing_ShipmentID,
            SUM(CASE WHEN SupplierID IS NULL OR LTRIM(RTRIM(SupplierID)) = '' THEN 1 ELSE 0 END) AS Missing_SupplierID,
            SUM(CASE WHEN PartNumber IS NULL OR LTRIM(RTRIM(PartNumber)) = '' THEN 1 ELSE 0 END) AS Missing_PartNumber,
            SUM(CASE WHEN OriginFacilityID IS NULL OR LTRIM(RTRIM(OriginFacilityID)) = '' THEN 1 ELSE 0 END) AS Missing_OriginFacility,
            SUM(CASE WHEN DestinationFacilityID IS NULL OR LTRIM(RTRIM(DestinationFacilityID)) = '' THEN 1 ELSE 0 END) AS Missing_DestinationFacility,
            SUM(CASE WHEN TransportMode IS NULL OR LTRIM(RTRIM(TransportMode)) = '' THEN 1 ELSE 0 END) AS Missing_TransportMode,
            SUM(CASE WHEN DispatchDate IS NULL OR LTRIM(RTRIM(DispatchDate)) = '' THEN 1 ELSE 0 END) AS Missing_DispatchDate,
            SUM(CASE WHEN ETA IS NULL OR LTRIM(RTRIM(ETA)) = '' THEN 1 ELSE 0 END) AS Missing_ETA,
            SUM(CASE WHEN ShipmentStatus IS NULL OR LTRIM(RTRIM(ShipmentStatus)) = '' THEN 1 ELSE 0 END) AS Missing_ShipmentStatus,
            SUM(CASE WHEN Quantity IS NULL THEN 1 ELSE 0 END) AS Missing_Quantity,
            SUM(CASE WHEN FreightCostUSD IS NULL THEN 1 ELSE 0 END) AS Missing_FreightCost
         FROM Shipments;

        --Check duplicate ShipmentID
                SELECT
                    ShipmentID,
                    COUNT(*) AS Duplicate_Count
                FROM Shipments
                GROUP BY ShipmentID
                HAVING COUNT(*) > 1;
    
        --Validate Quantity
            SELECT *
            FROM Shipments
            WHERE Quantity <= 0;
       --Invalid records count
            SELECT COUNT(*) AS Invalid_Quantity_Count
            FROM Shipments
            WHERE Quantity <= 0;
       --Validate FreightCostUSD
            SELECT *
            FROM Shipments
            WHERE FreightCostUSD <= 0;
       --Count
            SELECT COUNT(*) AS Invalid_FreightCost_Count
            FROM Shipments
            WHERE FreightCostUSD <= 0;

       --Check TransportMode distribution
         --Distribution   
                SELECT
                    TransportMode,
                    COUNT(*) AS Total_Shipments
                FROM Shipments
                GROUP BY TransportMode
                ORDER BY Total_Shipments DESC;
         --Check missing or blank values
            SELECT *
            FROM Shipments
            WHERE TransportMode IS NULL
               OR LTRIM(RTRIM(TransportMode)) = '';

        --Check ShipmentStatus distribution
            --Distribution
                 SELECT
                    ShipmentStatus,
                    COUNT(*) AS Total_Shipments
                FROM Shipments
                GROUP BY ShipmentStatus
                ORDER BY Total_Shipments DESC;
            --Missing or blank status
                SELECT *
                FROM Shipments
                WHERE ShipmentStatus IS NULL
                   OR LTRIM(RTRIM(ShipmentStatus)) = '';

           --Invalid ShipmentStatus check
                SELECT *
                FROM Shipments
                WHERE ShipmentStatus NOT IN (
                    'Delivered',
                    'In Transit',
                    'Delayed',
                    'At Origin'
                )
                   OR ShipmentStatus IS NULL;

            --Check Invalid ShipmentStatus
                    SELECT *
                    FROM Shipments
                    WHERE ShipmentStatus NOT IN (
                        'Delivered',
                        'In Transit',
                        'Delayed',
                        'At Origin'
                    )
                        OR ShipmentStatus IS NULL;
         

            --Check Date Format
                   SELECT TOP 10
                        ShipmentID,
                        DispatchDate,
                        ETA
                    FROM Shipments;
            --Check Invalid Dates
                    SELECT *
                    FROM Shipments
                    WHERE TRY_CONVERT(DATE, DispatchDate, 105) IS NULL;
            --ETA check
                    SELECT *
                    FROM Shipments
                    WHERE TRY_CONVERT(DATE, ETA, 105) IS NULL;
           --Check ETA Before DispatchDate
                    SELECT
                        ShipmentID,
                        DispatchDate,
                        ETA
                    FROM Shipments
                    WHERE TRY_CONVERT(DATE, ETA, 105)
                        < TRY_CONVERT(DATE, DispatchDate, 105);
           --Validate Foreign Key Relationships
                  --SupplierID validation
                        SELECT s.*
                        FROM Shipments s
                        LEFT JOIN Suppliers p
                            ON s.SupplierID = p.supplierId
                        WHERE p.supplierId IS NULL;
                 --PartNumber validation
                        SELECT s.*
                        FROM Shipments s
                        LEFT JOIN Components c
                            ON s.PartNumber = c.PartNumber
                        WHERE c.PartNumber IS NULL;
                 --OriginFacilityID validation
                        SELECT s.*
                        FROM Shipments s
                        LEFT JOIN Facilities f
                            ON s.OriginFacilityID = f.FacilityID
                        WHERE f.FacilityID IS NULL;
                --DestinationFacilityID validation
                         SELECT s.*
                         FROM Shipments s
                         LEFT JOIN Facilities f
                                ON s.DestinationFacilityID = f.FacilityID
                         WHERE f.FacilityID IS NULL;