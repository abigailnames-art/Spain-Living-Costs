
import pandas as pd

# ============================================================
# 1. LOAD DATA
# ============================================================

df = pd.read_csv("Data/Clean/master_city_data.csv")

print("FINAL SCORING MODEL")
print("=" * 60)
print(f"Cities loaded: {len(df)}")


# ============================================================
# 2. IDENTIFY INDICATORS
# ============================================================

# Find columns with inconsistent naming automatically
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

categories = {
    "Affordability": {
        "weight": 0.40,
        "indicators": {
            "Average disposable annual income per person (Euros)_Average": {
                "higher_is_better": True,
                "weight": 0.50,
            },
            "Average monthly rent (Euros)_Average": {
                "higher_is_better": False,
                "weight": 0.25,
            },
            "Average home price (Euros)_Average": {
                "higher_is_better": False,
                "weight": 0.25,
            },
        },
    },

    "Employment": {
        "weight": 0.30,
        "indicators": {
            employment_ratio: {
                "higher_is_better": True,
            },
            "Economic activity rate (Percentage)_Average": {
                "higher_is_better": True,
            },
            education: {
                "higher_is_better": True,
            },
        },
    },

    "Quality of Life": {
        "weight": 0.30,
        "indicators": {
            "Average time of journey to work (minutes)_Average": {
                "higher_is_better": False,
            },
            "Percentage of commutes to work by public transport (%)_Average": {
                "higher_is_better": True,
            },
            "Proportion of journeys to work by foot (percentage)_Average": {
                "higher_is_better": True,
            },
            "Land use (%): Urban green space, sports and leisure facilities_Average": {
                "higher_is_better": True,
            },
            "Life expectancy at birth (years)_Average": {
                "higher_is_better": True,
            },
            "Total criminal offences (Per 1000 people)_Average": {
                "higher_is_better": False,
            },
        },
    },
}


# ============================================================
# 3. WINSORIZED MIN-MAX NORMALIZATION
# ============================================================

print("\nNORMALIZING INDICATORS")
print("-" * 60)

normalization_bounds = []

for category, details in categories.items():

    for column, settings in details["indicators"].items():

        values = df[column]

        # Calculate IQR bounds using all 112 cities
        q1 = values.quantile(0.25)
        q3 = values.quantile(0.75)
        iqr = q3 - q1

        lower_cap = q1 - 1.5 * iqr
        upper_cap = q3 + 1.5 * iqr

        # Winsorize values without modifying the raw data
        capped_values = values.clip(
            lower=lower_cap,
            upper=upper_cap
        )

        minimum = capped_values.min()
        maximum = capped_values.max()

        # Normalize to 0-100
        if pd.isna(minimum) or pd.isna(maximum):
            scores = pd.Series(float("nan"), index=df.index)

        elif maximum == minimum:
            scores = pd.Series(50.0, index=df.index)

        else:
            scores = (
                (capped_values - minimum)
                / (maximum - minimum)
                * 100
            )

        # Reverse indicators where lower values are better
        if not settings["higher_is_better"]:
            scores = 100 - scores

        score_column = f"{column}_Score"
        df[score_column] = scores

        normalization_bounds.append({
            "Category": category,
            "Indicator": column,
            "Q1": q1,
            "Q3": q3,
            "IQR": iqr,
            "Lower_Cap": lower_cap,
            "Upper_Cap": upper_cap,
            "Normalization_Min": minimum,
            "Normalization_Max": maximum,
        })

        print(f"Processed: {column}")


# ============================================================
# 4. CALCULATE CATEGORY SCORES AND COVERAGE
# ============================================================

print("\nCALCULATING CATEGORY SCORES")
print("-" * 60)

for category, details in categories.items():

    indicators = details["indicators"]

    score_columns = [
        f"{column}_Score"
        for column in indicators
    ]

    available_count = df[score_columns].notna().sum(axis=1)
    total_count = len(score_columns)

    # Require at least half the indicators
    minimum_required = (total_count + 1) // 2

    df[f"{category}_Coverage"] = (
        available_count / total_count * 100
    )

    if category == "Affordability":

        # Reweight available indicators proportionally
        weighted_total = pd.Series(0.0, index=df.index)
        available_weight = pd.Series(0.0, index=df.index)

        for column, settings in indicators.items():

            score_column = f"{column}_Score"
            weight = settings["weight"]

            available = df[score_column].notna()

            weighted_total += (
                df[score_column].fillna(0) * weight
            )

            available_weight += available.astype(float) * weight

        category_score = (
            weighted_total / available_weight
        ).where(available_weight > 0)

    else:

        # Equal weighting for indicators in other categories
        category_score = df[score_columns].mean(axis=1)

    df[f"{category}_Score"] = category_score.where(
        available_count >= minimum_required
    )

    print(
        f"{category}: "
        f"{df[f'{category}_Score'].notna().sum()} cities scored"
    )


# ============================================================
# 5. CALCULATE OVERALL SCORES
# ============================================================

print("\nCALCULATING OVERALL SCORES")
print("-" * 60)

category_score_columns = [
    "Affordability_Score",
    "Employment_Score",
    "Quality of Life_Score",
]

all_categories_available = (
    df[category_score_columns].notna().all(axis=1)
)

df["Overall_Score"] = (
    df["Affordability_Score"] * categories["Affordability"]["weight"]
    + df["Employment_Score"] * categories["Employment"]["weight"]
    + df["Quality of Life_Score"] * categories["Quality of Life"]["weight"]
).where(all_categories_available)

df["Overall_Rank"] = (
    df["Overall_Score"]
    .rank(ascending=False, method="min")
    .where(all_categories_available)
)


# ============================================================
# 6. SAVE FINAL RESULTS
# ============================================================

output_file = "Data/Clean/city_scores_final.csv"

df.to_csv(output_file, index=False)

bounds_df = pd.DataFrame(normalization_bounds)
bounds_df.to_csv(
    "Data/Clean/normalization_bounds.csv",
    index=False
)


# ============================================================
# 7. PRINT MODEL SUMMARY
# ============================================================

print("\nFINAL MODEL SUMMARY")
print("=" * 60)

print(f"Total cities: {len(df)}")
print(f"Cities with overall scores: {df['Overall_Score'].notna().sum()}")
print(f"Cities without overall scores: {df['Overall_Score'].isna().sum()}")

print("\nAverage category coverage:")

for category in categories:
    print(
        f"{category}: "
        f"{df[f'{category}_Coverage'].mean():.2f}%"
    )

print("\nTOP 15 CITIES")
print("-" * 60)

print(
    df.loc[df["Overall_Score"].notna()]
    .sort_values("Overall_Rank")[
        [
            "City",
            "Affordability_Score",
            "Employment_Score",
            "Quality of Life_Score",
            "Overall_Score",
            "Overall_Rank",
        ]
    ]
    .head(15)
    .round(2)
    .to_string(index=False)
)

print("\nFiles saved:")
print("- Data/Clean/city_scores_final.csv")
print("- Data/Clean/normalization_bounds.csv")

print("\nFinal scoring model completed successfully!")

