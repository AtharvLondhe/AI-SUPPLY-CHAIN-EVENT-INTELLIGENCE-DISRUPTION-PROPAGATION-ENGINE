-Phase2_Dependencies_Validation
USE SupplyChainDB;

		-To check how many relationship types used how many times in Dependencies table.
        
            SELECT
            RelationshipType,
            COUNT(*) AS Total_Count
            FROM Dependencies
            GROUP BY RelationshipType
            ORDER BY RelationshipType;
        
        --To check how many valid values in Strength column.
            
                SELECT
                    MIN(ConfidenceScore) AS Minimum_Score,
                    MAX(ConfidenceScore) AS Maximum_Score,
                    AVG(ConfidenceScore) AS Average_Score,
                    COUNT(*) AS Total_Records,
                    SUM(CASE WHEN ConfidenceScore IS NULL THEN 1 ELSE 0 END) AS Null_Values,
                    SUM(CASE
                        WHEN ConfidenceScore < 0 OR ConfidenceScore > 1
                        THEN 1 ELSE 0
                    END) AS Invalid_Scores
                FROM Dependencies;

                --DependencyStrength validation
                       
                       SELECT
                            DependencyStrength,
                            COUNT(*) AS Total_Count
                        FROM Dependencies
                        GROUP BY DependencyStrength
                        ORDER BY DependencyStrength;

                --IsInferred validation
                    SELECT
                        IsInferred,
                        COUNT(*) AS Total_Count
                    FROM Dependencies
                    GROUP BY IsInferred
                    ORDER BY IsInferred;

                 --ValidFrom validation
                       SELECT
                        COUNT(*) AS Total_Records,
                        SUM(CASE WHEN ValidFrom IS NULL OR LTRIM(RTRIM(ValidFrom)) = ''
                                 THEN 1 ELSE 0 END) AS Missing_Values,
                        MIN(ValidFrom) AS First_Date,
                        MAX(ValidFrom) AS Last_Date
                    FROM Dependencies;

                    --Date format validation
                           SELECT
                                COUNT(*) AS Total_Records,
                                SUM(
                                    CASE
                                        WHEN TRY_CONVERT(DATE, ValidFrom, 105) IS NULL
                                        THEN 1
                                        ELSE 0
                                    END
                                ) AS Invalid_Dates
                          FROM Dependencies;

                   -- EvidenceSource validation
                        SELECT
                        EvidenceSource,
                        COUNT(*) AS Total_Count
                    FROM Dependencies
                    GROUP BY EvidenceSource
                    ORDER BY EvidenceSource;