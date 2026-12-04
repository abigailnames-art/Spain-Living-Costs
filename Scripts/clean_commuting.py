import pandas as pd


input_file = "Data/Raw/Commuting to Work.xlsx"
output_file = "Data/Clean/commuting_clean.csv"

# Read file
df = pd.read_excel(input_file, header=6)

# rename first column
df = df.rename(columns={df.columns[0]: "label"})

# remove spaces
df["label"] = df["label"].astype(str).str.strip()

# year columns
year_columns = df.columns[1:]

# make years into numbers
for col in year_columns:
    df[col] = pd.to_numeric(df[col], errors="coerce")

# remove national total
df = df[df["label"] != "National Total"].copy()

variables_to_keep = [
    "Average time of journey to work (minutes)",
    "Percentage of commutes to work by public transport (%)",
    "Proportion of journeys to work by foot (percentage)"
]

# city rows
city_rows = (
    df[year_columns].isna().all(axis=1)
    & df["label"].shift(-1).eq(
        "Proportion of journeys to work by car (percentage)"
    )
)

# city column
df["City"] = df["label"].where(city_rows)
df["City"] = df["City"].ffill()

# keep track of which variable each total belongs to
current_variable = None
variable_groups = []

for label in df["label"]:
    if label in variables_to_keep:
        current_variable = label
    variable_groups.append(current_variable)

df["Variable"] = variable_groups

# keep only some of the total rows
df = df[
    (df["label"] == "Total")
    & (df["Variable"].isin(variables_to_keep))
].copy()

# average using available years
df["Average"] = df[year_columns].mean(axis=1, skipna=True)

# count available years
df["Years Available"] = df[year_columns].notna().sum(axis=1)

# Keep useful columns
cleaned = df[[
    "City",
    "Variable",
    "Average",
    "Years Available"
]]

# make variables into columns
cleaned = cleaned.pivot_table(
    index="City",
    columns="Variable",
    values=["Average", "Years Available"],
    aggfunc="mean"
)

# make columns more readable
cleaned.columns = [
    f"{variable}_{measure}"
    for measure, variable in cleaned.columns
]

# return city to a regular column
cleaned = cleaned.reset_index()
cleaned.to_csv(output_file, index=False)

print("Commuting data cleaned successfully!")
print(f"Saved to: {output_file}")
print(f"Number of cities: {len(cleaned)}")
print("\nFirst 5 cities:")
print(cleaned.head())