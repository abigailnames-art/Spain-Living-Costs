
import pandas as pd
from pathlib import Path

# --------------------------------------------------
# LOAD DATA
# --------------------------------------------------

project_root = Path(__file__).resolve().parents[1]

master_path = project_root / "Data" / "Clean" / "master_city_data.csv"
scores_path = project_root / "Data" / "Clean" / "city_scores.csv"

master = pd.read_csv(master_path)
scores = pd.read_csv(scores_path)

# Affordability indicators
income_col = "Average disposable annual income per person (Euros)_Average"
rent_col = "Average monthly rent (Euros)_Average"
home_col = "Average home price (Euros)_Average"

# --------------------------------------------------
# PREPARE COMMON DATASET
# --------------------------------------------------

df = master[["City", income_col, rent_col, home_col]].merge(
    scores[["City", "Employment_Score", "Quality of Life_Score"]],
    on="City",
    how="inner"
)

# Use only cities with complete data for all indicators
df = df.dropna().copy()

print("WINSORIZATION EXPERIMENT")
print("=" * 70)
print(f"Cities compared: {len(df)}")

# --------------------------------------------------
# NORMALIZATION FUNCTIONS
# --------------------------------------------------

def min_max(series):
    return (series - series.min()) / (series.max() - series.min()) * 100


def percentile_score(series, higher_is_better=True):
    ranks = series.rank(pct=True) * 100

    if not higher_is_better:
        ranks = 100 - ranks

    return ranks


def winsorized_min_max(series, higher_is_better=True):
    q1 = series.quantile(0.25)
    q3 = series.quantile(0.75)
    iqr = q3 - q1

    lower_bound = q1 - 1.5 * iqr
    upper_bound = q3 + 1.5 * iqr

    capped = series.clip(lower=lower_bound, upper=upper_bound)

    return min_max(capped) if higher_is_better else 100 - min_max(capped)


# --------------------------------------------------
# MODEL A: ORIGINAL MIN-MAX
# --------------------------------------------------

income_a = min_max(df[income_col])
rent_a = 100 - min_max(df[rent_col])
home_a = 100 - min_max(df[home_col])

housing_a = (rent_a + home_a) / 2
affordability_a = (income_a * 0.50) + (housing_a * 0.50)

overall_a = (
    affordability_a * 0.40
    + df["Employment_Score"] * 0.30
    + df["Quality of Life_Score"] * 0.30
)

# --------------------------------------------------
# MODEL B: PERCENTILE
# --------------------------------------------------

income_b = percentile_score(df[income_col], higher_is_better=True)
rent_b = percentile_score(df[rent_col], higher_is_better=False)
home_b = percentile_score(df[home_col], higher_is_better=False)

housing_b = (rent_b + home_b) / 2
affordability_b = (income_b * 0.50) + (housing_b * 0.50)

overall_b = (
    affordability_b * 0.40
    + df["Employment_Score"] * 0.30
    + df["Quality of Life_Score"] * 0.30
)

# --------------------------------------------------
# MODEL C: WINSORIZED MIN-MAX
# --------------------------------------------------

income_c = winsorized_min_max(df[income_col], higher_is_better=True)
rent_c = winsorized_min_max(df[rent_col], higher_is_better=False)
home_c = winsorized_min_max(df[home_col], higher_is_better=False)

housing_c = (rent_c + home_c) / 2
affordability_c = (income_c * 0.50) + (housing_c * 0.50)

overall_c = (
    affordability_c * 0.40
    + df["Employment_Score"] * 0.30
    + df["Quality of Life_Score"] * 0.30
)

# --------------------------------------------------
# COMPARE RANKINGS
# --------------------------------------------------

results = pd.DataFrame({
    "City": df["City"],
    "MinMax_Score": overall_a,
    "Percentile_Score": overall_b,
    "Winsorized_Score": overall_c,
})

for column in ["MinMax_Score", "Percentile_Score", "Winsorized_Score"]:
    results[column.replace("_Score", "_Rank")] = (
        results[column].rank(ascending=False, method="min").astype(int)
    )

rank_columns = ["MinMax_Rank", "Percentile_Rank", "Winsorized_Rank"]

print("\nRANK CORRELATIONS")
print("-" * 70)
print(results[rank_columns].corr(method="spearman").round(4))

print("\nTOP 10: ORIGINAL MIN-MAX")
print(results.nsmallest(10, "MinMax_Rank")[
    ["City", "MinMax_Score", "MinMax_Rank"]
].to_string(index=False))

print("\nTOP 10: PERCENTILE")
print(results.nsmallest(10, "Percentile_Rank")[
    ["City", "Percentile_Score", "Percentile_Rank"]
].to_string(index=False))

print("\nTOP 10: WINSORIZED MIN-MAX")
print(results.nsmallest(10, "Winsorized_Rank")[
    ["City", "Winsorized_Score", "Winsorized_Rank"]
].to_string(index=False))

# --------------------------------------------------
# BIGGEST RANK CHANGES
# --------------------------------------------------

results["Winsorized_Change"] = (
    results["MinMax_Rank"] - results["Winsorized_Rank"]
)

print("\nBIGGEST CHANGES: MIN-MAX VS. WINSORIZED")
print("-" * 70)
print(
    results.reindex(
        results["Winsorized_Change"].abs().sort_values(ascending=False).index
    )[["City", "MinMax_Rank", "Winsorized_Rank", "Winsorized_Change"]]
    .head(15)
    .to_string(index=False)
)

# --------------------------------------------------
# SAVE RESULTS
# --------------------------------------------------

output_path = project_root / "Data" / "Clean" / "normalization_comparison.csv"
results.to_csv(output_path, index=False)

print(f"\nResults saved to: {output_path}")
