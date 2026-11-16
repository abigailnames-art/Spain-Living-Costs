
import pandas as pd
from pathlib import Path

# Load master dataset
project_root = Path(__file__).resolve().parents[1]
data_path = project_root / "Data" / "Clean" / "master_city_data.csv"

df = pd.read_csv(data_path)

indicators = {
    "Income": "Average disposable annual income per person (Euros)_Average",
    "Rent": "Average monthly rent (Euros)_Average",
    "Home Price": "Average home price (Euros)_Average",
}

print("OUTLIER ANALYSIS (IQR METHOD)")
print("=" * 70)

for label, column in indicators.items():
    data = df[["City", column]].dropna().copy()
    q1 = data[column].quantile(0.25)
    q3 = data[column].quantile(0.75)
    iqr = q3 - q1

    lower_bound = q1 - (1.5 * iqr)
    upper_bound = q3 + (1.5 * iqr)

    outliers = data[
        (data[column] < lower_bound) |
        (data[column] > upper_bound)
    ].sort_values(column)

    print(f"\n{label.upper()}")
    print("-" * 70)
    print(f"Q1: {q1:,.2f}")
    print(f"Q3: {q3:,.2f}")
    print(f"IQR: {iqr:,.2f}")
    print(f"Lower bound: {lower_bound:,.2f}")
    print(f"Upper bound: {upper_bound:,.2f}")
    print(f"Outliers identified: {len(outliers)}")

    if len(outliers) > 0:
        print("\nPotential outliers:")
        print(outliers.to_string(index=False))
    else:
        print("No potential outliers identified.")
