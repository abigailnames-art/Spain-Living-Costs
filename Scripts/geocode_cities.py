
import pandas as pd
from geopy.geocoders import Nominatim
from geopy.extra.rate_limiter import RateLimiter
from pathlib import Path
import time

# Project paths
BASE_DIR = Path(__file__).resolve().parent.parent
INPUT_FILE = BASE_DIR / "Data" / "Clean" / "master_city_data.csv"
OUTPUT_FILE = BASE_DIR / "Data" / "Clean" / "city_coordinates.csv"

# Load city names
df = pd.read_csv(INPUT_FILE)
cities = df["City"].dropna().unique()

print(f"Found {len(cities)} cities.")

# Set up geocoder
geolocator = Nominatim(
    user_agent="spain_living_costs_capstone"
)

geocode = RateLimiter(
    geolocator.geocode,
    min_delay_seconds=1.1,
    max_retries=2,
    error_wait_seconds=5,
    swallow_exceptions=True
)

# Resume from an existing file if available
if OUTPUT_FILE.exists():
    coordinates = pd.read_csv(OUTPUT_FILE)
    completed_cities = set(coordinates["City"])
    print(f"Resuming. Already completed: {len(completed_cities)}")
else:
    coordinates = pd.DataFrame(
        columns=["City", "Latitude", "Longitude", "Matched Location"]
    )
    completed_cities = set()

# Look up each city
for i, city in enumerate(cities, start=1):

    if city in completed_cities:
        continue

    print(f"[{i}/{len(cities)}] Looking up {city}...")

    try:
        location = geocode(
            f"{city}, Spain",
            country_codes="es",
            exactly_one=True
        )

        if location:
            new_row = {
                "City": city,
                "Latitude": location.latitude,
                "Longitude": location.longitude,
                "Matched Location": location.address
            }

            print(f"  Found: {location.latitude}, {location.longitude}")

        else:
            new_row = {
                "City": city,
                "Latitude": None,
                "Longitude": None,
                "Matched Location": "Not found"
            }

            print("  No match found.")

    except Exception as error:
        print(f"  Error: {error}")
        new_row = {
            "City": city,
            "Latitude": None,
            "Longitude": None,
            "Matched Location": "Error"
        }

    coordinates = pd.concat(
        [coordinates, pd.DataFrame([new_row])],
        ignore_index=True
    )

    # Save after every lookup
    coordinates.to_csv(OUTPUT_FILE, index=False)

print("\nGeocoding complete!")

# Summary
successful = coordinates["Latitude"].notna().sum()
unsuccessful = len(coordinates) - successful

print(f"Total cities: {len(coordinates)}")
print(f"Successfully matched: {successful}")
print(f"Unmatched: {unsuccessful}")
print(f"Saved to: {OUTPUT_FILE}")
