
import pandas as pd
from geopy.geocoders import Nominatim
from geopy.extra.rate_limiter import RateLimiter
from pathlib import Path

# Project paths
PROJECT_ROOT = Path(__file__).resolve().parent.parent

INPUT_FILE = PROJECT_ROOT / "facilities.csv"
OUTPUT_FILE = PROJECT_ROOT / "Processed" / "facilities_geocoded.csv"

# Load original facilities
facilities = pd.read_csv(INPUT_FILE)

# Initialize geocoder
geolocator = Nominatim(user_agent="supply_chain_location_audit")
geocode = RateLimiter(
    geolocator.geocode,
    min_delay_seconds=1
)

# Create separate coordinate columns
facilities["Geocoded_Latitude"] = None
facilities["Geocoded_Longitude"] = None
facilities["Geocoding_Status"] = "Pending"

# Geocode each unique city and country only once
location_cache = {}

for index, row in facilities.iterrows():
    city = str(row["City"]).strip()
    country = str(row["Country"]).strip()
    location_key = (city, country)

    try:
        if location_key not in location_cache:
            location_cache[location_key] = geocode(
                f"{city}, {country}"
            )

        location = location_cache[location_key]

        if location:
            facilities.at[index, "Geocoded_Latitude"] = location.latitude
            facilities.at[index, "Geocoded_Longitude"] = location.longitude
            facilities.at[index, "Geocoding_Status"] = "Success"
        else:
            facilities.at[index, "Geocoding_Status"] = "Not Found"

    except Exception as error:
        facilities.at[index, "Geocoding_Status"] = "Error"
        print(f"Error for {city}, {country}: {error}")

# Save to a separate file
facilities.to_csv(OUTPUT_FILE, index=False)

print("\nGeocoding completed!")
print(f"Output saved to: {OUTPUT_FILE}")
print("\nGeocoding status:")
print(facilities["Geocoding_Status"].value_counts())
