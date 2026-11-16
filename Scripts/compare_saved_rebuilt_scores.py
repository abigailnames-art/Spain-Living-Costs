
import pandas as pd

# Load the master dataset and saved scoring results
master = pd.read_csv("Data/Clean/master_city_data.csv")
saved = pd.read_csv("Data/Clean/city_scores.csv")

# Find indicator columns automatically where names have varied
employment_ratio = next(
    c for c in master.columns
    if c.startswith("Ratio of employed between 20-64")
    and c.endswith("_Average")
)

education = next(
    c for c in master.columns
    if c.startswith("Proportion of population aged 25-64")
    and c.endswith("_Average")
)

# Define indicators and whether higher values are better
categories = {
    "Affordability": {
        "Average disposable annual income per person (Euros)_Average": True,
        "Average monthly rent (Euros)_Average": False,
        "Average home price (Euros)_Average": False,
    },
    "Employment": {
        employment_ratio: True,
        "Economic activity rate (Percentage)_Average": True,
        education: True,
    },
    "Quality of Life": {
        "Average time of journey to work (minutes)_Average": False,
        "Percentage of commutes to work by public transport (%)_Average": True,
        "Proportion of journeys to work by foot (percentage)_Average": True,
        "Land use (%): Urban green space, sports and leisure facilities_Average": True,
        "Life expectancy at birth (years)_Average": True,
        "Total criminal offences (Per 1000 people)_Average": False,
    },
}

# Rebuild indicator scores using original min-max normalization
rebuilt = master[["City"]].copy()

for category, indicators in categories.items():
    for column, higher_is_better in indicators.items():
        values = master[column]
        minimum = values.min()
        maximum = values.max()

        if pd.isna(minimum) or pd.isna(maximum):
            score = pd.Series(float("nan"), index=master.index)
        elif maximum == minimum:
            score = pd.Series(50.0, index=master.index)
        else:
            score = (values - minimum) / (maximum - minimum) * 100

            if not higher_is_better:
                score = 100 - score

        rebuilt[f"{column}_Score"] = score

# Rebuild category scores using the original minimum coverage rule
for category, indicators in categories.items():
    score_columns = [
        f"{column}_Score" for column in indicators
    ]

    available = rebuilt[score_columns].notna().sum(axis=1)
    minimum_required = (len(score_columns) + 1) // 2

    rebuilt[f"{category}_Score"] = (
        rebuilt[score_columns].mean(axis=1)
        .where(available >= minimum_required)
    )

# Rebuild overall scores using original category weights
rebuilt["Overall_Score"] = (
    rebuilt["Affordability_Score"] * 0.40
    + rebuilt["Employment_Score"] * 0.30
    + rebuilt["Quality of Life_Score"] * 0.30
).where(
    rebuilt[
        [
            "Affordability_Score",
            "Employment_Score",
            "Quality of Life_Score",
        ]
    ].notna().all(axis=1)
)

# Merge saved and rebuilt results
comparison = saved.merge(
    rebuilt,
    on="City",
    suffixes=("_saved", "_rebuilt")
)

# Compare category and overall scores
score_columns = [
    "Affordability_Score",
    "Employment_Score",
    "Quality of Life_Score",
    "Overall_Score",
]

print("\nSAVED MODEL VS REBUILT ORIGINAL MODEL")
print("=" * 55)

for column in score_columns:
    saved_col = f"{column}_saved"
    rebuilt_col = f"{column}_rebuilt"

    valid = comparison[[saved_col, rebuilt_col]].dropna()

    correlation = valid[saved_col].corr(valid[rebuilt_col])
    differences = (valid[saved_col] - valid[rebuilt_col]).abs()

    print(f"\n{column}")
    print(f"Cities compared: {len(valid)}")
    print(f"Correlation: {correlation:.6f}")
    print(f"Maximum absolute difference: {differences.max():.8f}")
    print(f"Mean absolute difference: {differences.mean():.8f}")

# Show cities with the largest overall score differences
comparison["Overall_Difference"] = (
    comparison["Overall_Score_saved"]
    - comparison["Overall_Score_rebuilt"]
).abs()

print("\nLARGEST OVERALL SCORE DIFFERENCES")
print(
    comparison.nlargest(10, "Overall_Difference")[
        [
            "City",
            "Overall_Score_saved",
            "Overall_Score_rebuilt",
            "Overall_Difference",
        ]
    ].round(6).to_string(index=False)
)

print("\nDiagnostic complete.")
