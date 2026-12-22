
import pandas as pd
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent

INPUT_FILE = BASE_DIR / "facilities_validated.csv"
OUTPUT_FILE = BASE_DIR / "facilities_graph_ready.csv"

# Load validated facilities
df = pd.read_csv(INPUT_FILE)

# Add graph-related geographic properties
df["Location"] = (
    df["City"].astype(str) + ", " +
    df["Country"].astype(str)
)

df["GeoPoint"] = (
    df["Latitude"].astype(str) + "," +
    df["Longitude"].astype(str)
)

df["CoordinateSystem"] = "EPSG:4326"

# Preserve original facility types.
# Port classifications still require manual verification.
df["LocationAccuracy"] = "Approximate city-level coordinates"

# Save graph-ready data
df.to_csv(OUTPUT_FILE, index=False)

print("FACILITY GRAPH DATA PREPARATION")
print("--------------------------------")
print("Total facilities:", len(df))
print("Columns:", list(df.columns))
print("Output saved:", OUTPUT_FILE)
print("\nFirst 5 records:")
print(df.head().to_string(index=False))
