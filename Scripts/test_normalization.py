
import pandas as pd

# Load master dataset
df = pd.read_csv("Data/Clean/master_city_data.csv")

# Select the affordability indicators
income = "Average disposable annual income per person (Euros)_Average"
rent = "Average monthly rent (Euros)_Average"
home_price = "Average home price (Euros)_Average"

# Select the employment and quality-of-life scores
current_scores = pd.read_csv("Data/Clean/city_scores.csv")

df = df.merge(
    current_scores[
        ["City", "Employment_Score", "Quality of Life_Score"]
    ],
    on="City",
    how="left"
)

# Keep cities with complete data for all five required measures
required_columns = [
    income,
    rent,
    home_price,
    "Employment_Score",
    "Quality of Life_Score"
]

df = df.dropna(subset=required_columns).copy()

# Normalize using min-max scaling
def min_max(series, higher_is_better):
    result = (
        (series - series.min()) /
        (series.max() - series.min()) * 100
    )

    if not higher_is_better:
        result = 100 - result

    return result


# Normalize using percentile ranking
def percentile_score(series, higher_is_better):
    result = series.rank(pct=True) * 100

    if not higher_is_better:
        result = 100 - result

    return result


# Calculate affordability scores for both methods
for method, function in [
    ("MinMax", min_max),
    ("Percentile", percentile_score)
]:
    df[f"{method}_Income"] = function(df[income], True)
    df[f"{method}_Rent"] = function(df[rent], False)
    df[f"{method}_Home"] = function(df[home_price], False)

    # Income = 50%, housing = 50%
    df[f"{method}_Housing"] = df[
        [f"{method}_Rent", f"{method}_Home"]
    ].mean(axis=1)

    df[f"{method}_Affordability"] = (
        df[f"{method}_Income"] * 0.50
        + df[f"{method}_Housing"] * 0.50
    )

    # Overall score: 40% affordability,
    # 30% employment, 30% quality of life
    df[f"{method}_Overall"] = (
        df[f"{method}_Affordability"] * 0.40
        + df["Employment_Score"] * 0.30
        + df["Quality of Life_Score"] * 0.30
    )

    df[f"{method}_Rank"] = (
        df[f"{method}_Overall"].rank(
            ascending=False,
            method="min"
        )
    )


# Compare rankings
correlation = df["MinMax_Rank"].corr(
    df["Percentile_Rank"],
    method="spearman"
)

print("NORMALIZATION METHOD COMPARISON")
print("=" * 55)

print(f"Cities compared: {len(df)}")
print(f"Rank correlation: {correlation:.4f}")

print("\nTOP 10: MIN-MAX NORMALIZATION")
print(
    df.sort_values("MinMax_Rank")[
        ["City", "MinMax_Affordability",
         "MinMax_Overall", "MinMax_Rank"]
    ].head(10).round(2).to_string(index=False)
)

print("\nTOP 10: PERCENTILE NORMALIZATION")
print(
    df.sort_values("Percentile_Rank")[
        ["City", "Percentile_Affordability",
         "Percentile_Overall", "Percentile_Rank"]
    ].head(10).round(2).to_string(index=False)
)

# Identify cities with the biggest ranking changes
df["Rank_Change"] = (
    df["MinMax_Rank"] - df["Percentile_Rank"]
)

print("\nBIGGEST RANK CHANGES")
print(
    df.reindex(
        df["Rank_Change"].abs().sort_values(
            ascending=False
        ).index
    )[
        ["City", "MinMax_Rank",
         "Percentile_Rank", "Rank_Change"]
    ].head(10).to_string(index=False)
)

print("\nNormalization experiment complete!")
