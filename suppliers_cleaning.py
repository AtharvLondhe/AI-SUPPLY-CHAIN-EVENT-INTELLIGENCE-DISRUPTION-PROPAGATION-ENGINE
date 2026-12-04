import pandas as pd

# Load Components CSV
df = pd.read_csv("../Data1/components.csv")

# Load Supplier CSV
suppliers_df = pd.read_csv("../Data1/suppliers.csv")

# Display Components information
print("Components Columns:")
print(df.columns.tolist())

# Display Supplier information
print("\nSupplier Columns:")
print(suppliers_df.columns.tolist())


# Check SupplierID relationship

unmatched = df[
    ~df['SupplierID'].isin(suppliers_df['SupplierID'])
]

print("\nUnmatched Component Records:")
print(unmatched[['PartNumber', 'SupplierID']])

print("\nTotal Unmatched Records:")
print(len(unmatched))


# Numerical Data Summary
print("\nUnit Cost Summary:")
print(df['UnitCostUSD'].describe())

print("\nStandard Lead Time Summary:")
print(df['StandardLeadTimeDays'].describe())

# Check invalid UnitCostUSD
invalid_cost = df[df['UnitCostUSD'] <= 0]

print("\nInvalid Unit Costs:")
print(invalid_cost[['PartNumber', 'UnitCostUSD']])
print("Total Invalid Costs:", len(invalid_cost))



# Check invalid StandardLeadTimeDays
invalid_leadtime = df[df['StandardLeadTimeDays'] <= 0]

print("\nInvalid Lead Times:")
print(invalid_leadtime[['PartNumber', 'StandardLeadTimeDays']])
print("Total Invalid Lead Times:", len(invalid_leadtime))



# Check Criticality values

print("\nCriticality Distribution:")
print(df['Criticality'].value_counts(dropna=False))

# Check invalid Criticality values
valid_criticality = ['Critical', 'High', 'Medium', 'Low']

invalid_criticality = df[
    ~df['Criticality'].isin(valid_criticality)
]

print("\nInvalid Criticality Records:")
print(invalid_criticality[['PartNumber', 'Criticality']])

print("Total Invalid Criticality:", len(invalid_criticality))



# Check ApprovedAlternativeAvailable

print("\nAlternative Availability Distribution:")
print(df['ApprovedAlternativeAvailable'].value_counts(dropna=False))

# Check invalid values
valid_values = ['Yes', 'No']

invalid_alternatives = df[
    ~df['ApprovedAlternativeAvailable'].isin(valid_values)
]

print("\nInvalid Alternative Records:")
print(invalid_alternatives[
    ['PartNumber', 'ApprovedAlternativeAvailable']
])

print("Total Invalid Alternatives:", len(invalid_alternatives))



# Check Category distribution

print("\nCategory Distribution:")
print(df['Category'].value_counts(dropna=False))

# Check missing or blank categories
invalid_category = df[
    df['Category'].isna() |
    (df['Category'].str.strip() == '')
]

print("\nMissing or Blank Categories:")
print(invalid_category[['PartNumber', 'Category']])

print("Total Invalid Categories:", len(invalid_category))



# Check unwanted leading/trailing spaces

text_columns = [
    'PartNumber',
    'ComponentName',
    'Category',
    'SupplierID',
    'Criticality',
    'ApprovedAlternativeAvailable'
]

for col in text_columns:
    spaces = df[
        df[col].notna() &
        (df[col] != df[col].str.strip())
    ]

    print(f"\nExtra spaces in {col}: {len(spaces)}")



    # Check complete duplicate records

duplicate_rows = df[df.duplicated(keep=False)]

print("\nComplete Duplicate Records:")
print(duplicate_rows)

print("Total Duplicate Rows:", len(duplicate_rows))



# Check data types

print("\nColumn Data Types:")
print(df.dtypes)

# Check numerical columns
print("\nNumerical Column Summary:")
print(df[['UnitCostUSD', 'StandardLeadTimeDays']].describe())





# Export cleaned suppliers data

df.to_csv("../Data1/suppliers_cleaned.csv", index=False)

print("Clean Suppliers CSV exported successfully!")
print("Total Records Exported:", len(df))