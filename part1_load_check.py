import pandas as pd
import numpy as np

# Load the dataset inspected in Excel
df = pd.read_csv("data_raw/E-commerce Dataset.csv")

print("Rows, Columns:", df.shape)
print("\nColumns:")
print(df.columns.tolist())

# Missing values check (true NaN values only)
print("\nMissing (NaN) values per column:")
print(df.isna().sum().sort_values(ascending=False))

# Excel may display these as blank cells and hidden missing values (empty or whitespace cells)
text_cols = df.select_dtypes(include="object").columns
hidden_missing = {}

for col in text_cols:
    hidden_missing[col] = df[col].astype(str).str.match(r"^\s*$").sum()

hidden_missing = pd.Series(hidden_missing).sort_values(ascending=False)
print("\nHidden missing values (empty or whitespace strings):")
print(hidden_missing[hidden_missing > 0])


# validation checks whether they are true missing values
sales_col = "Sales"

raw_sales = df[sales_col].astype(str)
print(f"\nEmpty or whitespace {sales_col} count:",
      raw_sales.str.match(r"^\s*$").sum())

numeric_sales = pd.to_numeric(df[sales_col], errors="coerce")
print(f"NaN after numeric conversion for {sales_col}:",
      numeric_sales.isna().sum())

# Display sample rows with invalid Sales values if any exist
bad_sales = df[numeric_sales.isna()].head(5)
print("\nExamples of invalid Sales rows (if any):")
print(bad_sales[["Sales"]])
