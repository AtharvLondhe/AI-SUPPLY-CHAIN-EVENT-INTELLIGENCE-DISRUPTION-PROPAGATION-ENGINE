
import pandas as pd

# Load existing project datasets
facilities = pd.read_csv("facilities.csv")
suppliers = pd.read_csv("suppliers.csv")
shipments = pd.read_csv("shipments.csv")

# 1. Facility dataset inspection
print("\n========== FACILITIES ==========")

print("Shape:", facilities.shape)
print("Columns:", facilities.columns.tolist())
print("\nFirst 5 records:")
print(facilities.head())

# 2. Supplier dataset inspection
print("\n========== SUPPLIERS ==========")

print("Shape:", suppliers.shape)
print("Columns:", suppliers.columns.tolist())
print("\nFirst 5 records:")
print(suppliers.head())

# 3. Shipment dataset inspection
print("\n========== SHIPMENTS ==========")

print("Shape:", shipments.shape)
print("Columns:", shipments.columns.tolist())
print("\nFirst 5 records:")
print(shipments.head())

# 4. Check missing facility locations
print("\n========== MISSING FACILITY DATA ==========")

print(
    facilities[
        facilities[["City", "Country"]].isna().any(axis=1)
    ]
)

# 5. Check missing supplier locations
print("\n========== MISSING SUPPLIER DATA ==========")

print(
    suppliers[
        suppliers[["City", "Country"]].isna().any(axis=1)
    ]
)

# 6. Check missing coordinates
print("\n========== MISSING COORDINATES ==========")

print(
    facilities[
        facilities[["Latitude", "Longitude"]].isna().any(axis=1)
    ]
)

# 7. Check invalid coordinate ranges
print("\n========== INVALID COORDINATES ==========")

invalid = facilities[
    ~facilities["Latitude"].between(-90, 90) |
    ~facilities["Longitude"].between(-180, 180)
]

print(invalid)

# 8. Find unique locations
print("\n========== UNIQUE LOCATIONS ==========")

print(
    facilities[["City", "Country"]]
    .drop_duplicates()
)

print(
    suppliers[["City", "Country"]]
    .drop_duplicates()
)

print("\nLOCATION AUDIT COMPLETED!")

print("\n========== FACILITY COORDINATE DETAILS ==========")

print(
    facilities[
        ["FacilityID", "FacilityName", "City", "Country",
         "Latitude", "Longitude"]
    ].head(15).to_string(index=False)
)
