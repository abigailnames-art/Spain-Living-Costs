
import pandas as pd

file_path = "Data/Clean/master_city_data.csv"
df = pd.read_csv(file_path)

print("MASTER DATA QUALITY REPORT")
print("=" * 40)

print(f"Number of cities: {df['City'].nunique()}")
print(f"Number of columns: {len(df.columns)}")

print("\nMissing values by column:")
missing = df.isna().sum()
missing = missing[missing > 0].sort_values(ascending=False)

if missing.empty:
    print("No missing values.")
else:
    print(missing.to_string())

print("\nSummary statistics:")
print(df.describe().round(2).to_string())

print("\nDuplicate city names:", df["City"].duplicated().sum())

print("\nCITIES WITH MISSING VALUES")
print("=" * 40)

columns_to_check = [
    "Number of annual tourist overnight stays (number)_Average",
    "Average time of journey to work (minutes)_Average",
    "Percentage of commutes to work by public transport (%)_Average",
    "Proportion of journeys to work by foot (percentage)_Average",
    "Land use (%): Urban green space, sports and leisure facilities_Average",
    "Life expectancy at birth (years)_Average",
    "Average monthly rent (Euros)_Average",
]

for column in columns_to_check:
    missing_cities = df.loc[df[column].isna(), "City"].tolist()

    print(f"\n{column}")
    print(f"Missing in {len(missing_cities)} cities:")
    print(", ".join(missing_cities) if missing_cities else "None")
