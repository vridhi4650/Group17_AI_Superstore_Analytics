
from sql_generator import generate_sql
from sql_validator import validate_sql
from database import get_data
from answer_verifier import verify_answer


def process_question(question):

    # Step 1: Generate SQL
    try:
        sql = generate_sql(question)

    except Exception as error:
        print("AI ERROR:", type(error).__name__, str(error))

        return {
            "status": "error",
            "message": "AI service is currently unavailable."
        }

    # Step 2: SQL safety validation
    valid, message = validate_sql(sql)

    if not valid:
        return {
            "status": "rejected",
            "sql": sql,
            "message": message
        }

    # Step 3: Execute SQL
    try:
        result = get_data(sql)

    except Exception as error:
        return {
            "status": "error",
            "sql": sql,
            "message": str(error)
        }

    # Step 4: Verify the answer
    verification = verify_answer(
        question, sql, result
    )

    # Step 5: Withhold incorrect answers
    if not verification["verified"]:
        return {
            "status": "withheld",
            "sql": sql,
            "message": "Answer failed verification.",
            "issues": verification["issues"]
        }

    # Step 6: Return verified results
    return {
        "status": "success",
        "sql": sql,
        "message": "Answer passed verification checks.",
        "verified": True,
        "data": result
    }


# Test integrated system
if __name__ == "__main__":

    question = "Show total sales by region"

    print("USER QUESTION:")
    print(question)

    output = process_question(question)

    print("\nGENERATED SQL:")
    print(output.get("sql", "Not available"))

    print("\nSTATUS:")
    print(output["status"])

    print("\nMESSAGE:")
    print(output["message"])

    if output["status"] == "success":

        print("\nVERIFICATION: PASSED")

        print("\nVERIFIED QUERY RESULTS:")
        print(output["data"].to_string(index=False))

    elif output["status"] == "withheld":

        print("\nVERIFICATION: FAILED")
        print("ISSUES:", output["issues"])
        print("Answer withheld.")
