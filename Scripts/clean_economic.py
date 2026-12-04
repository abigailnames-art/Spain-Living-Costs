import pandas as pd


input_file = "Data/Raw/Economic Aspects.xlsx"
output_file = "Data/Clean/economic_clean.csv"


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

# remove national total
df = df[df["label"] != "National Total"].copy()

# identify city rows
city_rows = df[year_columns].isna().all(axis=1)

# create city column
df["City"] = df["label"].where(city_rows)
df["City"] = df["City"].ffill()

# variables we want
variables_to_keep = [
    "Unemployment rate (percentage)",
    "Ratio of employed between 20-64 to economically active population (percentage)",
    "Economic activity rate (Percentage)",
    "Average annual net household income (Euros)",
    "Average disposable annual income per person (Euros)"
]


df = df[df["label"].isin(variables_to_keep)].copy()

# remove rows that don't belong to a city
df = df[df["City"].notna()].copy()

# calculate average using available years only
df["Average"] = df[year_columns].mean(axis=1, skipna=True)

# count available years
df["Years Available"] = df[year_columns].notna().sum(axis=1)

# keep  useful columns
cleaned = df[["City", "label", "Average", "Years Available"]]

# make variables into columns
cleaned = cleaned.pivot(
    index="City",
    columns="label",
    values=["Average", "Years Available"]
)

# make column names easier to read
cleaned.columns = [
    f"{variable}_{measure}"
    for measure, variable in cleaned.columns
]

# make city a regular column
cleaned = cleaned.reset_index()


cleaned.to_csv(output_file, index=False)

print("Economic data cleaned successfully!")
print(f"Saved to: {output_file}")
print(f"Number of cities: {len(cleaned)}")
print("\nFirst 5 cities:")
print(cleaned.head())
