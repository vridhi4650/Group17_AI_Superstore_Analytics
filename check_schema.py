from database import get_connection

conn = get_connection()

cursor = conn.cursor()

cursor.execute("PRAGMA table_info(orders)")

columns = cursor.fetchall()

print("DATABASE SCHEMA")
print("Table name: orders\n")

for column in columns:
    print(f"{column[1]} - {column[2]}")

conn.close()