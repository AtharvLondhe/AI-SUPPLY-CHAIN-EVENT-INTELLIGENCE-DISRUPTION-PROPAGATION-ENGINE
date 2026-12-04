import pandas as pd
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent

# Load datasets
events_df = pd.read_csv(BASE_DIR / "events.csv")
facilities_df = pd.read_csv(BASE_DIR / "facilities.csv")

# Master lists
cities = facilities_df["City"].dropna().unique().tolist()
countries = facilities_df["Country"].dropna().unique().tolist()

# First 150 events
test_events = events_df.head(150)


predictions = []

for _, row in test_events.iterrows():

    text = str(row["RawEventText"])

    # City extraction
    matched_cities = []

    for city in cities:
        if city.lower() in text.lower():
            matched_cities.append(city)

            predictions.append({
                "EventID": row["EventID"],
                "Entity": city,
                "Predicted_Label": "CITY"
            })

    # Country extraction
    for country in countries:
        if country.lower() in text.lower():

            # Skip if same entity is already identified as CITY
            if country.lower() in [c.lower() for c in matched_cities]:
                continue

            predictions.append({
                "EventID": row["EventID"],
                "Entity": country,
                "Predicted_Label": "COUNTRY"
            })
            
prediction_df = pd.DataFrame(predictions)

# Check events having multiple predicted entities
entity_counts = prediction_df.groupby("EventID").size()

print("\nEvents with Multiple Predictions:")
print(entity_counts[entity_counts > 1])

print("\nDetails of Multiple Predictions:")
print(
    prediction_df[
        prediction_df["EventID"].isin(
            entity_counts[entity_counts > 1].index
        )
    ]
)

prediction_df.to_csv(
    BASE_DIR / "ner_predictions.csv",
    index=False
)

print("NER Predictions Generated!")
print(prediction_df)
print("\nTotal Predictions:", len(prediction_df))