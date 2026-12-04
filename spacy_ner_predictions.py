import pandas as pd
import spacy
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent

# Load spaCy model
nlp = spacy.load("en_core_web_sm")

# Load Events dataset
df = pd.read_csv(BASE_DIR / "events.csv")

# Select first 150 events
test_events = df.head(150)

predictions = []

for _, row in test_events.iterrows():

    event_id = row["EventID"]
    text = str(row["RawEventText"])

    doc = nlp(text)

    for ent in doc.ents:

        if ent.label_ in ["GPE", "LOC", "ORG"]:
            predictions.append({
                "EventID": event_id,
                "Entity": ent.text,
                "Predicted_Label": ent.label_
            })

prediction_df = pd.DataFrame(predictions)

prediction_df.to_csv(
    BASE_DIR / "spacy_ner_predictions.csv",
    index=False
)

print("========== SPACY NER PREDICTIONS ==========")
print(prediction_df.to_string(index=False))

print("\nTotal Predictions:", len(prediction_df))