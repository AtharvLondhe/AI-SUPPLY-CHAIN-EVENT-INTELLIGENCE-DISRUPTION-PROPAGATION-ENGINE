
import pandas as pd
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent

INPUT_FILE = BASE_DIR / "facilities_validated.csv"
OUTPUT_FILE = BASE_DIR / "port_facility_review.csv"

df = pd.read_csv(INPUT_FILE)

# Select facilities labelled Port
ports = df[
    df["FacilityType"].astype(str).str.lower() == "port"
].copy()

# Add manual review columns
ports["Geographic_Review"] = "Pending"
ports["Verified_Port"] = "Pending"
ports["Review_Notes"] = "Check actual facility location and type"

# Export review dataset
ports.to_csv(OUTPUT_FILE, index=False)

print("PORT REVIEW REPORT")
print("------------------")
print("Total port-labelled facilities:", len(ports))
print("Pending manual verification:", len(ports))
print("Report saved:", OUTPUT_FILE)
