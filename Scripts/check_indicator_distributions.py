
import pandas as pd
from pathlib import Path

# Load master dataset
project_root = Path(__file__).resolve().parents[1]
data_path = project_root / "Data" / "Clean" / "master_city_data.csv"

df = pd.read_csv(data_path)

# Indicators used in the affordability model
indicators = {
    "Income": "Average disposable annual income per person (Euros)_Average",
    "Rent": "Average monthly rent (Euros)_Average",
    "Home Price": "Average home price (Euros)_Average",
}

print("INDICATOR DISTRIBUTION ANALYSIS")
print("=" * 70)

for label, column in indicators.items():
    data = df[["City", column]].dropna().copy()
    values = data[column]

    print(f"\n{label.upper()}")
    print("-" * 70)

    print(f"Cities included: {len(data)}")
    print(f"Minimum: {values.min():,.2f}")
    print(f"25th percentile: {values.quantile(0.25):,.2f}")
    print(f"Median: {values.median():,.2f}")
    print(f"Mean: {values.mean():,.2f}")
    print(f"75th percentile: {values.quantile(0.75):,.2f}")
    print(f"Maximum: {values.max():,.2f}")
    print(f"Standard deviation: {values.std():,.2f}")

    print("\nFive lowest:")
    print(data.nsmallest(5, column).to_string(index=False))

    print("\nFive highest:")
    print(data.nlargest(5, column).to_string(index=False))
