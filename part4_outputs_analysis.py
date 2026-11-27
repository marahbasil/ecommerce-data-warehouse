import os
import pandas as pd
import matplotlib.pyplot as plt


os.makedirs("outputs", exist_ok=True)

# Load DW tables
fact = pd.read_csv("dw/Fact_Sales.csv")
dim_product = pd.read_csv("dw/Dim_Product.csv")
dim_date = pd.read_csv("dw/Dim_Date.csv")

required_fact_cols = {"product_key", "date_key", "Sales"}
required_prod_cols = {"product_key", "Product", "Product_Category"}
required_date_cols = {"date_key", "order_date", "year", "month"}

missing_fact = required_fact_cols - set(fact.columns)
missing_prod = required_prod_cols - set(dim_product.columns)
missing_date = required_date_cols - set(dim_date.columns)

if missing_fact:
    raise ValueError(f"Fact_Sales is missing columns: {missing_fact}")
if missing_prod:
    raise ValueError(f"Dim_Product is missing columns: {missing_prod}")
if missing_date:
    raise ValueError(f"Dim_Date is missing columns: {missing_date}")


# Merge for readable analysis
df = (
    fact.merge(dim_product, on="product_key", how="left")
        .merge(dim_date[["date_key", "order_date", "year", "month"]], on="date_key", how="left")
)

# Ensure order_date is datetime
df["order_date"] = pd.to_datetime(df["order_date"], errors="coerce")

# If item_price not found, compute it if possible
if "item_price" not in df.columns and "Quantity" in df.columns:
    df["item_price"] = df["Sales"] / df["Quantity"].replace(0, pd.NA)


# Output 1: Top 10 products by total Sales
top_products = (
    df.groupby(["Product", "Product_Category"], as_index=False)["Sales"]
      .sum()
      .sort_values("Sales", ascending=False)
      .head(10)
)

top_products.to_csv("outputs/top_10_products_by_sales.csv", index=False)

plt.figure()
plt.bar(top_products["Product"].astype(str), top_products["Sales"])
plt.xticks(rotation=45, ha="right")
plt.title("Top 10 Products by Total Sales")
plt.xlabel("Product")
plt.ylabel("Total Sales")
plt.tight_layout()
plt.savefig("outputs/top_10_products_by_sales.png", dpi=200)
plt.close()


# Output 2: Sales by Product Category
sales_by_category = (
    df.groupby("Product_Category", as_index=False)["Sales"]
      .sum()
      .sort_values("Sales", ascending=False)
)

sales_by_category.to_csv("outputs/sales_by_category.csv", index=False)

plt.figure()
plt.bar(sales_by_category["Product_Category"].astype(str), sales_by_category["Sales"])
plt.xticks(rotation=45, ha="right")
plt.title("Total Sales by Product Category")
plt.xlabel("Product Category")
plt.ylabel("Total Sales")
plt.tight_layout()
plt.savefig("outputs/sales_by_category.png", dpi=200)
plt.close()

# Output 3: Monthly Sales Trend
df = df.dropna(subset=["order_date"]).copy()
df["year_month_period"] = df["order_date"].dt.to_period("M")

monthly_sales = (
    df.groupby("year_month_period", as_index=False)["Sales"]
      .sum()
      .sort_values("year_month_period")
)

monthly_sales["year_month"] = monthly_sales["year_month_period"].astype(str)
monthly_sales.drop(columns=["year_month_period"], inplace=True)

monthly_sales.to_csv("outputs/monthly_sales_trend.csv", index=False)

plt.figure()
plt.plot(monthly_sales["year_month"], monthly_sales["Sales"])
plt.xticks(rotation=45, ha="right")
plt.title("Monthly Sales Trend")
plt.xlabel("Year-Month")
plt.ylabel("Total Sales")
plt.tight_layout()
plt.savefig("outputs/monthly_sales_trend.png", dpi=200)
plt.close()


# Output 4: Average item_price by category (if available)
if "item_price" in df.columns:
    avg_item_price_by_category = (
        df.groupby("Product_Category", as_index=False)["item_price"]
          .mean()
          .sort_values("item_price", ascending=False)
    )

    avg_item_price_by_category.to_csv("outputs/avg_item_price_by_category.csv", index=False)

    plt.figure()
    plt.bar(avg_item_price_by_category["Product_Category"].astype(str),
            avg_item_price_by_category["item_price"])
    plt.xticks(rotation=45, ha="right")
    plt.title("Average Unit Price (item_price) by Category")
    plt.xlabel("Product Category")
    plt.ylabel("Average Unit Price")
    plt.tight_layout()
    plt.savefig("outputs/avg_item_price_by_category.png", dpi=200)
    plt.close()


print("Outputs created in /outputs:")
print("- top_10_products_by_sales.csv + .png")
print("- sales_by_category.csv + .png")
print("- monthly_sales_trend.csv + .png")
if "item_price" in df.columns:
    print("- avg_item_price_by_category.csv + .png")
else:
    print("- item_price not found and could not be computed (Quantity missing or invalid)")
