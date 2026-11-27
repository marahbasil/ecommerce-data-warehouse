import pandas as pd
import numpy as np

# Load the dataset used in Excel
df = pd.read_csv("data_raw/E-commerce Dataset.csv")

print("Before cleaning:", df.shape)


# Cleansing (Cleansed Data)
# Convert types (force invalid values to NaN)
df["Order_Date"] = pd.to_datetime(df["Order_Date"], errors="coerce")

numeric_cols = ["Sales", "Quantity", "Discount", "Profit", "Shipping_Cost", "Aging"]
for c in numeric_cols:
    df[c] = pd.to_numeric(df[c], errors="coerce")

# Drop missing critical fields (keys + measures needed for Fact_Sales)
critical = ["Order_Date", "Customer_Id", "Product", "Sales", "Quantity"]
df = df.dropna(subset=critical)

# Remove invalid rows (non-positive sales/quantity)
df = df[(df["Sales"] > 0) & (df["Quantity"] > 0)]

# Standardize text fields (trim whitespace)
text_cols = [
    "Gender", "Device_Type", "Customer_Login_type",
    "Product_Category", "Product", "Order_Priority", "Payment_method"
]
for c in text_cols:
    df[c] = df[c].astype(str).str.strip()

# Remove duplicates
df = df.drop_duplicates(subset=["Order_Date", "Time", "Customer_Id", "Product"])

print("After cleaning:", df.shape)

# Save cleaned dataset
df.to_csv("data_clean/ecommerce_clean.csv", index=False)
print(" ---> Cleaned file saved: data_clean/ecommerce_clean.csv")
