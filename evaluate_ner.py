
import pandas as pd
from pathlib import Path
from sklearn.metrics import classification_report

BASE_DIR = Path(__file__).resolve().parent

# Load Ground Truth and Predictions
actual = pd.read_csv(BASE_DIR / "ner_ground_truth.csv")
predicted = pd.read_csv(BASE_DIR / "ner_predictions.csv")

# Check duplicate records
print("Ground Truth duplicates:",
      actual.duplicated(["EventID", "Entity"]).sum())

print("Prediction duplicates:",
      predicted.duplicated(["EventID", "Entity"]).sum())

# Merge both datasets
results = pd.merge(
    actual,
    predicted,
    on=["EventID", "Entity"],
    how="outer"
)

# Fill missing labels
results["Actual_Label"] = results["Actual_Label"].fillna("O")
results["Predicted_Label"] = results["Predicted_Label"].fillna("O")

print("\n========== EVALUATION RESULTS ==========")
print(results)

print("\n========== CLASSIFICATION REPORT ==========")

print(classification_report(
    results["Actual_Label"],
    results["Predicted_Label"],
    zero_division=0
))
