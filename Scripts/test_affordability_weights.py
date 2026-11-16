
import pandas as pd
from pathlib import Path

# LOAD DATA
project_root = Path(__file__).resolve().parents[1]

master = pd.read_csv(project_root / "Data/Clean/master_city_data.csv")
scores = pd.read_csv(project_root / "Data/Clean/city_scores.csv")

income = "Average disposable annual income per person (Euros)_Average"
rent = "Average monthly rent (Euros)_Average"
home = "Average home price (Euros)_Average"

# Use the same 96 complete cities
df = master[["City", income, rent, home]].merge(
    scores[["City", "Employment_Score", "Quality of Life_Score"]],
    on="City",
    how="inner"
).dropna().copy()

print("AFFORDABILITY WEIGHTING EXPERIMENT")
print("=" * 70)
print(f"Cities compared: {len(df)}")


# WINSORIZED MIN-MAX NORMALIZATION
def winsorized_min_max(series, higher_is_better=True):
    q1 = series.quantile(0.25)
    q3 = series.quantile(0.75)
    iqr = q3 - q1

    lower = q1 - 1.5 * iqr
    upper = q3 + 1.5 * iqr

    capped = series.clip(lower=lower, upper=upper)
    scaled = (capped - capped.min()) / (capped.max() - capped.min()) * 100

    return scaled if higher_is_better else 100 - scaled


# Normalize each indicator
df["Income_Score"] = winsorized_min_max(df[income], True)
df["Rent_Score"] = winsorized_min_max(df[rent], False)
df["Home_Price_Score"] = winsorized_min_max(df[home], False)


# MODEL A: EQUAL WEIGHTS (33.3% EACH)
df["Affordability_A"] = (
    df["Income_Score"] / 3
    + df["Rent_Score"] / 3
    + df["Home_Price_Score"] / 3
)

# MODEL B: CURRENT APPROACH (50/25/25)
df["Affordability_B"] = (
    df["Income_Score"] * 0.50
    + df["Rent_Score"] * 0.25
    + df["Home_Price_Score"] * 0.25
)

# MODEL C: INCOME EMPHASIS (60/20/20)
df["Affordability_C"] = (
    df["Income_Score"] * 0.60
    + df["Rent_Score"] * 0.20
    + df["Home_Price_Score"] * 0.20
)


# CALCULATE OVERALL SCORES
# Category weights remain fixed at 40/30/30
for model in ["A", "B", "C"]:
    df[f"Overall_{model}"] = (
        df[f"Affordability_{model}"] * 0.40
        + df["Employment_Score"] * 0.30
        + df["Quality of Life_Score"] * 0.30
    )

    df[f"Rank_{model}"] = (
        df[f"Overall_{model}"]
        .rank(ascending=False, method="min")
        .astype(int)
    )


# RANK CORRELATIONS
print("\nRANK CORRELATIONS (SPEARMAN)")
print("-" * 70)
print(df[["Rank_A", "Rank_B", "Rank_C"]]
      .corr(method="spearman").round(4))


# TOP 10 FOR EACH MODEL
models = {
    "A": "EQUAL WEIGHTS (33.3% EACH)",
    "B": "CURRENT APPROACH (50/25/25)",
    "C": "INCOME EMPHASIS (60/20/20)"
}

for model, label in models.items():
    print(f"\nTOP 10: MODEL {model} — {label}")
    print("-" * 70)

    print(
        df.nsmallest(10, f"Rank_{model}")[
            ["City", f"Affordability_{model}",
             f"Overall_{model}", f"Rank_{model}"]
        ].to_string(index=False)
    )


# BIGGEST RANK CHANGES
for model, label in [("A", "Equal vs. Current"),
                     ("C", "Income Emphasis vs. Current")]:

    change_col = f"Change_{model}"
    df[change_col] = df["Rank_B"] - df[f"Rank_{model}"]

    print(f"\nBIGGEST RANK CHANGES: {label}")
    print("-" * 70)

    print(
        df.reindex(
            df[change_col].abs().sort_values(ascending=False).index
        )[["City", "Rank_B", f"Rank_{model}", change_col]]
        .head(10).to_string(index=False)
    )


# SAVE RESULTS
output_columns = [
    "City", "Income_Score", "Rent_Score", "Home_Price_Score",
    "Affordability_A", "Affordability_B", "Affordability_C",
    "Overall_A", "Overall_B", "Overall_C",
    "Rank_A", "Rank_B", "Rank_C"
]

output_path = project_root / "Data/Clean/affordability_weight_comparison.csv"
df[output_columns].to_csv(output_path, index=False)

print(f"\nResults saved to: {output_path}")
