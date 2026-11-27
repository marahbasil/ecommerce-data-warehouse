import sqlite3
import pandas as pd
import os

# Setup SQLite database
os.makedirs("outputs", exist_ok=True)
conn = sqlite3.connect("outputs/ecommerce_dw.db")


# Load DW tables
fact = pd.read_csv("dw/Fact_Sales.csv")
dim_product = pd.read_csv("dw/Dim_Product.csv")
dim_customer = pd.read_csv("dw/Dim_Customer.csv")
dim_date = pd.read_csv("dw/Dim_Date.csv")
dim_gender = pd.read_csv("dw/Dim_Gender.csv")


# Write tables to SQLite
fact.to_sql("Fact_Sales", conn, if_exists="replace", index=False)
dim_product.to_sql("Dim_Product", conn, if_exists="replace", index=False)
dim_customer.to_sql("Dim_Customer", conn, if_exists="replace", index=False)
dim_date.to_sql("Dim_Date", conn, if_exists="replace", index=False)
dim_gender.to_sql("Dim_Gender", conn, if_exists="replace", index=False)

print(" --> Tables loaded into SQLite database")


# SQL Query 1: Top 5 products by total sales
query1 = """
SELECT p.Product,
       SUM(f.Sales) AS total_sales
FROM Fact_Sales f
JOIN Dim_Product p ON f.product_key = p.product_key
GROUP BY p.Product
ORDER BY total_sales DESC
LIMIT 5;
"""
top_products_sql = pd.read_sql_query(query1, conn)
top_products_sql.to_csv("outputs/sql_top_5_products.csv", index=False)


# SQL Query 2: Total sales by Gender (USING Dim_Gender)
query2 = """
SELECT g.Gender,
       SUM(f.Sales) AS total_sales
FROM Fact_Sales f
JOIN Dim_Gender g ON f.gender_key = g.gender_key
GROUP BY g.Gender
ORDER BY total_sales DESC;
"""
sales_by_gender_sql = pd.read_sql_query(query2, conn)
sales_by_gender_sql.to_csv("outputs/sql_sales_by_gender.csv", index=False)


# SQL Query 3: Monthly sales trend (SQL)
query3 = """
SELECT d.year,
       d.month,
       SUM(f.Sales) AS total_sales
FROM Fact_Sales f
JOIN Dim_Date d ON f.date_key = d.date_key
GROUP BY d.year, d.month
ORDER BY d.year, d.month;
"""
monthly_sales_sql = pd.read_sql_query(query3, conn)
monthly_sales_sql.to_csv("outputs/sql_monthly_sales_trend.csv", index=False)

conn.close()

print("SQL outputs saved in /outputs:")
print("- sql_top_5_products.csv")
print("- sql_sales_by_gender.csv")
print("- sql_monthly_sales_trend.csv")
print("SQLite DB saved: outputs/ecommerce_dw.db")
