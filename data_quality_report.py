
import pandas as pd
from pathlib import Path

# Folder paths
BASE_DIR = Path(__file__).resolve().parent
PROCESSED_DIR = BASE_DIR / "Processed"

# Cleaned CSV files
files = {
    "Supplier": "supplier_cleaned.csv",
    "Facility": "facility_cleaned.csv",
    "Components": "components_cleaned.csv",
    "Products": "products_cleaned.csv",
    "Shipments": "shipments_cleaned.csv",
    "Events": "events_cleaned.csv",
    "Orders": "orders_cleaned.csv",
    "Dependencies": "dependencies_cleaned.csv"
}

# Load cleaned datasets
data = {}

for table_name, file_name in files.items():

    file_path = PROCESSED_DIR / file_name

    data[table_name] = pd.read_csv(file_path)

    print(f"{table_name}: {len(data[table_name])} records loaded")

print("\nAll datasets loaded successfully.")





print("\n========== DATA QUALITY CHECK ==========")

primary_keys = {
    "Supplier": "SupplierID",
    "Facility": "FacilityID",
    "Components": "PartNumber",
    "Products": "SKU",
    "Shipments": "ShipmentID",
    "Events": "EventID",
    "Orders": "OrderID",
    "Dependencies": "DependencyID"
}

quality_results = []

for table_name, df in data.items():

    key_column = primary_keys[table_name]

    total_rows = len(df)

    missing_values = df.isnull().sum().sum()

    duplicate_rows = df.duplicated().sum()

    duplicate_ids = df[key_column].duplicated().sum()

    quality_results.append({
        "Table": table_name,
        "Total_Rows": total_rows,
        "Missing_Values": missing_values,
        "Duplicate_Rows": duplicate_rows,
        "Duplicate_IDs": duplicate_ids
    })

    print(f"\n--- {table_name} ---")
    print("Total Rows:", total_rows)
    print("Missing Values:", missing_values)
    print("Duplicate Rows:", duplicate_rows)
    print("Duplicate IDs:", duplicate_ids)

print("\nMissing values and duplicate checks completed.")





print("\n========== INVALID VALUES CHECK ==========")

# Components
components = data["Components"]

invalid_cost = (components["UnitCostUSD"] <= 0).sum()
invalid_lead_time = (components["StandardLeadTimeDays"] <= 0).sum()

print("\nComponents:")
print("Invalid Unit Costs:", invalid_cost)
print("Invalid Lead Times:", invalid_lead_time)


# Suppliers
suppliers = data["Supplier"]

valid_risk = ["High", "Medium", "Low"]

invalid_risk = (
    ~suppliers["RiskRating"].isin(valid_risk)
).sum()

print("\nSuppliers:")
print("Invalid Risk Ratings:", invalid_risk)


# Shipments
shipments = data["Shipments"]

invalid_quantity = (shipments["Quantity"] <= 0).sum()
invalid_freight = (shipments["FreightCostUSD"] <= 0).sum()

print("\nShipments:")
print("Invalid Quantities:", invalid_quantity)
print("Invalid Freight Costs:", invalid_freight)


# Orders
orders = data["Orders"]

invalid_order_quantity = (orders["Quantity"] <= 0).sum()

print("\nOrders:")
print("Invalid Order Quantities:", invalid_order_quantity)

print("\nInvalid values check completed.")




print("\n========== FOREIGN KEY VALIDATION ==========")

# Define relationships
relationships = [
    ("Components", "SupplierID", "Supplier", "SupplierID"),

    ("Products", "ProductionLocation", "Facility", "FacilityID"),

    ("Shipments", "SupplierID", "Supplier", "SupplierID"),
    ("Shipments", "PartNumber", "Components", "PartNumber"),
    ("Shipments", "OriginFacilityID", "Facility", "FacilityID"),
    ("Shipments", "DestinationFacilityID", "Facility", "FacilityID"),

    ("Events", "LocationFacilityID", "Facility", "FacilityID"),

    ("Orders", "SKU", "Products", "SKU"),
    ("Orders", "DestinationFacilityID", "Facility", "FacilityID")
]

for source_table, source_column, target_table, target_column in relationships:

    source_values = data[source_table][source_column].dropna()
    target_values = data[target_table][target_column].dropna()

    unmatched = (~source_values.isin(target_values)).sum()

    print(
        f"{source_table}.{source_column} -> "
        f"{target_table}.{target_column}: "
        f"{unmatched} unmatched IDs"
    )

print("\nForeign key validation completed.")




print("\n========== GENERATING FINAL REPORT ==========")

# 1. Table-wise quality summary
summary_rows = []

for table_name, df in data.items():

    missing = df.isnull().sum().sum()
    duplicates = df.duplicated().sum()

    key_column = primary_keys[table_name]
    duplicate_ids = df[key_column].duplicated().sum()

    summary_rows.append({
        "Table": table_name,
        "Total_Records": len(df),
        "Missing_Values": missing,
        "Duplicate_Rows": duplicates,
        "Duplicate_IDs": duplicate_ids
    })

summary_df = pd.DataFrame(summary_rows)

summary_path = BASE_DIR / "data_quality_summary.csv"
summary_df.to_csv(summary_path, index=False)

# 2. Relationship quality report
relationship_rows = []

for source_table, source_column, target_table, target_column in relationships:

    source_values = data[source_table][source_column].dropna()
    target_values = data[target_table][target_column].dropna()

    unmatched = (~source_values.isin(target_values)).sum()

    relationship_rows.append({
        "Source": source_table,
        "Source_Column": source_column,
        "Target": target_table,
        "Target_Column": target_column,
        "Unmatched_IDs": unmatched,
        "Status": "PASS" if unmatched == 0 else "CHECK"
    })

relationship_df = pd.DataFrame(relationship_rows)

relationship_path = BASE_DIR / "relationship_quality_report.csv"
relationship_df.to_csv(relationship_path, index=False)

print("Data Quality Summary exported:", summary_path.name)
print("Relationship Report exported:", relationship_path.name)

print("\nTotal Records:", summary_df["Total_Records"].sum())
print("Total Missing Values:", summary_df["Missing_Values"].sum())
print("Total Duplicate Rows:", summary_df["Duplicate_Rows"].sum())
print("Total Duplicate IDs:", summary_df["Duplicate_IDs"].sum())
print("Total Unmatched Relationships:", relationship_df["Unmatched_IDs"].sum())

print("\nFinal reports generated successfully!")
