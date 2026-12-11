import pandas as pd
import sqlite3

# Step 1: Load the dataset
df = pd.read_csv("data/superstore.csv", encoding="latin1")

# Step 2: Standardize column names
df.columns = (
    df.columns.str.strip()
    .str.lower()
    .str.replace(" ", "_")
    .str.replace("-", "_")
)

# Step 3: Check duplicate records
duplicates = df.duplicated().sum()
print("Duplicate records:", duplicates)

# Remove exact duplicate records
df = df.drop_duplicates()

# Step 4: Standardize date formats
df["order_date"] = pd.to_datetime(
    df["order_date"], format="%m/%d/%Y"
).dt.strftime("%Y-%m-%d")

df["ship_date"] = pd.to_datetime(
    df["ship_date"], format="%m/%d/%Y"
).dt.strftime("%Y-%m-%d")

# Step 5: Create SQLite database
conn = sqlite3.connect("database/superstore.db")

# Step 6: Store data in the database
df.to_sql(
    "orders",
    conn,
    if_exists="replace",
    index=False
)

# Step 7: Verify the database
cursor = conn.cursor()

cursor.execute("SELECT COUNT(*) FROM orders")
total_records = cursor.fetchone()[0]

print("\nDATABASE CREATED SUCCESSFULLY")
print("-----------------------------")
print("Database name: superstore.db")
print("Table name: orders")
print("Total records:", total_records)
print("Total columns:", len(df.columns))

print("\nCLEANED COLUMN NAMES:")
print(df.columns.tolist())

print("\nSAMPLE DATABASE RECORDS:")

result = pd.read_sql_query(
    "SELECT order_id, category, sales, profit "
    "FROM orders LIMIT 5",
    conn
)

print(result)

# Close database connection
conn.close()