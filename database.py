import sqlite3
from pathlib import Path
from contextlib import closing
import pandas as pd

# Database location
BASE_DIR = Path(__file__).resolve().parent
DB_PATH = BASE_DIR / "database" / "superstore.db"

TABLE_NAME = "orders"


# Create a safe, read-only connection
def get_connection():

    if not DB_PATH.exists():
        raise FileNotFoundError("Database not found.")

    conn = sqlite3.connect(
        DB_PATH.as_uri() + "?mode=ro",
        uri=True
    )

    conn.execute("PRAGMA query_only = ON")

    return conn


# Retrieve data from the database
def get_data(query, params=None):

    with closing(get_connection()) as conn:

        return pd.read_sql_query(
            query,
            conn,
            params=params
        )


# Test database connection
if __name__ == "__main__":

    print("DATABASE CONNECTION SUCCESSFUL")

    result = get_data(
        "SELECT COUNT(*) AS total_records FROM orders"
    )

    print(result)

    print("\nRead-only database connection enabled.")

    # Verify that write operations are blocked
    try:
        with closing(get_connection()) as conn:
            conn.execute(
                "CREATE TABLE safety_test (id INTEGER)"
            )

        print("SAFETY TEST FAILED")

    except sqlite3.OperationalError as error:
        print("Write operation rejected:", error)

        if "readonly" in str(error).lower():
            print("SAFETY TEST PASSED")
        else:
            print("SAFETY TEST INCONCLUSIVE")