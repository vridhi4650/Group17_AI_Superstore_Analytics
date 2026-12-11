import sqlglot
from sqlglot import exp


def validate_sql(sql):

    if not sql or sql.strip().upper() == "UNSUPPORTED":
        return False, "Unsupported or empty query."

    try:
        statements = sqlglot.parse(sql, read="sqlite")

        # Allow only one SQL statement
        if len(statements) != 1:
            return False, "Multiple SQL statements are not allowed."

        query = statements[0]

        # Allow only SELECT queries
        if not isinstance(query, exp.Select):
            return False, "Only SELECT queries are allowed."

        # Block unsafe operations
        forbidden = (
            exp.Insert,
            exp.Update,
            exp.Delete,
            exp.Drop,
            exp.Create,
            exp.Alter,
            exp.Command
        )

        for node in query.walk():
            if isinstance(node, forbidden):
                return False, "Unsafe SQL operation detected."

        # Check table names
        tables = {
            table.name.lower()
            for table in query.find_all(exp.Table)
        }

        if tables != {"orders"}:
            return False, "Only the orders table is allowed."

        return True, "SQL safety validation passed."

    except Exception:
        return False, "Invalid SQL syntax."


# Test the validator
if __name__ == "__main__":

    test_queries = [
        "SELECT region, SUM(sales) FROM orders GROUP BY region;",
        "DELETE FROM orders;",
        "DROP TABLE orders;",
        "UPDATE orders SET sales = 0;",
        "SELECT * FROM customers;",
        "SELECT * FROM orders; DROP TABLE orders;"
    ]

    for sql in test_queries:

        valid, message = validate_sql(sql)

        print("\nSQL:", sql)
        print("STATUS:", "ACCEPTED" if valid else "REJECTED")
        print("REASON:", message)
        print("-" * 50)