
import pandas as pd

df = pd.read_csv("Data/Clean/city_scores.csv")

print("SCORING MODEL VALIDATION")
print("=" * 40)

# Check how many cities received each category score
for category in ["Affordability", "Employment", "Quality of Life"]:
    score_col = f"{category}_Score"
    coverage_col = f"{category}_Coverage"

    print(f"\n{category}")
    print("Cities with scores:", df[score_col].notna().sum())
    print("Average coverage:", round(df[coverage_col].mean(), 1), "%")

# Show cities without an overall score
missing = df[df["Overall_Score"].isna()]

print("\nCities without overall scores:")
print(", ".join(missing["City"].tolist()))

# Check whether scores are within the expected range
print("\nScore ranges:")
for col in [
    "Affordability_Score",
    "Employment_Score",
    "Quality of Life_Score",
    "Overall_Score",
]:
    print(
        f"{col}: minimum={df[col].min():.2f}, "
        f"maximum={df[col].max():.2f}"
    )

# Inspect category scores for the top-ranked cities

print("\nTop 10 cities:")
top10 = (
    df.loc[df["Overall_Score"].notna()]
    .sort_values("Overall_Rank")
    [["City", "Affordability_Score", "Employment_Score",
      "Quality of Life_Score", "Overall_Score", "Overall_Rank"]]
    .head(10)
)

print(top10.to_string(index=False, formatters={
    "Affordability_Score": "{:.2f}".format,
    "Employment_Score": "{:.2f}".format,
    "Quality of Life_Score": "{:.2f}".format,
    "Overall_Score": "{:.2f}".format,
    "Overall_Rank": "{:.0f}".format,
}))

print("\nCategory coverage for the top 10:")
for category in ["Affordability", "Employment", "Quality of Life"]:
    print(f"\n{category}:")
    print(
        df.loc[top10.index, ["City", f"{category}_Coverage"]]
        .to_string(
            index=False,
            formatters={f"{category}_Coverage": "{:.1f}%".format}
        )
    )

