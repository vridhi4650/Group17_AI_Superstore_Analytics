import re
import sqlglot
from sqlglot import exp


def verify_answer(question, sql, data):

    issues = []
    question = question.lower().strip()

    try:
        query = sqlglot.parse_one(sql, read="sqlite")

        columns = {
            c.name.lower()
            for c in query.find_all(exp.Column)
        }

        metrics = {
            "sales": "sales",
            "profit": "profit",
            "quantity": "quantity",
            "units": "quantity",
            "discount": "discount"
        }

        requested_metrics = set()

        # Check requested metrics
        for keyword, column in metrics.items():
            if re.search(r"\b" + keyword + r"\b", question):
                requested_metrics.add(column)

                if column not in columns:
                    issues.append(
                        f"Requested metric '{column}' is missing."
                    )

        # Check aggregation and its metric
        aggregation = None

        if "total" in question:
            aggregation = exp.Sum

        elif "average" in question or "mean" in question:
            aggregation = exp.Avg

        if aggregation:
            functions = list(query.find_all(aggregation))

            if not functions:
                issues.append(
                    "Required aggregation is missing."
                )

            for metric in requested_metrics:
                matched = any(
                    metric in {
                        c.name.lower()
                        for c in f.find_all(exp.Column)
                    }
                    for f in functions
                )

                if not matched:
                    issues.append(
                        f"Incorrect aggregation for '{metric}'."
                    )

        # Check grouping
        dimensions = {
            "region": "region",
            "category": "category",
            "sub-category": "sub_category",
            "segment": "segment",
            "state": "state",
            "city": "city",
            "customer": "customer_name",
            "product": "product_name"
        }

        group = query.args.get("group")
        grouped_columns = set()

        if group:
            grouped_columns = {
                c.name.lower()
                for c in group.find_all(exp.Column)
            }

        for keyword, column in dimensions.items():
            if re.search(
                r"\bby\s+" + re.escape(keyword) + r"s?\b",
                question
            ):
                if column not in grouped_columns:
                    issues.append(
                        f"Missing grouping by '{column}'."
                    )

        # Check regional filters
        where = query.args.get("where")

        regions = ["central", "east", "south", "west"]

        requested_regions = {
            region for region in regions
            if re.search(r"\b" + region + r"\b", question)
        }

        if requested_regions:
            filtered_regions = set()

            if where:
                for condition in where.find_all(exp.EQ):
                    left = condition.this
                    right = condition.expression

                    if (
                        isinstance(left, exp.Column)
                        and left.name.lower() == "region"
                        and isinstance(right, exp.Literal)
                        and right.is_string
                    ):
                        filtered_regions.add(
                            right.this.lower()
                        )

                for condition in where.find_all(exp.In):
                    if (
                        isinstance(condition.this, exp.Column)
                        and condition.this.name.lower() == "region"
                    ):
                        for value in condition.expressions:
                            if isinstance(value, exp.Literal):
                                filtered_regions.add(
                                    str(value.this).lower()
                                )

            if requested_regions != filtered_regions:
                issues.append(
                    "Requested regional filter does not match."
                )

        # Check ranking direction
        order = query.args.get("order")

        if re.search(r"\b(highest|top|most)\b", question):
            if not order:
                issues.append("Descending ranking is missing.")
            elif not order.expressions[0].args.get("desc"):
                issues.append("Incorrect ranking direction.")

        if re.search(r"\b(lowest|bottom|least)\b", question):
            if not order:
                issues.append("Ascending ranking is missing.")
            elif order.expressions[0].args.get("desc"):
                issues.append("Incorrect ranking direction.")

        # Check top/bottom N limit
        ranking = re.search(
            r"\b(?:top|bottom)\s+(\d+)\b",
            question
        )

        if ranking:
            expected_limit = int(ranking.group(1))
            limit = query.args.get("limit")

            if (
                not limit
                or limit.expression.name != str(expected_limit)
            ):
                issues.append("Incorrect ranking limit.")

        # Check returned results
        if data is None or data.empty:
            issues.append("Query returned no results.")

        elif data.isnull().all().all():
            issues.append("Query returned only null values.")

    except Exception:
        issues.append("Unable to verify the query.")

    return {
        "verified": len(issues) == 0,
        "issues": issues
    }


if __name__ == "__main__":

    from database import get_data

    tests = [
        (
            "Correct query",
            "Show total sales by region",
            "SELECT region, SUM(sales) FROM orders GROUP BY region"
        ),
        (
            "Wrong metric",
            "Show total sales by region",
            "SELECT region, SUM(profit) FROM orders GROUP BY region"
        ),
        (
            "Wrong grouping",
            "Show total sales by region",
            "SELECT category, SUM(sales) FROM orders GROUP BY category"
        ),
        (
            "Wrong aggregation",
            "Show total sales by region",
            "SELECT region, AVG(sales) FROM orders GROUP BY region"
        ),
        (
            "Wrong filter",
            "Show total sales in West",
            "SELECT SUM(sales) FROM orders WHERE region = 'East'"
        ),
        (
            "Correct filter",
            "Show total sales in West",
            "SELECT SUM(sales) FROM orders WHERE region = 'West'"
        ),
        (
            "Wrong ranking",
            "Show top 3 products by sales",
            """SELECT product_name, SUM(sales)
            FROM orders GROUP BY product_name
            ORDER BY SUM(sales) ASC LIMIT 3"""
        ),
        (
            "Correct ranking",
            "Show top 3 products by sales",
            """SELECT product_name, SUM(sales)
            FROM orders GROUP BY product_name
            ORDER BY SUM(sales) DESC LIMIT 3"""
        )
    ]

    for name, question, sql in tests:

        result = verify_answer(
            question, sql, get_data(sql)
        )

        print("\nTEST:", name)
        print("QUESTION:", question)
        print(
            "STATUS:",
            "VERIFIED" if result["verified"] else "WITHHELD"
        )
        print("ISSUES:", result["issues"])
        print("-" * 50)