
import pandas as pd
from pathlib import Path

# Current folder path
BASE_DIR = Path(__file__).resolve().parent

# CSV files
files = {
    "Supplier": "suppliers.csv",
    "Facility": "facilities.csv",
    "Components": "components.csv",
    "Products": "products.csv",
    "Shipments": "shipments.csv",
    "Events": "events.csv",
    "Orders": "orders.csv",
    "Dependencies": "dependencies.csv"
}

# Load all CSV files
data = {}

for table_name, file_name in files.items():
    file_path = BASE_DIR / file_name

    try:
        data[table_name] = pd.read_csv(file_path)
        print(f"{table_name}: Successfully loaded - {len(data[table_name])} rows")

    except FileNotFoundError:
        print(f"{table_name}: File not found - {file_name}")

print("\nIngestion process completed.")




print("\n========== DATA VALIDATION ==========")

# Primary ID columns for each table
primary_keys = {
    "Supplier": "SupplierID",
    "Facility": "FacilityID",
    "Components": "PartNumber",
    "Products": "SKU",
    "Shipments": "ShipmentID",
    "Events": "EventID",
    "Orders": "OrderID",
    "Dependencies": "DependencyID"
}

for table_name, df in data.items():

    print(f"\n--- {table_name} ---")

    # Check total rows
    print("Total Rows:", len(df))

    # Check missing values
    missing_values = df.isnull().sum().sum()
    print("Total Missing Values:", missing_values)

    # Check duplicate primary keys
    key_column = primary_keys[table_name]
    duplicate_ids = df[key_column].duplicated().sum()
    print("Duplicate IDs:", duplicate_ids)




print("\n========== DATA CLEANING ==========")

cleaned_data = {}

for table_name, df in data.items():

    # Create a separate copy
    df_clean = df.copy()

    # Remove extra spaces from column names
    df_clean.columns = df_clean.columns.str.strip()

    # Remove leading and trailing spaces from text columns
    for column in df_clean.select_dtypes(include=["object", "str"]).columns:
        df_clean[column] = df_clean[column].str.strip()

    cleaned_data[table_name] = df_clean

    print(f"{table_name}: Cleaning completed")
    
print("\nAll tables cleaned successfully.")




print("\n========== EXPORT CLEANED DATA ==========")

# Create Processed folder
output_folder = BASE_DIR / "Processed"
output_folder.mkdir(exist_ok=True)

# Export all cleaned tables
for table_name, df in cleaned_data.items():

    file_name = f"{table_name.lower()}_cleaned.csv"
    output_path = output_folder / file_name

    df.to_csv(output_path, index=False)

    print(f"{file_name}: Exported successfully")

print("\nAll cleaned files exported successfully.")





print("\n========== FINAL PIPELINE VERIFICATION ==========")

for table_name in cleaned_data:

    file_name = f"{table_name.lower()}_cleaned.csv"
    file_path = output_folder / file_name

    if file_path.exists():

        exported_df = pd.read_csv(file_path)

        print(
            f"{table_name}: "
            f"Original Rows = {len(data[table_name])}, "
            f"Exported Rows = {len(exported_df)}"
        )

    else:
        print(f"{table_name}: Exported file not found!")

print("\nPipeline verification completed.")
