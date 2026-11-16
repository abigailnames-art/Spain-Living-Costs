
import pandas as pd
from scipy.stats import spearmanr

# ============================================================
# 1. LOAD DATA
# ============================================================

df = pd.read_csv("Data/Clean/master_city_data.csv")
final = pd.read_csv("Data/Clean/city_scores_final.csv")

# Identify columns automatically
employment_ratio = next(
    c for c in df.columns
    if c.startswith("Ratio of employed between 20-64")
    and c.endswith("_Average")
)

education = next(
    c for c in df.columns
    if c.startswith("Proportion of population aged 25-64")
    and c.endswith("_Average")
)

# ============================================================
# 2. DEFINE INDICATORS
# ============================================================

affordability = {
    "Average disposable annual income per person (Euros)_Average": {
        "higher": True,
        "weight": 0.50,
    },
    "Average monthly rent (Euros)_Average": {
        "higher": False,
        "weight": 0.25,
    },
    "Average home price (Euros)_Average": {
        "higher": False,
        "weight": 0.25,
    },
}

other_categories = {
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

# ============================================================
# 3. REBUILD WINSORIZED INDICATOR SCORES
#    Bounds calculated using all 112 cities
# ============================================================

scores = pd.DataFrame({"City": df["City"]})

all_indicators = {
    **{
        column: settings["higher"]
        for column, settings in affordability.items()
    },
    **{
        column: higher
        for indicators in other_categories.values()
        for column, higher in indicators.items()
    },
}

for column, higher_is_better in all_indicators.items():

    values = df[column]

    q1 = values.quantile(0.25)
    q3 = values.quantile(0.75)
    iqr = q3 - q1

    lower_cap = q1 - 1.5 * iqr
    upper_cap = q3 + 1.5 * iqr

    capped = values.clip(lower=lower_cap, upper=upper_cap)

    minimum = capped.min()
    maximum = capped.max()

    if pd.isna(minimum) or pd.isna(maximum):
        normalized = pd.Series(float("nan"), index=df.index)
    elif maximum == minimum:
        normalized = pd.Series(50.0, index=df.index)
    else:
        normalized = (capped - minimum) / (maximum - minimum) * 100

    if not higher_is_better:
        normalized = 100 - normalized

    scores[f"{column}_Score"] = normalized

# ============================================================
# 4. MODEL A: REDISTRIBUTE MISSING AFFORDABILITY WEIGHTS
# ============================================================

affordability_columns = [
    f"{column}_Score" for column in affordability
]

weighted_total = pd.Series(0.0, index=df.index)
available_weight = pd.Series(0.0, index=df.index)

for column, settings in affordability.items():

    score_column = f"{column}_Score"
    weight = settings["weight"]

    available = scores[score_column].notna()

    weighted_total += scores[score_column].fillna(0) * weight
    available_weight += available.astype(float) * weight

model_a_affordability = (
    weighted_total / available_weight
).where(available_weight > 0)


# ============================================================
# 5. MODEL B: REQUIRE ALL THREE INDICATORS
#    Keep the same 50/25/25 weights as Model A
# ============================================================

all_three_available = (
    scores[affordability_columns].notna().all(axis=1)
)

model_b_affordability = weighted_total.where(
    all_three_available
)


# ============================================================
# 6. CALCULATE EMPLOYMENT AND QUALITY OF LIFE
# ============================================================

category_scores = {}

for category, indicators in other_categories.items():

    columns = [
        f"{column}_Score" for column in indicators
    ]

    available_count = scores[columns].notna().sum(axis=1)
    minimum_required = (len(columns) + 1) // 2

    category_scores[category] = (
        scores[columns].mean(axis=1)
        .where(available_count >= minimum_required)
    )

# ============================================================
# 7. CALCULATE OVERALL SCORES
# ============================================================

def calculate_overall(affordability_score):

    return (
        affordability_score * 0.40
        + category_scores["Employment"] * 0.30
        + category_scores["Quality of Life"] * 0.30
    ).where(
        affordability_score.notna()
        & category_scores["Employment"].notna()
        & category_scores["Quality of Life"].notna()
    )


model_a = pd.DataFrame({
    "City": df["City"],
    "Affordability_Score": model_a_affordability,
    "Overall_Score": calculate_overall(model_a_affordability),
})

model_b = pd.DataFrame({
    "City": df["City"],
    "Affordability_Score": model_b_affordability,
    "Overall_Score": calculate_overall(model_b_affordability),
})

for model in [model_a, model_b]:
    model["Rank"] = model["Overall_Score"].rank(
        ascending=False,
        method="min"
    )

# ============================================================
# 8. COMPARE MODELS
# ============================================================

print("\nMISSING RENT TREATMENT EXPERIMENT")
print("=" * 60)

print("\nELIGIBILITY")
print("-" * 60)

print(f"Total cities: {len(df)}")
print("Cities with rent data:", df["Average monthly rent (Euros)_Average"].notna().sum())
print(f"Model A ranked cities: {model_a['Overall_Score'].notna().sum()}")
print(f"Model B ranked cities: {model_b['Overall_Score'].notna().sum()}")

# Compare cities ranked by both models
comparison = model_a.merge(
    model_b,
    on="City",
    suffixes=("_A", "_B")
)

common = comparison.dropna(
    subset=["Overall_Score_A", "Overall_Score_B"]
).copy()

print("\nRANK CORRELATION")
print("-" * 60)

correlation = spearmanr(
    common["Rank_A"],
    common["Rank_B"]
).statistic

print(f"Cities compared in both models: {len(common)}")
print(f"Spearman correlation: {correlation:.4f}")

# Compare top 15
print("\nMODEL A: REDISTRIBUTE MISSING WEIGHTS")
print("-" * 60)

print(
    model_a.dropna(subset=["Overall_Score"])
    .sort_values("Rank")[
        ["City", "Affordability_Score", "Overall_Score", "Rank"]
    ].head(15).round(2).to_string(index=False)
)

print("\nMODEL B: REQUIRE ALL THREE INDICATORS")
print("-" * 60)

print(
    model_b.dropna(subset=["Overall_Score"])
    .sort_values("Rank")[
        ["City", "Affordability_Score", "Overall_Score", "Rank"]
    ].head(15).round(2).to_string(index=False)
)

# Show differences for cities with missing rent
rent_column = "Average monthly rent (Euros)_Average"

missing_rent = df.loc[
    df[rent_column].isna(), ["City"]
]

missing_comparison = missing_rent.merge(
    comparison,
    on="City"
)

print("\nCITIES MISSING RENT DATA")
print("-" * 60)

print(
    missing_comparison[
        [
            "City",
            "Affordability_Score_A",
            "Affordability_Score_B",
            "Overall_Score_A",
            "Overall_Score_B",
            "Rank_A",
            "Rank_B",
        ]
    ].round(2).to_string(index=False)
)

# Compare against the actual final scoring file
final_comparison = model_a.merge(
    final[["City", "Overall_Score", "Overall_Rank"]],
    on="City",
    suffixes=("_experiment", "_final")
)

valid = final_comparison.dropna(
    subset=["Overall_Score_experiment", "Overall_Score_final"]
)

print("\nMODEL A VALIDATION AGAINST FINAL MODEL")
print("-" * 60)
print(
    "Maximum score difference:",
    (
        valid["Overall_Score_experiment"]
        - valid["Overall_Score_final"]
    ).abs().max()
)

print("\nExperiment complete. No project data files were modified.")
