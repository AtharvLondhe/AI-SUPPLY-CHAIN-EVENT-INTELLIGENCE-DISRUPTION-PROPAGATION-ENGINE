import pandas as pd

df = pd.read_csv("../Data1/components.csv")

print("First 5 Records:")
print(df.head())

print("Dataset Shape:")
print(df.shape)

print("Column Names:")
print(df.columns.tolist())



# Check missing values
print("\nMissing Values:")
print(df.isnull().sum())

# Check total missing values
print("\nTotal Missing Values:")
print(df.isnull().sum().sum())



# Check duplicate PartNumber
print("\nDuplicate PartNumbers:")
print(df[df.duplicated(subset=['PartNumber'], keep=False)])

# Count duplicate PartNumbers
print("\nTotal Duplicate PartNumbers:")
print(df['PartNumber'].duplicated().sum())



# Export cleaned Components data

df.to_csv("../Data1/components_cleaned.csv", index=False)

print("\nClean Components CSV exported successfully!")
print("Total Records Exported:", len(df))