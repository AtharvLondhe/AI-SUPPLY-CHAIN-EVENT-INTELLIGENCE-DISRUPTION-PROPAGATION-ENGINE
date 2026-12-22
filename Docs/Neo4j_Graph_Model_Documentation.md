# Neo4j Supply Chain Graph Model Documentation

## 1. Project Overview

**Project:** AI Supply Chain Event Intelligence & Disruption Propagation Engine

**Database:** Neo4j

**Instance:** SupplyChain

**Database Name:** neo4j

The purpose of this graph database is to represent supply-chain entities and their relationships. It helps identify connections between suppliers, shipments, facilities, products, orders, components, and disruption events.

## 2. Graph Database Statistics

|-----------------------------|
| Metric              | Count |
|:--------------------|------:|
| Total Nodes         | 1,048 |
| Total Relationships | 2,271 |
| Node Types          | 7     |
| Relationship Types  | 10    |

## 3. Node Types

| Node Label | Number of Nodes |
|:-----------|----------------:|
| Supplier   | 150             |
| Facility   | 150             |
| Product    | 150             |
| Order      | 150             |
| Shipment   | 150             |
| Event      | 150             |
| Component  | 148             |
| **Total**  | **1,048**       |

## 4. Relationship Types and Directions

| Relationship | From     | To        | Count     |
|:-------------|:---------|:----------|----------:|
| CARRIES      | Shipment | Component | 150       |
| DELIVERS_TO  | Shipment | Facility  | 150       |
| DELIVER_TO   | Order    | Facility  | 150       |
| FOR_PRODUCT  | Order    | Product   | 150       |
| OCCURS_AT    | Event    | Facility  | 150       |
| ORIGINATES_AT| Shipment | Facility  | 150       |
| SAME_LOCATION| Supplier | Supplier  | 458       |
| SENT         | Supplier | Shipment  | 150       |
| SUPPLIES     | Supplier | Shipment  | 150       |
| SUPPLIES     | Supplier | Component | 92        |
| USED_IN      | Component| Product   | 521       |
| **Total**    |          |           | **2,271** |

## 5. Unique Constraints

The following unique constraints were created:

| Node Label | Unique Property |
|:-----------|:----------------|
| Supplier   | supplier_id     |
| Facility   | facility_id     |
| Component  | part_number     |
| Product    | sku             |
| Order      | order_id        |
| Shipment   | shipment_id     |
| Event      | event_id        |
| Customer   | segment         |

These constraints help prevent duplicate values for the specified properties.

## 6. Graph Health Checks

The following validations were performed:

1. Checked total node count.
2. Checked total relationship count.
3. Verified node counts for all seven labels.
4. Verified relationship types and directions.
5. Checked for completely disconnected nodes.
6. Checked for Events without Facility connections.
7. Verified Supplier-Supplier relationships.
8. Checked the overlap between SENT and Supplier-to-Shipment SUPPLIES relationships.

No records were returned by the disconnected-node and missing Event-Facility checks.

## 7. Important Observations

- SAME_LOCATION connects suppliers sharing the same location. It does not prove duplicate supplier identities.
- SENT and Supplier-to-Shipment SUPPLIES connect the same 150 supplier-shipment pairs.
- SUPPLIES also connects suppliers to 92 components.
- Facility coordinates in the source data are approximate city-level coordinates.

## 8. Conclusion

The Neo4j graph database has been populated with seven entity types and 2,271 relationships. The main graph connections and basic health checks have been verified.

This graph provides a foundation for supply-chain relationship analysis and future disruption propagation functionality.

**Status:** Graph construction and basic validation completed. Backend integration and historical disruption propagation testing remain separate tasks.