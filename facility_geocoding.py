import pandas as pd
from geopy.geocoders import Nominatim
import time

# 1. Load Facility CSV
df = pd.read_csv("../Data1/facilities.csv")

print("Total Facilities:", len(df))

# 2. Initialize Geocoder
geolocator = Nominatim(
    user_agent="supply_chain_facility_geocoding_prince"
)

# 3. Store original coordinates
df["OriginalLatitude"] = df["Latitude"]
df["OriginalLongitude"] = df["Longitude"]

# 4. Create location cache
location_cache = {}

# 5. Geocode unique City and Country combinations
unique_locations = df[["City", "Country"]].drop_duplicates()

for index, row in unique_locations.iterrows():

    city = str(row["City"]).strip()
    country = str(row["Country"]).strip()

    query = f"{city}, {country}"

    try:
        print("Geocoding:", query)

        location = geolocator.geocode(
            query,
            timeout=15
        )

        if location:
            location_cache[(city, country)] = (
                location.latitude,
                location.longitude,
                location.address
            )
        else:
            location_cache[(city, country)] = None

        # Respect Nominatim request limit
        time.sleep(1.1)

    except Exception as e:
        print("Error:", query, e)
        location_cache[(city, country)] = None

# 6. Add geocoded coordinates to dataframe
df["GeocodedLatitude"] = df.apply(
    lambda row: (
        location_cache.get(
            (str(row["City"]).strip(), str(row["Country"]).strip())
        )[0]
        if location_cache.get(
            (str(row["City"]).strip(), str(row["Country"]).strip())
        ) is not None
        else None
    ),
    axis=1
)

df["GeocodedLongitude"] = df.apply(
    lambda row: (
        location_cache.get(
            (str(row["City"]).strip(), str(row["Country"]).strip())
        )[1]
        if location_cache.get(
            (str(row["City"]).strip(), str(row["Country"]).strip())
        ) is not None
        else None
    ),
    axis=1
)

# Add geocoded address
df["GeocodedAddress"] = df.apply(
    lambda row: (
        location_cache.get(
            (str(row["City"]).strip(), str(row["Country"]).strip())
        )[2]
        if location_cache.get(
            (str(row["City"]).strip(), str(row["Country"]).strip())
        ) is not None
        else None
    ),
    axis=1
)
# 7. Add geocoding status
df["GeocodingStatus"] = df.apply(
    lambda row: (
        "Success"
        if pd.notna(row["GeocodedLatitude"])
        and pd.notna(row["GeocodedLongitude"])
        else "Not Found"
    ),
    axis=1
)

# 8. Export cleaned data
df.to_csv("../Data1/facilities_geocoded.csv", index=False)

# 9. Display summary
print("\nGeocoding Summary:")
print(df["GeocodingStatus"].value_counts())

print("\nGeocoding completed!")
print("Output saved: facilities_geocoded.csv")



print("\nGeocoding Status:")
print(df["GeocodingStatus"].value_counts())

print("\nMissing Geocoded Coordinates:")
print(df[["GeocodedLatitude", "GeocodedLongitude"]].isnull().sum())

print("\nSample Geocoded Data:")
print(
    df[[
        "FacilityID",
        "City",
        "Country",
        "Latitude",
        "Longitude",
        "GeocodedLatitude",
        "GeocodedLongitude",
        "GeocodedAddress"
    ]].head(10)
)


print(df["GeocodingStatus"].value_counts())


print(
    df[["GeocodedLatitude", "GeocodedLongitude"]]
    .isnull()
    .sum()
)


print("\nGeocoded Addresses:")
print(
    df[[
        "FacilityID",
        "City",
        "Country",
        "GeocodedLatitude",
        "GeocodedLongitude",
         "GeocodedAddress"
    ]].head(20).to_string(index=False)
)


#Complete 150 facilities verify
print("Total Facilities:", len(df))

print("\nMissing Addresses:")
print(df["GeocodedAddress"].isnull().sum())

print("\nUnique City-Country Combinations:")
print(
    df[["City", "Country", "GeocodedAddress"]]
    .drop_duplicates()
    .to_string(index=False)
)

#Final missing-address check
print("Total Facilities:", len(df))

print("Missing Geocoded Addresses:",
      df["GeocodedAddress"].isnull().sum())

print("Empty Geocoded Addresses:",
      df["GeocodedAddress"].astype(str).str.strip().eq("").sum())