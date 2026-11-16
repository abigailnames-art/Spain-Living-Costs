
import pandas as pd
from pathlib import Path

# LOAD DATA
project_root = Path(__file__).resolve().parents[1]
scores_path = project_root / "Data" / "Clean" / "city_scores.csv"

df = pd.read_csv(scores_path)

income = "Average disposable annual income per person (Euros)_Average"
rent = "Average monthly rent (Euros)_Average"
home = "Average home price (Euros)_Average"

# Use the same 96 complete cities
required = [
    "City", income, rent, home,
    "Employment_Score", "Quality of Life_Score",
    "Overall_Score"
]

df = df[required].dropna().copy()

print("OVERALL CATEGORY WEIGHT EXPERIMENT")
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
    scaled = (
        (capped - capped.min())
        / (capped.max() - capped.min())
        * 100
    )

    return scaled if higher_is_better else 100 - scaled


# Normalize affordability indicators
df["Income_Score"] = winsorized_min_max(df[income], True)
df["Rent_Score"] = winsorized_min_max(df[rent], False)
df["Home_Price_Score"] = winsorized_min_max(df[home], False)

# Affordability: 50% income, 25% rent, 25% home price
df["Affordability_Test"] = (
    df["Income_Score"] * 0.50
    + df["Rent_Score"] * 0.25
    + df["Home_Price_Score"] * 0.25
)


# THREE OVERALL CATEGORY WEIGHT MODELS
models = {
    "A": (0.40, 0.30, 0.30),
    "B": (1/3, 1/3, 1/3),
    "C": (0.50, 0.25, 0.25),
}

labels = {
    "A": "CURRENT (40/30/30)",
    "B": "EQUAL (33.3/33.3/33.3)",
    "C": "AFFORDABILITY EMPHASIS (50/25/25)",
}

for model, (aff, emp, qol) in models.items():
    df[f"Overall_{model}"] = (
        df["Affordability_Test"] * aff
        + df["Employment_Score"] * emp
        + df["Quality of Life_Score"] * qol
    )

    df[f"Rank_{model}"] = (
        df[f"Overall_{model}"]
        .rank(ascending=False, method="min")
        .astype(int)
    )


# RANK CORRELATIONS
print("\nRANK CORRELATIONS (SPEARMAN)")
print("-" * 70)

rank_cols = ["Rank_A", "Rank_B", "Rank_C"]
print(df[rank_cols].corr(method="spearman").round(4))


# CHECK REBUILT CURRENT MODEL AGAINST SAVED MODEL
df["Saved_Overall_Rank"] = (
    df["Overall_Score"]
    .rank(ascending=False, method="min")
    .astype(int)
)

print("\nCHECK: REBUILT MODEL A VS. SAVED CURRENT RANK")
print("-" * 70)

print(
    df[["Rank_A", "Saved_Overall_Rank"]]
    .corr(method="spearman").round(4)
)


# TOP 10 FOR EACH MODEL
for model in models:
    print(f"\nTOP 10: MODEL {model} — {labels[model]}")
    print("-" * 70)

    print(
        df.nsmallest(10, f"Rank_{model}")[
            ["City", f"Overall_{model}", f"Rank_{model}"]
        ].to_string(index=False)
    )


# BIGGEST RANK CHANGES
for model, label in [
    ("B", "Equal vs. Current"),
    ("C", "Affordability Emphasis vs. Current"),
]:
    change_col = f"Change_{model}"
    df[change_col] = df["Rank_A"] - df[f"Rank_{model}"]

    print(f"\nBIGGEST RANK CHANGES: {label}")
    print("-" * 70)

    print(
        df.reindex(
            df[change_col].abs().sort_values(ascending=False).index
        )[["City", "Rank_A", f"Rank_{model}", change_col]]
        .head(12).to_string(index=False)
    )


# SAVE RESULTS
output_columns = [
    "City", "Affordability_Test",
    "Employment_Score", "Quality of Life_Score",
    "Overall_A", "Overall_B", "Overall_C",
    "Rank_A", "Rank_B", "Rank_C",
    "Saved_Overall_Rank"
]

output_path = project_root / "Data" / "Clean" / "category_weight_comparison.csv"
df[output_columns].to_csv(output_path, index=False)

print(f"\nResults saved to: {output_path}")
