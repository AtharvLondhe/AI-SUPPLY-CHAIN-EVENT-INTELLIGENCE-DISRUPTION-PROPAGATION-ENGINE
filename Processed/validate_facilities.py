
import pandas as pd
import geopandas as gpd
from pathlib import Path

# Project paths
BASE_DIR = Path(__file__).resolve().parent

INPUT_FILE = BASE_DIR / "facilities_cleaned.csv"
OUTPUT_GEOJSON = BASE_DIR / "facilities_validated.geojson"
OUTPUT_CSV = BASE_DIR / "facilities_validated.csv"
REPORT_FILE = BASE_DIR / "facility_validation_report.txt"

print("Starting facility validation...")

# 1. Load cleaned facility dataset
df = pd.read_csv(INPUT_FILE)

print(f"\nTotal facilities loaded: {len(df)}")

# 2. Check required columns
required_columns = [
    "FacilityID",
    "FacilityName",
    "FacilityType",
    "City",
    "Country",
    "Latitude",
    "Longitude"
]

missing_columns = [
    col for col in required_columns if col not in df.columns
]

if missing_columns:
    raise ValueError(f"Missing required columns: {missing_columns}")

# 3. Check missing values
missing_values = df[required_columns].isnull().sum()

# 4. Convert coordinates to numeric
df["Latitude"] = pd.to_numeric(
    df["Latitude"], errors="coerce"
)

df["Longitude"] = pd.to_numeric(
    df["Longitude"], errors="coerce"
)

# 5. Check coordinate ranges
valid_coordinates = (
    df["Latitude"].between(-90, 90)
    & df["Longitude"].between(-180, 180)
)

# 6. Check duplicate Facility IDs
duplicate_ids = df["FacilityID"].duplicated().sum()

# 7. Identify valid records
valid_records = (
    df[required_columns].notnull().all(axis=1)
    & valid_coordinates
)

valid_df = df[valid_records].copy()
invalid_df = df[~valid_records].copy()

# 8. Create GeoDataFrame
gdf = gpd.GeoDataFrame(
    valid_df,
    geometry=gpd.points_from_xy(
        valid_df["Longitude"],
        valid_df["Latitude"]
    ),
    crs="EPSG:4326"
)

# 9. Export validated geographic data
gdf.to_file(OUTPUT_GEOJSON, driver="GeoJSON")

# Also export as CSV without geometry
gdf.drop(columns="geometry").to_csv(
    OUTPUT_CSV, index=False
)

# 10. Generate validation report
report = f"""
FACILITY DATA VALIDATION REPORT
--------------------------------

Total facilities loaded: {len(df)}
Valid facilities: {len(valid_df)}
Invalid facilities: {len(invalid_df)}

Duplicate Facility IDs: {duplicate_ids}

Missing values:
{missing_values.to_string()}

Coordinate Reference System: EPSG:4326

GeoJSON output: {OUTPUT_GEOJSON.name}
CSV output: {OUTPUT_CSV.name}

Validation completed.
"""

REPORT_FILE.write_text(report, encoding="utf-8")

print("\nFacility validation completed!")
print(f"Valid facilities: {len(valid_df)}")
print(f"Invalid facilities: {len(invalid_df)}")
print(f"Duplicate IDs: {duplicate_ids}")
print("\nGenerated files:")
print(OUTPUT_GEOJSON)
print(OUTPUT_CSV)
print(REPORT_FILE)
