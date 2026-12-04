import pandas as pd
from pathlib import Path

# Find Data1 folder
BASE_DIR = Path(__file__).resolve().parent

# Load facilities data
df = pd.read_csv(BASE_DIR / "facilities.csv")

# Extract unique facility names
facilities = (
    df["FacilityName"]
    .dropna()
    .astype(str)
    .unique()
    .tolist()
)

# Display first 10 facility names
print("Available Facility Names:")
print(facilities[:10])

# Sample event
text = """
Production disruption reported at Taipei Distribution Center 001.
A transportation delay affected San Jose Distribution Center 002.
Penang Assembly Plant 003 reported a manufacturing issue.
"""

print("\nExtracted Facilities:")

for facility in facilities:
    if facility.strip().lower() in text.lower():
        print(facility, "---> FACILITY")

#Blank output expected hai kyunki sample text mein CSV ke actual names nahi the.








