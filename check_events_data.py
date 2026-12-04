import pandas as pd

df = pd.read_csv("events.csv")

print("Dataset Shape:", df.shape)

print("\nColumn Names:")
print(df.columns.tolist())

print("\nFirst 5 Records:")
print(df.head())

print("\nEvent Type Distribution:")
print(df["EventType"].value_counts())