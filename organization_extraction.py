import pandas as pd
from pathlib import Path

# Find Data1 folder
BASE_DIR = Path(__file__).resolve().parent

# Load supplier data
df = pd.read_csv(BASE_DIR / "suppliers.csv")

# Get unique supplier names
suppliers = df["SupplierName"].dropna().unique().tolist()
print("Available Supplier Names:")
print(suppliers[:10])

# Sample event
text = """
Vertex Electronics 001 reported a production disruption.
Delta Power Systems 002 delayed the delivery of components.
Prime Memory 003 is facing a supply chain disruption.
"""

print("Extracted Organizations:")

for supplier in suppliers:
    if supplier.lower() in text.lower():
        print(supplier, "---> SUPPLIER")




