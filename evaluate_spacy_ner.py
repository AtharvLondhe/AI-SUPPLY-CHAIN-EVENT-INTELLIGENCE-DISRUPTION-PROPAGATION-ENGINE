
import pandas as pd
from pathlib import Path
from sklearn.metrics import classification_report

BASE_DIR = Path(__file__).resolve().parent

actual = pd.read_csv(BASE_DIR / "ner_ground_truth.csv")
predicted = pd.read_csv(BASE_DIR / "spacy_ner_predictions.csv")
facilities = pd.read_csv(BASE_DIR / "facilities.csv")

# Master location lists
cities = set(
    facilities["City"].dropna().str.strip().str.lower()
)

countries = set(
    facilities["Country"].dropna().str.strip().str.lower()
)

# Convert spaCy labels using master location data
def map_entity_label(row):

    entity = str(row["Entity"]).strip().lower()
    label = row["Predicted_Label"]

    if label in ["GPE", "LOC"]:

        if entity in cities:
         return "CITY"

        if entity in countries:
         return "COUNTRY"

    return "O"

predicted["Predicted_Label"] = predicted.apply(
    map_entity_label,
    axis=1
)


print("Ground Truth duplicates:",
      actual.duplicated(["EventID", "Entity"]).sum())

print("Prediction duplicates:",
      predicted.duplicated(["EventID", "Entity"]).sum())


results = pd.merge(
    actual,
    predicted,
    on=["EventID", "Entity"],
    how="outer"
)

results["Actual_Label"] = results["Actual_Label"].fillna("O")
results["Predicted_Label"] = results["Predicted_Label"].fillna("O")

print("========== IMPROVED SPACY NER EVALUATION ==========")
print(results.to_string(index=False))

print("\n========== CLASSIFICATION REPORT ==========")

print(classification_report(
    results["Actual_Label"],
    results["Predicted_Label"],
    zero_division=0
))

results.to_csv(
    BASE_DIR / "spacy_ner_evaluation_report.csv",
    index=False
)

print("\nEvaluation report saved successfully!")
