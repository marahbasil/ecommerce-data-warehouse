import pandas as pd
import os

# Create dw folder if not exists
os.makedirs("dw", exist_ok=True)


# Load CLEAN data
df = pd.read_csv("data_clean/ecommerce_clean.csv")
df["Order_Date"] = pd.to_datetime(df["Order_Date"], errors="coerce")
print("Clean data loaded:", df.shape)


# Transform: Date attributes
df["date_key"] = df["Order_Date"].dt.strftime("%Y%m%d").astype(int)
df["year"] = df["Order_Date"].dt.year
df["month"] = df["Order_Date"].dt.month
df["day"] = df["Order_Date"].dt.day


# DIMENSION TABLES
# Dim_Date
dim_date = (
    df[["date_key", "Order_Date", "year", "month", "day"]]
    .drop_duplicates()
    .rename(columns={"Order_Date": "order_date"})
)

# Dim_Product
dim_product = (
    df[["Product", "Product_Category"]]
    .drop_duplicates()
    .reset_index(drop=True)
)
dim_product["product_key"] = dim_product.index + 1

# Dim_Customer
dim_customer = (
    df[["Customer_Id", "Gender", "Customer_Login_type", "Device_Type"]]
    .drop_duplicates()
    .reset_index(drop=True)
)
dim_customer["customer_key"] = dim_customer.index + 1

# Dim_Order
dim_order = (
    df[["Order_Priority", "Payment_method"]]
    .drop_duplicates()
    .reset_index(drop=True)
)
dim_order["order_key"] = dim_order.index + 1

# Dim_Gender
dim_gender = (
    df[["Gender"]]
    .drop_duplicates()
    .reset_index(drop=True)
)
dim_gender["gender_key"] = dim_gender.index + 1


# FACT TABLE (joins to get keys)
fact = df.merge(dim_product, on=["Product", "Product_Category"], how="left")

fact = fact.merge(
    dim_customer,
    on=["Customer_Id", "Gender", "Customer_Login_type", "Device_Type"],
    how="left",
)

fact = fact.merge(dim_order, on=["Order_Priority", "Payment_method"], how="left")

# Join Dim_Gender to get gender_key
fact = fact.merge(dim_gender, on=["Gender"], how="left")

# ===============================
# Build Fact_Sales
fact_sales = fact[
    [
        "date_key",
        "product_key",
        "customer_key",
        "order_key",
        "gender_key",
        "Sales",
        "Quantity",
        "Profit",
        "Discount",
        "Shipping_Cost",
    ]
].copy()

# Derived measure: unit item price
fact_sales["item_price"] = (fact_sales["Sales"] / fact_sales["Quantity"]).round(2)


# SAVE (LOAD data)
dim_date.to_csv("dw/Dim_Date.csv", index=False)
dim_product.to_csv("dw/Dim_Product.csv", index=False)
dim_customer.to_csv("dw/Dim_Customer.csv", index=False)
dim_order.to_csv("dw/Dim_Order.csv", index=False)
dim_gender.to_csv("dw/Dim_Gender.csv", index=False)
fact_sales.to_csv("dw/Fact_Sales.csv", index=False)

print("\n Files written:")
print("Dim_Date:", dim_date.shape)
print("Dim_Product:", dim_product.shape)
print("Dim_Customer:", dim_customer.shape)
print("Dim_Order:", dim_order.shape)
print("Dim_Gender:", dim_gender.shape)
print("Fact_Sales:", fact_sales.shape)
print("Fact_Sales columns:", fact_sales.columns.tolist())
