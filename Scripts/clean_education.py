import pandas as pd


input_file = "Data/Raw/Training and Education.xlsx"
output_file = "Data/Clean/education_clean.csv"


df = pd.read_excel(input_file, header=6)

# rename first column
df = df.rename(columns={df.columns[0]: "label"})

# remove spaces
df["label"] = df["label"].astype(str).str.strip()

# remaining columns are years
year_columns = df.columns[1:]

# make years into numbers
for col in year_columns:
    df[col] = pd.to_numeric(df[col], errors="coerce")

# remove National Total
df = df[df["label"] != "National Total"].copy()

# variables we want
variable_to_keep = (
    "Proportion of population aged 25-64 with ISCED level 5, 6, 7 or 8 "
    "as the highest level of education (percentage)"
)

# identify city rows

city_rows = (
    df[year_columns].isna().all(axis=1)
    & df["label"].shift(-1).eq(
        "Proportion of children of 0-4 over the persons between 0-4 in day care or school"
    )
)

# create city column
df["City"] = df["label"].where(city_rows)
df["City"] = df["City"].ffill()

# keep only selected variable
df = df[df["label"] == variable_to_keep].copy()

# keep only rows that belong to a city
df = df[df["City"].notna()].copy()

# calculate average
df["Average"] = df[year_columns].mean(axis=1, skipna=True)

# count available years
df["Years Available"] = df[year_columns].notna().sum(axis=1)

# Keep useful columns
cleaned = df[[
    "City",
    "label",
    "Average",
    "Years Available"
]]

# rename the variable column
cleaned = cleaned.rename(columns={
    "label": "Variable"
})


cleaned.to_csv(output_file, index=False)

print("Education data cleaned successfully!")
print(f"Saved to: {output_file}")
print(f"Number of cities: {len(cleaned)}")
print("\nFirst 5 cities:")
print(cleaned.head())