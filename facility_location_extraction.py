import pandas as pd
import spacy
from pathlib import Path

# Load spaCy model
nlp = spacy.load("en_core_web_sm")

# Find Data1 folder
BASE_DIR = Path(__file__).resolve().parent

# Load facilities data
df = pd.read_csv(BASE_DIR / "facilities.csv")

# Create unique city and country lists
cities = df["City"].dropna().unique().tolist()
countries = df["Country"].dropna().unique().tolist()

# Sample event
text = """
Samsung factory in Noida faced a transportation delay.
Heavy flooding affected a manufacturing facility in Tokyo.
"""

doc = nlp(text)

print("Extracted Locations:")

for city in cities:
    if city.lower() in text.lower():
        print(city, "---> CITY")

for country in countries:
    if country.lower() in text.lower():
        print(country, "---> COUNTRY")