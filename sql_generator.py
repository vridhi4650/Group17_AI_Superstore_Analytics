
import os
import time
from pathlib import Path
from dotenv import load_dotenv
from google import genai
from google.genai import errors
from database import get_connection


# Load Gemini API key
env_path = Path(__file__).resolve().parent / ".env"
load_dotenv(dotenv_path=env_path, override=True)


# Primary and fallback models
MODEL = "gemini-2.5-flash"

FALLBACK_MODELS = (
    "gemini-2.5-flash-lite",
    "gemini-3.1-flash-lite"
)


# Retrieve actual database schema
def get_schema():

    conn = get_connection()

    try:
        cursor = conn.cursor()
        cursor.execute("PRAGMA table_info(orders)")
        columns = cursor.fetchall()

        schema = "Table: orders\n"

        for column in columns:
            schema += f"{column[1]} {column[2]}\n"

        return schema

    finally:
        conn.close()


# Convert natural language into SQL
def generate_sql(question):

    schema = get_schema()

    prompt = f"""
You are an expert SQLite data analyst.

Convert the user's question into a valid SQLite query.

Database schema:
{schema}

Rules:
1. Use only the orders table.
2. Use only the provided column names.
3. Generate only read-only SELECT queries.
4. Never generate INSERT, UPDATE, DELETE,
   DROP, ALTER or CREATE statements.
5. Use appropriate aggregation and grouping.
6. Do not invent columns or tables.
7. Return only the SQL query.
8. Do not include explanations or markdown.
9. If the question cannot be answered using
   this database, return UNSUPPORTED.
10. Do not guess ambiguous business metrics.

User question:
{question}
"""

    api_key = os.getenv("GEMINI_API_KEY", "").strip()

    if not api_key:
        raise ValueError(
            "GEMINI_API_KEY is missing from .env"
        )

    client = genai.Client(api_key=api_key)

    last_error = None

    for model in (MODEL, *FALLBACK_MODELS):

        for attempt in range(2):

            try:
                response = client.models.generate_content(
                    model=model,
                    contents=prompt
                )

                sql = (response.text or "").strip()

                sql = sql.replace("```sql", "")
                sql = sql.replace("```", "")
                sql = sql.strip()

                if not sql:
                    raise ValueError(
                        "Gemini returned an empty SQL response."
                    )

                print("Gemini model used:", model)

                return sql

            except errors.APIError as error:

                last_error = error
                code = error.code

                print(f"Gemini model {model}: HTTP {code}")

                if code == 404:
                    break

                if code not in (429, 500, 502, 503, 504):
                    raise

                if attempt == 0:
                    time.sleep(3)

    raise RuntimeError(
        "All configured Gemini models failed. "
        "Check quota or try again later."
    ) from last_error


# Test SQL generation
if __name__ == "__main__":

    question = "Show total sales by region"

    print("USER QUESTION:")
    print(question)

    print("\nGENERATED SQL:")
    print(generate_sql(question))
