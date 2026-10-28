
import pandas as pd

# Load the datasets that are already in wide format
economic = pd.read_csv("Data/Clean/economic_clean.csv")
social = pd.read_csv("Data/Clean/social_clean.csv")
commuting = pd.read_csv("Data/Clean/commuting_clean.csv")

# Load datasets that need to be pivoted
education_raw = pd.read_csv("Data/Clean/education_clean.csv")
tourism_raw = pd.read_csv("Data/Clean/tourism_clean.csv")
land_raw = pd.read_csv("Data/Clean/land_clean.csv")
demography_raw = pd.read_csv("Data/Clean/demography_clean.csv")


def pivot_dataset(df):
    """Convert a long-format dataset into one row per city."""
    averages = df.pivot(
        index="City",
        columns="Variable",
        values="Average"
    )

    years = df.pivot(
        index="City",
        columns="Variable",
        values="Years Available"
    )

    averages.columns = [f"{col}_Average" for col in averages.columns]
    years.columns = [f"{col}_Years_Available" for col in years.columns]

    return pd.concat([averages, years], axis=1).reset_index()


# Convert long-format datasets to wide format
education = pivot_dataset(education_raw)
tourism = pivot_dataset(tourism_raw)
land = pivot_dataset(land_raw)
demography = pivot_dataset(demography_raw)

# Combine all seven datasets using City
master = economic

for dataset in [
    social,
    commuting,
    education,
    tourism,
    land,
    demography
]:
    master = master.merge(dataset, on="City", how="outer")

# Sort cities alphabetically
master = master.sort_values("City").reset_index(drop=True)

# Save the master dataset
output_file = "Data/Clean/master_city_data.csv"
master.to_csv(output_file, index=False)

# Report results
print("Master dataset created successfully!")
print(f"Saved to: {output_file}")
print(f"Number of cities: {master['City'].nunique()}")
print(f"Number of columns: {len(master.columns)}")
print(f"Duplicate city names: {master['City'].duplicated().sum()}")

print("\nFirst 5 rows:")
print(master.head())
