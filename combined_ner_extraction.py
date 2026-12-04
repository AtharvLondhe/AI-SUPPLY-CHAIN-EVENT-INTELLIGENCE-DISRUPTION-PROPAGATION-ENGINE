
import pandas as pd
import spacy
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent

# Load NLP model
nlp = spacy.load("en_core_web_sm")

# Load datasets
suppliers_df = pd.read_csv(BASE_DIR / "suppliers.csv")
facilities_df = pd.read_csv(BASE_DIR / "facilities.csv")

# Create master lists
suppliers = suppliers_df["SupplierName"].dropna().astype(str).unique().tolist()

facilities = facilities_df["FacilityName"].dropna().astype(str).unique().tolist()

cities = facilities_df["City"].dropna().astype(str).unique().tolist()

# Sample event
text = """
Vertex Electronics 001 reported a production disruption.
Taipei Distribution Center 001 faced a transportation delay.
Heavy flooding affected a manufacturing facility in Noida.
"""

doc = nlp(text)

# Store extracted entities
results = []

# Custom supplier extraction
for name in suppliers:
    if name.lower() in text.lower():
        results.append((name, "SUPPLIER"))

# Custom facility extraction
for name in facilities:
    if name.lower() in text.lower():
        results.append((name, "FACILITY"))

# Custom city extraction
for city in cities:
    if city.lower() in text.lower():
        results.append((city, "CITY"))

# Remove duplicate results
results = list(dict.fromkeys(results))

print("========== CLEAN NER RESULTS ==========")

for entity, label in results:
    print(entity, "--->", label)

print("\n========== OTHER SPACY ENTITIES ==========")

# Show only useful spaCy entities not already matched
custom_names = [name.lower() for name, label in results]
custom_names = custom_names + [
    name.lower().replace(" 001", "")
    for name, label in results
    if label == "FACILITY"
]
for ent in doc.ents:
    if ent.text.lower() not in custom_names:
        if ent.label_ in ["ORG", "GPE", "LOC"]:
            print(ent.text, "--->", ent.label_)
