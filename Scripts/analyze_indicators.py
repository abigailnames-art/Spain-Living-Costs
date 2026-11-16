
import pandas as pd

# Load the master dataset
df = pd.read_csv("Data/Clean/master_city_data.csv")

# Select the indicators used in the scoring model
indicators = [
    "Average disposable annual income per person (Euros)_Average",
    "Average monthly rent (Euros)_Average",
    "Average home price (Euros)_Average",
    "Ratio of employed between 20-64 to economically active population (percentage)_Average",
    "Unemployment rate (percentage)_Average",
    "Economic activity rate (Percentage)_Average",
    "Proportion of population aged 25-64 with ISCED level 5, 6, 7 or 8 as the highest level of education (percentage)_Average",
    "Average time of journey to work (minutes)_Average",
    "Percentage of commutes to work by public transport (%)_Average",
    "Proportion of journeys to work by foot (percentage)_Average",
    "Land use (%): Urban green space, sports and leisure facilities_Average",
    "Life expectancy at birth (years)_Average",
    "Total criminal offences (Per 1000 people)_Average",
]

# Keep only the selected indicators
indicator_data = df[indicators]

# Calculate pairwise correlations
correlations = indicator_data.corr()

# Display the correlation matrix
print("INDICATOR CORRELATION ANALYSIS")
print("=" * 50)
print(f"Number of cities: {len(df)}")
print(f"Number of indicators: {len(indicators)}")

print("\nCorrelation matrix:")
print(correlations.round(2).to_string())

# Find strongly related pairs, excluding self-correlations
print("\nStrong indicator relationships (absolute correlation >= 0.70):")

for i in range(len(indicators)):
    for j in range(i + 1, len(indicators)):
        correlation = correlations.iloc[i, j]

        if pd.notna(correlation) and abs(correlation) >= 0.70:
            print(
                f"{indicators[i]}\n"
                f"  and {indicators[j]}\n"
                f"  Correlation: {correlation:.2f}\n"
            )

print("\nAnalysis complete.")

# Check whether employment ratio and unemployment rate are redundant

employment_column = (
    "Ratio of employed between 20-64 to economically active population (percentage)_Average"
)
unemployment_column = "Unemployment rate (percentage)_Average"

comparison = df[
    ["City", employment_column, unemployment_column]
].dropna().copy()

comparison["Sum_of_Percentages"] = (
    comparison[employment_column] + comparison[unemployment_column]
)

print("\nEMPLOYMENT INDICATOR CHECK")
print("=" * 50)

print(
    "Correlation:",
    comparison[employment_column].corr(comparison[unemployment_column]).round(4)
)

print(
    "Minimum of the two percentages added together:",
    round(comparison["Sum_of_Percentages"].min(), 4)
)
print(
    "Maximum of the two percentages added together:",
    round(comparison["Sum_of_Percentages"].max(), 4)
)

print("\nExample cities:")
print(
    comparison[
        ["City", employment_column, unemployment_column, "Sum_of_Percentages"]
    ].head(10).round(2).to_string(index=False)
)
