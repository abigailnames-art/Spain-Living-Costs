
import pandas as pd

# Load the master dataset and current scoring results
df = pd.read_csv("Data/Clean/master_city_data.csv")
current_scores = pd.read_csv("Data/Clean/city_scores.csv")

# Merge existing employment and quality-of-life scores
df = df.merge(
    current_scores[["City", "Employment_Score", "Quality of Life_Score"]],
    on="City",
    how="left"
)

# Identify affordability indicators
income = "Average disposable annual income per person (Euros)_Average"
rent = "Average monthly rent (Euros)_Average"
home_price = "Average home price (Euros)_Average"

# Normalize indicators to a 0-100 scale
def normalize(series, higher_is_better):
    minimum = series.min()
    maximum = series.max()

    if pd.isna(minimum) or pd.isna(maximum):
        return pd.Series(float("nan"), index=series.index)

    if maximum == minimum:
        return pd.Series(50.0, index=series.index)

    scores = (series - minimum) / (maximum - minimum) * 100

    if not higher_is_better:
        scores = 100 - scores

    return scores


# Calculate individual affordability indicator scores
df["Income_Score"] = normalize(df[income], True)
df["Rent_Score"] = normalize(df[rent], False)
df["Home_Price_Score"] = normalize(df[home_price], False)


# MODEL A: Current approach
# Income, rent, and home prices contribute equally
model_a_scores = df[
    ["Income_Score", "Rent_Score", "Home_Price_Score"]
]

df["Model_A_Affordability"] = (
    model_a_scores.mean(axis=1)
    .where(model_a_scores.notna().sum(axis=1) >= 2)
)


# MODEL B: Group rent and home prices together
# Income = 50%, housing costs = 50%
df["Housing_Score"] = df[
    ["Rent_Score", "Home_Price_Score"]
].mean(axis=1)

df["Model_B_Affordability"] = (
    df[["Income_Score", "Housing_Score"]]
    .mean(axis=1)
    .where(
        df[["Income_Score", "Housing_Score"]].notna().all(axis=1)
    )
)


# MODEL C: Grouped housing with complete data
# Requires income, rent, and home prices

df["Model_C_Affordability"] = (
    df["Income_Score"] * 0.50
    + df["Housing_Score"] * 0.50
).where(
    df[["Income_Score", "Rent_Score", "Home_Price_Score"]]
    .notna()
    .all(axis=1)
)

# Calculate overall scores using the existing category weights
for model in ["A", "B"]:
    affordability_column = f"Model_{model}_Affordability"

    df[f"Model_{model}_Overall"] = (
        df[affordability_column] * 0.40
        + df["Employment_Score"] * 0.30
        + df["Quality of Life_Score"] * 0.30
    )


# Calculate Model C overall score
df["Model_C_Overall"] = (
    df["Model_C_Affordability"] * 0.40
    + df["Employment_Score"] * 0.30
    + df["Quality of Life_Score"] * 0.30
)

df["Model_C_Rank"] = (
    df["Model_C_Overall"].rank(ascending=False, method="min")
)

# Rank cities under each model
df["Model_A_Rank"] = (
    df["Model_A_Overall"].rank(ascending=False, method="min")
)

df["Model_B_Rank"] = (
    df["Model_B_Overall"].rank(ascending=False, method="min")
)


# Compare results
comparison = df.dropna(
    subset=["Model_A_Overall", "Model_B_Overall"]
).copy()

rank_correlation = comparison["Model_A_Rank"].corr(
    comparison["Model_B_Rank"],
    method="spearman"
)

print("AFFORDABILITY SCORING ALTERNATIVES")
print("=" * 55)

print(f"Cities compared: {len(comparison)}")
print(f"Rank correlation: {rank_correlation:.4f}")

print("\nTOP 10: MODEL A (CURRENT APPROACH)")
print(
    comparison.sort_values("Model_A_Rank")[
        ["City", "Model_A_Affordability",
         "Model_A_Overall", "Model_A_Rank"]
    ].head(10).round(2).to_string(index=False)
)

print("\nTOP 10: MODEL B (GROUPED HOUSING)")
print(
    comparison.sort_values("Model_B_Rank")[
        ["City", "Model_B_Affordability",
         "Model_B_Overall", "Model_B_Rank"]
    ].head(10).round(2).to_string(index=False)
)

print("\nBIGGEST RANK CHANGES")

comparison["Rank_Change"] = (
    comparison["Model_A_Rank"] - comparison["Model_B_Rank"]
)

print(
    comparison.reindex(
        comparison["Rank_Change"].abs().sort_values(ascending=False).index
    )[
        ["City", "Model_A_Rank", "Model_B_Rank", "Rank_Change"]
    ].head(10).to_string(index=False)
)

print("\nExperiment complete!")


print("\nHOUSING INDICATOR COVERAGE")
print("=" * 50)

df["Housing_Coverage"] = (
    df[["Rent_Score", "Home_Price_Score"]]
    .notna()
    .sum(axis=1) / 2 * 100
)

print("Cities with both housing indicators:")
print((df["Housing_Coverage"] == 100).sum())

print("\nCities with only one housing indicator:")
print((df["Housing_Coverage"] == 50).sum())

print("\nCities missing housing information:")
print(
    df.loc[
        df["Housing_Coverage"] == 0,
        ["City"]
    ].to_string(index=False)
)

print("\nCities with incomplete housing data:")
print(
    df.loc[
        df["Housing_Coverage"] < 100,
        ["City", "Housing_Coverage"]
    ].to_string(index=False)
)


print("\nTOP 10: MODEL C (COMPLETE HOUSING DATA)")
print(
    df.dropna(subset=["Model_C_Overall"])
    .sort_values("Model_C_Rank")[
        ["City", "Model_C_Affordability",
         "Model_C_Overall", "Model_C_Rank"]
    ].head(10).round(2).to_string(index=False)
)

print("\nMODEL C CITIES WITH OVERALL SCORES:")
print(df["Model_C_Overall"].notna().sum())


# FAIR COMPARISON: SAME CITIES IN ALL THREE MODELS

common = df.dropna(
    subset=[
        "Income_Score",
        "Rent_Score",
        "Home_Price_Score",
        "Employment_Score",
        "Quality of Life_Score"
    ]
).copy()

for model in ["A", "B", "C"]:
    common[f"Fair_Rank_{model}"] = (
        common[f"Model_{model}_Overall"]
        .rank(ascending=False, method="min")
    )

print("\nFAIR MODEL COMPARISON")
print("=" * 55)
print(f"Cities included in all models: {len(common)}")

print("\nTOP 10 RANKINGS SIDE BY SIDE:")

print(
    common.sort_values("Fair_Rank_A")[
        ["City", "Fair_Rank_A", "Fair_Rank_B", "Fair_Rank_C"]
    ].head(10).to_string(index=False)
)

print("\nRANK CORRELATIONS:")

for model in ["B", "C"]:
    correlation = common["Fair_Rank_A"].corr(
        common[f"Fair_Rank_{model}"],
        method="spearman"
    )
    print(f"Model A vs Model {model}: {correlation:.4f}")
