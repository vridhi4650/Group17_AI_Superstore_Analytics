import pandas as pd
import time

from sql_generator import generate_sql
from sql_validator import validate_sql
from answer_verifier import verify_answer
from database import get_data


tests = [
    ("Show total sales",
     "SELECT SUM(sales) FROM orders"),

    ("Show total profit",
     "SELECT SUM(profit) FROM orders"),

    ("Show total quantity",
     "SELECT SUM(quantity) FROM orders"),

    ("Show average sales",
     "SELECT AVG(sales) FROM orders"),

    ("Show average discount",
     "SELECT AVG(discount) FROM orders"),

    ("Show total sales by region",
     "SELECT region, SUM(sales) FROM orders GROUP BY region"),

    ("Show total profit by category",
     "SELECT category, SUM(profit) FROM orders GROUP BY category"),

    ("Show total sales by segment",
     "SELECT segment, SUM(sales) FROM orders GROUP BY segment"),

    ("Show total quantity by category",
     "SELECT category, SUM(quantity) FROM orders GROUP BY category"),

    ("Show average profit by region",
     "SELECT region, AVG(profit) FROM orders GROUP BY region"),

    ("Show total sales in West",
     "SELECT SUM(sales) FROM orders WHERE region = 'West'"),

    ("Show total sales in East",
     "SELECT SUM(sales) FROM orders WHERE region = 'East'"),

    ("Show total profit in Central",
     "SELECT SUM(profit) FROM orders WHERE region = 'Central'"),

    ("Show total quantity in South",
     "SELECT SUM(quantity) FROM orders WHERE region = 'South'"),

    ("Show total sales for Furniture",
     "SELECT SUM(sales) FROM orders WHERE category = 'Furniture'"),

    ("Show total profit for Technology",
     "SELECT SUM(profit) FROM orders WHERE category = 'Technology'"),

    ("Show top 3 products by sales",
     """SELECT product_name, SUM(sales)
     FROM orders GROUP BY product_name
     ORDER BY SUM(sales) DESC LIMIT 3"""),

    ("Show top 5 states by profit",
     """SELECT state, SUM(profit)
     FROM orders GROUP BY state
     ORDER BY SUM(profit) DESC LIMIT 5"""),

    ("Show bottom 3 products by profit",
     """SELECT product_name, SUM(profit)
     FROM orders GROUP BY product_name
     ORDER BY SUM(profit) ASC LIMIT 3"""),

    ("Show total sales by sub-category",
     """SELECT sub_category, SUM(sales)
     FROM orders GROUP BY sub_category""")
]


def normalize(data):

    rows = []

    for row in data.itertuples(index=False, name=None):

        values = []

        for value in row:

            if pd.isna(value):
                values.append("NULL")

            elif isinstance(value, (int, float)):
                values.append(str(round(float(value), 4)))

            else:
                values.append(str(value).strip().lower())

        rows.append(tuple(values))

    return sorted(rows)


results = []

for i, (question, reference_sql) in enumerate(tests, 1):

    print(f"\nTEST {i}/{len(tests)}: {question}")

    start = time.time()

    sql = ""
    correct = False
    verified = False
    status = "ERROR"
    issues = ""

    try:

        expected = get_data(reference_sql)

        sql = generate_sql(question)

        valid, message = validate_sql(sql)

        if valid:

            actual = get_data(sql)

            correct = (
                normalize(actual) == normalize(expected)
            )

            verification = verify_answer(
                question, sql, actual
            )

            verified = verification["verified"]

            status = "VERIFIED" if verified else "WITHHELD"

            issues = "; ".join(verification["issues"])

        else:

            status = "REJECTED"
            issues = message

    except Exception as error:

        issues = str(error)

    elapsed = round(time.time() - start, 2)

    results.append({
        "question": question,
        "reference_sql": reference_sql,
        "generated_sql": sql,
        "correct": correct,
        "verified": verified,
        "status": status,
        "issues": issues,
        "response_time_seconds": elapsed
    })

    print("Correct:", correct)
    print("Status:", status)
    print("Time:", elapsed, "seconds")

    pd.DataFrame(results).to_csv(
        "evaluation_results.csv", index=False
    )

    time.sleep(2)


df = pd.DataFrame(results)

total = len(df)

correct_before = int(df["correct"].sum())

accepted = df[df["verified"] == True]

correct_after = int(accepted["correct"].sum())

incorrect_before = total - correct_before

incorrect_after = len(accepted) - correct_after

withheld = int((df["status"] == "WITHHELD").sum())

rejected = int((df["status"] == "REJECTED").sum())

errors = int((df["status"] == "ERROR").sum())

print("\n" + "=" * 55)
print("FINAL EVALUATION RESULTS")
print("=" * 55)

print("Total questions:", total)

print("Correct answers before verification:", correct_before)

print("Incorrect or failed answers before verification:",
      incorrect_before)

print("Accuracy before verification:",
      round(correct_before / total * 100, 2), "%")

print("Accepted answers:", len(accepted))

print("Correct accepted answers:", correct_after)

print("Incorrect accepted answers:", incorrect_after)

if len(accepted) > 0:

    print("Accuracy among accepted answers:",
          round(correct_after / len(accepted) * 100, 2), "%")

else:

    print("Accuracy among accepted answers: N/A")

print("Answer coverage:",
      round(len(accepted) / total * 100, 2), "%")

print("Correct accepted answers out of all questions:",
      round(correct_after / total * 100, 2), "%")

print("Withheld answers:", withheld)

print("Rejected answers:", rejected)

print("Execution/API errors:", errors)

print("Withholding rate:",
      round(withheld / total * 100, 2), "%")

print("Average response time:",
      round(df["response_time_seconds"].mean(), 2),
      "seconds")

print("\nResults saved to evaluation_results.csv")