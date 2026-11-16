
import pandas as pd
from scipy.stats import spearmanr

# Load data
df = pd.read_csv("Data/Clean/master_city_data.csv")

# Identify inconsistently named columns automatically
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

# Define all 12 scoring indicators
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

# Same indicators and cities will be used in all three models
all_indicators = [
    column
    for category in categories.values()
    for column in category
]

complete = df[all_indicators].notna().all(axis=1)
comparison_df = df.loc[complete].copy()

print("DATA CHECK")
print("=" * 55)
print(f"Total cities: {len(df)}")
print(f"Cities with all 12 indicators: {len(comparison_df)}")
print(f"Cities excluded from comparison: {len(df) - len(comparison_df)}")

if len(comparison_df) == 0:
    raise ValueError("No complete cities found.")

# Category weights
category_weights = {
    "Affordability": 0.40,
    "Employment": 0.30,
    "Quality of Life": 0.30,
}

# Affordability indicator weights
affordability_weights = {
    "Average disposable annual income per person (Euros)_Average": 0.50,
    "Average monthly rent (Euros)_Average": 0.25,
    "Average home price (Euros)_Average": 0.25,
}


def calculate_model(data, cap_population, method):
    """
    Calculate scores for the same comparison cities.

    cap_population:
        Data used to calculate normalization bounds.

    method:
        'minmax' or 'winsorized'
    """

    scores = pd.DataFrame({"City": data["City"]})

    for category, indicators in categories.items():
        for column, higher_is_better in indicators.items():

            # Calculate bounds using the selected population
            if method == "winsorized":
                q1 = cap_population[column].quantile(0.25)
                q3 = cap_population[column].quantile(0.75)
                iqr = q3 - q1

                lower_cap = q1 - 1.5 * iqr
                upper_cap = q3 + 1.5 * iqr

                values = data[column].clip(
                    lower=lower_cap,
                    upper=upper_cap
                )

                # Use the capped population for normalization bounds
                cap_values = cap_population[column].clip(
                    lower=lower_cap,
                    upper=upper_cap
                )

            else:
                values = data[column]
                cap_values = cap_population[column]

            minimum = cap_values.min()
            maximum = cap_values.max()

            if maximum == minimum:
                indicator_score = pd.Series(
                    50.0, index=data.index
                )
            else:
                indicator_score = (
                    (values - minimum) / (maximum - minimum) * 100
                )

            if not higher_is_better:
                indicator_score = 100 - indicator_score

            scores[f"{column}_Score"] = indicator_score.values

    # Calculate category scores
    for category, indicators in categories.items():

        indicator_scores = [
            f"{column}_Score" for column in indicators
        ]

        if category == "Affordability":
            scores[f"{category}_Score"] = sum(
                scores[f"{column}_Score"] * weight
                for column, weight in affordability_weights.items()
            )
        else:
            scores[f"{category}_Score"] = scores[
                indicator_scores
            ].mean(axis=1)

    # Calculate overall score
    scores["Overall_Score"] = sum(
        scores[f"{category}_Score"] * weight
        for category, weight in category_weights.items()
    )

    scores["Rank"] = scores["Overall_Score"].rank(
        ascending=False,
        method="min"
    )

    return scores


# Model 1: Original min-max bounds from all 112 cities
model_original = calculate_model(
    comparison_df,
    df,
    "minmax"
)

# Model 2: Winsorization bounds from all 112 cities
model_112 = calculate_model(
    comparison_df,
    df,
    "winsorized"
)

# Model 3: Winsorization bounds from complete cities only
model_96 = calculate_model(
    comparison_df,
    comparison_df,
    "winsorized"
)

# Compare results
results = {
    "Original min-max (112 bounds)": model_original,
    "Winsorized (112 bounds)": model_112,
    "Winsorized (complete-city bounds)": model_96,
}

print("\nRANK CORRELATIONS")
print("=" * 55)

pairs = [
    ("Original min-max (112 bounds)", "Winsorized (112 bounds)"),
    ("Original min-max (112 bounds)", "Winsorized (complete-city bounds)"),
    ("Winsorized (112 bounds)", "Winsorized (complete-city bounds)"),
]

for name_a, name_b in pairs:
    correlation = spearmanr(
        results[name_a]["Rank"],
        results[name_b]["Rank"]
    ).statistic

    print(f"\n{name_a}")
    print(f"vs. {name_b}")
    print(f"Spearman correlation: {correlation:.4f}")

# Compare top 10 cities
print("\nTOP 10 CITY RANKINGS")
print("=" * 55)

for name, model in results.items():
    print(f"\n{name}")
    print(
        model.sort_values("Rank")[
            ["City", "Overall_Score", "Rank"]
        ].head(10).round(2).to_string(index=False)
    )

# Show biggest ranking changes between the two winsorized models
comparison = pd.DataFrame({
    "City": model_112["City"],
    "Rank_112": model_112["Rank"].values,
    "Rank_complete": model_96["Rank"].values,
})

comparison["Rank_Change"] = (
    comparison["Rank_112"] - comparison["Rank_complete"]
)

comparison["Absolute_Change"] = comparison["Rank_Change"].abs()

print("\nBIGGEST RANK CHANGES: WINSORIZATION POPULATION")
print("=" * 55)

print(
    comparison.nlargest(10, "Absolute_Change")[
        ["City", "Rank_112", "Rank_complete", "Rank_Change"]
    ].to_string(index=False)
)

print("\nExperiment complete. No project data files were modified.")
