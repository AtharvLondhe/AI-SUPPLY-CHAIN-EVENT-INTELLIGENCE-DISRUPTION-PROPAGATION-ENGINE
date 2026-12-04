import pandas as pd
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent

# Load Events Dataset
df = pd.read_csv(BASE_DIR / "events.csv")

print("Total Events:", len(df))

print("\nFirst 10 Event Descriptions:\n")

for index, row in df.head(10).iterrows():
    print(f"\nEvent ID: {row['EventID']}")
    print("Description:", row["RawEventText"])




# Country Entity Extraction

facilities_df = pd.read_csv(BASE_DIR / "facilities.csv")

countries = (
    facilities_df["Country"]
    .dropna()
    .astype(str)
    .unique()
    .tolist()
)

print("\n========== COUNTRY EXTRACTION ==========")

for index, row in df.iterrows():
    text = str(row["RawEventText"])

    for country in countries:
        if country.lower() in text.lower():
            print(row["EventID"], "-->", country, "--> COUNTRY")




# City Entity Extraction

cities = (
    facilities_df["City"]
    .dropna()
    .astype(str)
    .unique()
    .tolist()
)

print("\n========== CITY EXTRACTION ==========")

for index, row in df.iterrows():
    text = str(row["RawEventText"])

    for city in cities:
        if city.lower() in text.lower():
            print(row["EventID"], "-->", city, "--> CITY")





# Supplier and Facility Extraction

suppliers_df = pd.read_csv(BASE_DIR / "suppliers.csv")

suppliers = (
    suppliers_df["SupplierName"]
    .dropna()
    .astype(str)
    .unique()
    .tolist()
)

facilities = (
    facilities_df["FacilityName"]
    .dropna()
    .astype(str)
    .unique()
    .tolist()
)

print("\n========== SUPPLIER EXTRACTION ==========")

for _, row in df.iterrows():
    text = str(row["RawEventText"])

    for supplier in suppliers:
        if supplier.lower() in text.lower():
            print(row["EventID"], "-->", supplier, "--> SUPPLIER")

print("\n========== FACILITY EXTRACTION ==========")

for _, row in df.iterrows():
    text = str(row["RawEventText"])

    for facility in facilities:
        if facility.lower() in text.lower():
            print(row["EventID"], "-->", facility, "--> FACILITY")




# Select 30 events for NER evaluation
test_events = df.iloc[120:150]

print("Selected Events:", len(test_events))

for _, row in test_events.iterrows():
    print("\nEvent ID:", row["EventID"])
    print("Event Text:", row["RawEventText"])