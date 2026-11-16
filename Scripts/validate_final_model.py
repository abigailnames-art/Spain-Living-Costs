
import pandas as pd
import numpy as np

# ============================================================
# 1. LOAD FILES
# ============================================================

master = pd.read_csv("Data/Clean/master_city_data.csv")
final = pd.read_csv("Data/Clean/city_scores_final.csv")
bounds = pd.read_csv("Data/Clean/normalization_bounds.csv")

checks = []

def check(name, passed, detail=""):
    checks.append({
        "Check": name,
        "Result": "PASS" if passed else "FAIL",
        "Details": detail,
    })


# ============================================================
# 2. DEFINE INDICATORS
# ============================================================

employment_ratio = next(
    c for c in master.columns
    if c.startswith("Ratio of employed between 20-64")
    and c.endswith("_Average")
)

education = next(
    c for c in master.columns
    if c.startswith("Proportion of population aged 25-64")
    and c.endswith("_Average")
)

categories = {
    "Affordability": {
        "weight": 0.40,
        "indicators": {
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
        },
    },
    "Employment": {
        "weight": 0.30,
        "indicators": {
            employment_ratio: {"higher": True},
            "Economic activity rate (Percentage)_Average": {"higher": True},
            education: {"higher": True},
        },
    },
    "Quality of Life": {
        "weight": 0.30,
        "indicators": {
            "Average time of journey to work (minutes)_Average": {
                "higher": False
            },
            "Percentage of commutes to work by public transport (%)_Average": {
                "higher": True
            },
            "Proportion of journeys to work by foot (percentage)_Average": {
                "higher": True
            },
            "Land use (%): Urban green space, sports and leisure facilities_Average": {
                "higher": True
            },
            "Life expectancy at birth (years)_Average": {
                "higher": True
            },
            "Total criminal offences (Per 1000 people)_Average": {
                "higher": False
            },
        },
    },
}


# ============================================================
# 3. BASIC DATA CHECKS
# ============================================================

check(
    "112 cities in final dataset",
    len(final) == 112,
    f"Found {len(final)} cities"
)

check(
    "No duplicate cities",
    final["City"].is_unique,
    f"Unique cities: {final['City'].nunique()}"
)

check(
    "Same cities as master dataset",
    set(final["City"]) == set(master["City"]),
    "Comparing city names in both datasets"
)

check(
    "Normalization bounds contain 12 indicators",
    len(bounds) == 12,
    f"Found {len(bounds)} normalization records"
)


# ============================================================
# 4. VERIFY INDICATOR SCORES
# ============================================================

indicator_results = {}

for category, details in categories.items():

    for column, settings in details["indicators"].items():

        score_column = f"{column}_Score"

        # Confirm score column exists
        if score_column not in final.columns:
            check(
                f"{category}: {column}",
                False,
                "Missing score column"
            )
            continue

        # Find saved normalization bounds
        bound_row = bounds.loc[
            bounds["Indicator"] == column
        ]

        if len(bound_row) != 1:
            check(
                f"{category}: {column}",
                False,
                "Missing or duplicate normalization bounds"
            )
            continue

        lower_cap = bound_row.iloc[0]["Lower_Cap"]
        upper_cap = bound_row.iloc[0]["Upper_Cap"]
        minimum = bound_row.iloc[0]["Normalization_Min"]
        maximum = bound_row.iloc[0]["Normalization_Max"]

        values = master[column].clip(
            lower=lower_cap,
            upper=upper_cap
        )

        if pd.isna(minimum) or pd.isna(maximum):
            expected = pd.Series(
                np.nan, index=master.index
            )
        elif maximum == minimum:
            expected = pd.Series(
                50.0, index=master.index
            )
        else:
            expected = (
                (values - minimum)
                / (maximum - minimum)
                * 100
            )

        if not settings["higher"]:
            expected = 100 - expected

        actual = final[score_column]

        # Compare scores, including missing-value locations
        matching_missing = actual.isna().equals(expected.isna())

        numeric_match = np.allclose(
            actual.fillna(0).to_numpy(),
            expected.fillna(0).to_numpy(),
            atol=1e-8
        )

        passed = matching_missing and numeric_match

        check(
            f"Indicator score: {column[:45]}",
            passed,
            f"Missing scores: {actual.isna().sum()}"
        )

        indicator_results[column] = score_column

        # Check score range
        valid_scores = actual.dropna()

        check(
            f"Score range: {column[:45]}",
            valid_scores.between(0, 100).all(),
            (
                f"Min: {valid_scores.min():.2f}, "
                f"Max: {valid_scores.max():.2f}"
            )
        )


# ============================================================
# 5. VERIFY CATEGORY SCORES AND COVERAGE
# ============================================================

for category, details in categories.items():

    indicators = details["indicators"]

    score_columns = [
        f"{column}_Score" for column in indicators
    ]

    available_count = final[score_columns].notna().sum(axis=1)
    total_count = len(score_columns)
    minimum_required = (total_count + 1) // 2

    expected_coverage = (
        available_count / total_count * 100
    )

    actual_coverage = final[f"{category}_Coverage"]

    coverage_passed = np.allclose(
        actual_coverage,
        expected_coverage,
        atol=1e-8
    )

    check(
        f"{category} coverage",
        coverage_passed,
        "Coverage percentages match indicator availability"
    )

    # Recalculate category score
    if category == "Affordability":

        weighted_total = pd.Series(0.0, index=final.index)
        available_weight = pd.Series(0.0, index=final.index)

        for column, settings in indicators.items():

            score_column = f"{column}_Score"
            weight = settings["weight"]

            available = final[score_column].notna()

            weighted_total += (
                final[score_column].fillna(0) * weight
            )

            available_weight += available.astype(float) * weight

        expected_score = (
            weighted_total / available_weight
        ).where(available_weight > 0)

    else:

        expected_score = final[score_columns].mean(axis=1)

    expected_score = expected_score.where(
        available_count >= minimum_required
    )

    actual_score = final[f"{category}_Score"]

    matching_missing = actual_score.isna().equals(
        expected_score.isna()
    )

    numeric_match = np.allclose(
        actual_score.fillna(0).to_numpy(),
        expected_score.fillna(0).to_numpy(),
        atol=1e-8
    )

    check(
        f"{category} category score",
        matching_missing and numeric_match,
        (
            f"Cities scored: {actual_score.notna().sum()}, "
            f"Minimum indicators required: {minimum_required}"
        )
    )


# ============================================================
# 6. VERIFY OVERALL SCORES
# ============================================================

expected_overall = (
    final["Affordability_Score"] * 0.40
    + final["Employment_Score"] * 0.30
    + final["Quality of Life_Score"] * 0.30
)

all_categories = final[
    [
        "Affordability_Score",
        "Employment_Score",
        "Quality of Life_Score",
    ]
].notna().all(axis=1)

expected_overall = expected_overall.where(all_categories)

actual_overall = final["Overall_Score"]

matching_missing = actual_overall.isna().equals(
    expected_overall.isna()
)

numeric_match = np.allclose(
    actual_overall.fillna(0).to_numpy(),
    expected_overall.fillna(0).to_numpy(),
    atol=1e-8
)

check(
    "Overall score calculation",
    matching_missing and numeric_match,
    "40% affordability + 30% employment + 30% quality of life"
)


# ============================================================
# 7. VERIFY RANKINGS
# ============================================================

expected_rank = expected_overall.rank(
    ascending=False,
    method="min"
).where(all_categories)

rank_match = np.allclose(
    final["Overall_Rank"].fillna(0).to_numpy(),
    expected_rank.fillna(0).to_numpy(),
    atol=1e-8
)

check(
    "Overall city rankings",
    rank_match,
    "Rankings match descending overall scores"
)

check(
    "No scores outside 0-100",
    final["Overall_Score"].dropna().between(0, 100).all(),
    "All overall scores are within the expected range"
)

check(
    "Correct ranking eligibility",
    final["Overall_Score"].notna().equals(all_categories),
    f"{final['Overall_Score'].notna().sum()} cities ranked"
)


# ============================================================
# 8. PRINT VALIDATION REPORT
# ============================================================

report = pd.DataFrame(checks)

print("\nFINAL MODEL VALIDATION REPORT")
print("=" * 65)

print(report.to_string(index=False))

passed = (report["Result"] == "PASS").sum()
failed = (report["Result"] == "FAIL").sum()

print("\nSUMMARY")
print("=" * 65)
print(f"Checks passed: {passed}")
print(f"Checks failed: {failed}")
print(f"Total checks: {len(report)}")

print(f"\nCities in final dataset: {len(final)}")
print(f"Cities ranked: {final['Overall_Score'].notna().sum()}")
print(f"Cities not ranked: {final['Overall_Score'].isna().sum()}")

if failed == 0:
    print("\nALL VALIDATION CHECKS PASSED!")
else:
    print("\nVALIDATION ISSUES FOUND. Review failed checks.")

print("\nNo project data files were modified.")
