
import pandas as pd
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent

INPUT_FILE = PROJECT_ROOT / "Processed" / "facilities_geocoded.csv"
OUTPUT_FILE = PROJECT_ROOT / "Processed" / "facilities_cleaned.csv"

df = pd.read_csv(INPUT_FILE)

# Keep only successfully geocoded records
df = df[df["Geocoding_Status"] == "Success"].copy()

# Replace incorrect coordinates with geocoded city coordinates
df["Latitude"] = df["Geocoded_Latitude"]
df["Longitude"] = df["Geocoded_Longitude"]

# Remove temporary geocoding columns
df.drop(
    columns=[
        "Geocoded_Latitude",
        "Geocoded_Longitude",
        "Geocoding_Status"
    ],
    inplace=True
)

df.to_csv(OUTPUT_FILE, index=False)

print("Facility cleaning completed!")
print("Total facilities:", len(df))
print("Saved to:", OUTPUT_FILE)
print(df[["FacilityID", "City", "Country", "Latitude", "Longitude"]].head(10))
