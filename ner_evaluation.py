import pandas as pd
from sklearn.metrics import classification_report

# Manually verified Ground Truth
data = {
    "Entity": [
        "Vertex Electronics 001",
        "Taipei Distribution Center 001",
        "Taipei",
        "Noida",
        "Samsung"
    ],

    "Actual_Label": [
        "SUPPLIER",
        "FACILITY",
        "CITY",
        "CITY",
        "SUPPLIER"
    ],

    "Predicted_Label": [
        "SUPPLIER",
        "FACILITY",
        "CITY",
        "CITY",
        "O"
    ]
}

df = pd.DataFrame(data)

print("NER Evaluation Dataset:")
print(df)

print("\nNER Classification Report:")

print(
    classification_report(
        df["Actual_Label"],
        df["Predicted_Label"],
        zero_division=0
    )
)