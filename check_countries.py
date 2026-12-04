# Confirm karte hain ki facilities.csv mein Country column ke unique values kya hain

import pandas as pd
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent

df = pd.read_csv(BASE_DIR / "facilities.csv")

print("Unique Countries:")
print(sorted(df["Country"].dropna().unique()))