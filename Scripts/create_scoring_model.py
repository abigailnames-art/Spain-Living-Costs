
import pandas as pd

# Load the master dataset
df = pd.read_csv("Data/Clean/master_city_data.csv")

# Define indicators and whether higher or lower values are better
categories = {
    "Affordability": {
        "weight": 0.40,
        "indicators": {
            "Average disposable annual income per person (Euros)_Average": True,
            "Average monthly rent (Euros)_Average": False,
            "Average home price (Euros)_Average": False,
        },
    },
    "Employment": {
        "weight": 0.30,
        "indicators": {
            "Ratio of employed between 20-64 to economically active population (percentage)_Average": True,
            "Unemployment rate (percentage)_Average": False,
            "Economic activity rate (Percentage)_Average": True,
            "Proportion of population aged 25-64 with ISCED level 5, 6, 7 or 8 as the highest level of education (percentage)_Average": True,
        },
    },
    "Quality of Life": {
        "weight": 0.30,
        "indicators": {
            "Average time of journey to work (minutes)_Average": False,
            "Percentage of commutes to work by public transport (%)_Average": True,
            "Proportion of journeys to work by foot (percentage)_Average": True,
            "Land use (%): Urban green space, sports and leisure facilities_Average": True,
            "Life expectancy at birth (years)_Average": True,
            "Total criminal offences (Per 1000 people)_Average": False,
        },
    },
}

# Normalize each indicator to 0-100
# Reverse indicators where lower values are better.
for category, details in categories.items():
    for column, higher_is_better in details["indicators"].items():
        values = df[column]
        minimum = values.min()
        maximum = values.max()

        score_column = f"{column}_Score"

        if pd.isna(minimum) or pd.isna(maximum):
            df[score_column] = float("nan")
        elif maximum == minimum:
            df[score_column] = 50.0
        else:
            normalized = (values - minimum) / (maximum - minimum) * 100

            if not higher_is_better:
                normalized = 100 - normalized

            df[score_column] = normalized

# Calculate category scores and coverage
for category, details in categories.items():
    score_columns = [
        f"{column}_Score"
        for column in details["indicators"]
    ]

    available_count = df[score_columns].notna().sum(axis=1)
    total_count = len(score_columns)

    df[f"{category}_Coverage"] = available_count / total_count * 100

    category_score = df[score_columns].mean(axis=1)

    # Require at least half the indicators in the category
    minimum_required = (total_count + 1) // 2
    df[f"{category}_Score"] = category_score.where(
        available_count >= minimum_required
    )

# Calculate overall score only when all three category scores exist
category_score_columns = [
    "Affordability_Score",
    "Employment_Score",
    "Quality of Life_Score",
]

all_categories_available = df[category_score_columns].notna().all(axis=1)

df["Overall_Score"] = (
    df["Affordability_Score"] * categories["Affordability"]["weight"]
    + df["Employment_Score"] * categories["Employment"]["weight"]
    + df["Quality of Life_Score"] * categories["Quality of Life"]["weight"]
).where(all_categories_available)

# Rank cities with valid overall scores
df["Overall_Rank"] = (
    df["Overall_Score"]
    .rank(ascending=False, method="min")
    .where(all_categories_available)
)

# Save scores separately
output_file = "Data/Clean/city_scores.csv"
df.to_csv(output_file, index=False)

print("Scoring model created successfully!")
print(f"Saved to: {output_file}")
print(f"Total cities: {len(df)}")
print(f"Cities with overall scores: {df['Overall_Score'].notna().sum()}")
print(f"Cities without overall scores: {df['Overall_Score'].isna().sum()}")

print("\nTop 10 cities:")
print(
    df.loc[df["Overall_Score"].notna()]
    .sort_values("Overall_Score", ascending=False)[
        ["City", "Affordability_Score", "Employment_Score",
         "Quality of Life_Score", "Overall_Score", "Overall_Rank"]
    ]
    .head(10)
    .round(2)
    .to_string(index=False)
)
