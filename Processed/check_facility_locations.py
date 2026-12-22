
import pandas as pd
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent

INPUT_FILE = BASE_DIR / "facilities_validated.csv"
OUTPUT_FILE = BASE_DIR / "facility_location_review.csv"

# Load validated facilities
df = pd.read_csv(INPUT_FILE)

# Check duplicate facility IDs
duplicate_ids = df[df["FacilityID"].duplicated(keep=False)]

# Check duplicate city-country combinations
city_counts = (
    df.groupby(["City", "Country"])
    .size()
    .reset_index(name="Facility_Count")
)

# Flag facilities with missing coordinates
missing_coordinates = df[
    df["Latitude"].isna() | df["Longitude"].isna()
]

# Flag suspicious facility types for manual review
# A facility labelled Port is not automatically a real seaport.
port_review = df[
    df["FacilityType"].astype(str).str.lower() == "port"
].copy()

port_review["Review_Required"] = "Verify whether this is an actual port"

# Create review report
review = df[["FacilityID", "FacilityName", "FacilityType",
             "City", "Country", "Latitude", "Longitude"]].copy()

review["Review_Status"] = "Check city-level coordinates against actual facility"

review.loc[
    review["Latitude"].isna() | review["Longitude"].isna(),
    "Review_Status"
] = "Missing coordinates"

review.to_csv(OUTPUT_FILE, index=False)

print("FACILITY LOCATION REVIEW")
print("------------------------")
print("Total facilities:", len(df))
print("Duplicate Facility IDs:", len(duplicate_ids))
print("Missing coordinate records:", len(missing_coordinates))
print("Facilities labelled Port:", len(port_review))
print("\nReview file saved:", OUTPUT_FILE)


print("\nPORT FACILITIES FOR MANUAL REVIEW")
print("--------------------------------")

print(
    port_review[
        ["FacilityID", "FacilityName", "City", "Country"]
    ].to_string(index=False)
)
