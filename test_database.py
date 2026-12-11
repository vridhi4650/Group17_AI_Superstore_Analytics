
from database import get_data

queries = {
    "Total Sales":
        "SELECT SUM(sales) AS total_sales FROM orders",

    "Total Profit":
        "SELECT SUM(profit) AS total_profit FROM orders",

    "Units Sold":
        "SELECT SUM(quantity) AS units_sold FROM orders",

    "Sales by Category":
        """
        SELECT category, SUM(sales) AS total_sales
        FROM orders
        GROUP BY category
        ORDER BY total_sales DESC
        """,

    "Profit by Region":
        """
        SELECT region, SUM(profit) AS total_profit
        FROM orders
        GROUP BY region
        ORDER BY total_profit DESC
        """
}

for name, query in queries.items():
    print("\n", name)
    print(get_data(query))
