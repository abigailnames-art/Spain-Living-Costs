import pandas as pd


input_file = "Data/Raw/Demography.xlsx"
output_file = "Data/Clean/demography_clean.csv"

df = pd.read_excel(input_file, header=6)

# rename first column
df = df.rename(columns={df.columns[0]: "label"})

# remove spaces
df["label"] = df["label"].astype(str).str.strip()

# remaining columns are yars
year_columns = df.columns[1:]

# make years into numbers
for col in year_columns:
    df[col] = pd.to_numeric(df[col], errors="coerce")

# remove national total
df = df[df["label"] != "National Total"].copy()

print(df[df["label"].str.contains("Life expectancy", case=False, na=False)].head(20))

# identify city rows
city_rows = (
    df[year_columns].isna().all(axis=1)
    & df["label"].shift(-1).eq("Resident population (Persons)")
)

# make city column
df["City"] = df["label"].where(city_rows)
df["City"] = df["City"].ffill()

# identify total 
life_expectancy_total = (
    (df["label"] == "Total")
    & (df["label"].shift(1) == "Life expectancy at birth (years)")
)

# keep only total rows for life expectancy
df = df[life_expectancy_total].copy()

# keep rows that belong to acity
df = df[df["City"].notna()].copy()

# average using available years
df["Average"] = df[year_columns].mean(axis=1, skipna=True)

# count available years
df["Years Available"] = df[year_columns].notna().sum(axis=1)

# variable name
df["Variable"] = "Life expectancy at birth (years)"

# keep useful coluns
cleaned = df[[
    "City",
    "Variable",
    "Average",
    "Years Available"
]]

cleaned.to_csv(output_file, index=False)

print("Demography data cleaned successfully!")
print(f"Saved to: {output_file}")
print(f"Number of cities: {len(cleaned)}")
print("\nFirst 5 cities:")
print(cleaned.head())