use supplychainDB;

--Checking Duplicate Supplier IDs
	  
		SELECT supplierId, COUNT(*) AS TotalCount
		FROM Suppliers
		GROUP BY supplierId
		HAVING COUNT(*) > 1;
	  
--Missing important values
	  
		SELECT *
		FROM Suppliers
		WHERE supplierId IS NULL
			OR supplierName IS NULL
			OR city IS NULL
			OR country IS NULL;
	  

--Verifying Supplier Risk Rating distribution
	 
		SELECT
			RiskRating,
			COUNT(*) AS TotalSuppliers
		FROM Suppliers
		GROUP BY RiskRating;
	

-- Supplier Tier Validation
	
		SELECT
		suppliertier,
			COUNT(*) AS TotalSuppliers
		FROM Suppliers
		GROUP BY suppliertier;
	

--LeadTimeDays Validation
	--1.Lead time summary
			
			SELECT
			MIN(LeadTimeDays) AS MinimumLeadTime,
			MAX(LeadTimeDays) AS MaximumLeadTime,
			AVG(CAST(LeadTimeDays AS DECIMAL(10,2))) AS AverageLeadTime
			FROM Suppliers;
		
   --2.Invalid lead times
		
			SELECT *
			FROM Suppliers
			WHERE LeadTimeDays <= 0
				  OR LeadTimeDays IS NULL;
		

--ActiveStatus Validation
  --Checking suppliers active and inactive
		
			SELECT
				ActiveStatus,
				COUNT(*) AS TotalSuppliers
			FROM Suppliers
			GROUP BY ActiveStatus;
		
	
 --Invalid values check
	
		SELECT *
			FROM Suppliers
			WHERE ActiveStatus NOT IN ('Active', 'Under Review')
			OR ActiveStatus IS NULL;
   

--Certification Validation
	
		--1.Certification distribution
			SELECT
 				Certification,
			COUNT(*) AS TotalSuppliers
			FROM Suppliers
			GROUP BY Certification;
		
--Supplier capabilities check

	SELECT
			capabilities,
		COUNT(*) AS TotalSuppliers
		FROM Suppliers
		GROUP BY capabilities;
	

	--missing/blank capabilities check
		
		SELECT *
		FROM Suppliers
		WHERE capabilities IS NULL
		   OR LTRIM(RTRIM(capabilities)) = '';
	

--Supplier relationships validateing
		--Query for relationship check
			SELECT
			COUNT(*) AS TotalComponents,
			COUNT(DISTINCT SupplierID) AS UniqueSuppliers
			FROM Components;
		
		--Aise Component jo Supplier ID ko reference toh nahi kar raha jo Supplier table mein exist nahi karta
			
			SELECT C.*
			FROM Components C
			LEFT JOIN Suppliers S
				    ON C.SupplierID = S.supplierId
			WHERE S.supplierId IS NULL;
		
	--Supplier relationship audit

			--1.Shipment records ka overview
				SELECT
				COUNT(*) AS TotalShipments,
				COUNT(DISTINCT SupplierID) AS UniqueSuppliers
				FROM Shipments;
			
			--2.Invalid Supplier ID check
			    SELECT SH.*
				FROM Shipments SH
				LEFT JOIN Suppliers S
					ON SH.SupplierID = S.supplierId
				WHERE S.supplierId IS NULL;
			

