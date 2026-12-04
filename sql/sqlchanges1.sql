-- checking that data are inserted properly or not.

use Supplychaindb;


SELECT 'Supplier' AS TableName, COUNT(*) AS TotalRows FROM Suppliers
UNION ALL
SELECT 'Facility', COUNT(*) FROM Facilities
UNION ALL
SELECT 'Component', COUNT(*) FROM Components
UNION ALL
SELECT 'Product', COUNT(*) FROM Products
UNION ALL
SELECT 'Shipment', COUNT(*) FROM Shipments
UNION ALL
SELECT 'Event', COUNT(*) FROM Events
UNION ALL
SELECT 'Orders', COUNT(*) FROM Orders
UNION ALL
SELECT 'Dependency', COUNT(*) FROM Dependencies;

-- code se check kiya ki tables me kitni foreginkeys hai ya nahi hai.



--Written this query to check How many columns or tables are connected with foregin Keys. 
    
        SELECT
            OBJECT_NAME(fk.parent_object_id) AS TableName,
            fk.name AS ForeignKeyName,
            COL_NAME(
                fkc.parent_object_id,
                fkc.parent_column_id
            ) AS ForeignKeyColumn,
            OBJECT_NAME(fk.referenced_object_id) AS ReferencedTable,
            COL_NAME(
                fkc.referenced_object_id,
                fkc.referenced_column_id
            ) AS ReferencedColumn
        FROM sys.foreign_keys fk
        JOIN sys.foreign_key_columns fkc
            ON fk.object_id = fkc.constraint_object_id;
    

    SELECT 'Supplier' AS TableName, COUNT(*) AS TotalRecords FROM Suppliers
    UNION ALL
    SELECT 'Facilites', COUNT(*) FROM Facilities
    UNION ALL
    SELECT 'Components', COUNT(*) FROM Components
    UNION ALL
    SELECT 'Products', COUNT(*) FROM Products
    UNION ALL
    SELECT 'Shipments', COUNT(*) FROM Shipments
    UNION ALL
    SELECT 'Events', COUNT(*) FROM Events
    UNION ALL
    SELECT 'Orders', COUNT(*) FROM Orders
    UNION ALL
    SELECT 'Dependencies', COUNT(*) FROM Dependencies;