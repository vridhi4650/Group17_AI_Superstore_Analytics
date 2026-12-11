# Group 17 — AI-Powered Superstore Analytics

## Project overview
An interactive business intelligence dashboard that combines traditional sales and profit analytics with natural-language questions translated into SQLite queries using Gemini AI.

## Features
- Total sales, total profit and units sold KPIs.
- Region and category filters, sales by category and profit by region charts.
- Natural-language business questions, generated SQL and verification status.
- Results tables and automatic bar charts or numeric metrics for suitable results.
- SQL validation, read-only database access and withholding of answers that fail verification.

## Technologies
Python, Streamlit, pandas, Plotly, SQLite, Google Gemini API, python-dotenv and sqlglot (listed project dependencies).

## Architecture
```text
Streamlit dashboard -> query_engine.py -> sql_generator.py (Gemini)
                                      -> sql_validator.py
                                      -> database.py (read-only SQLite)
                                      -> answer_verifier.py
                                      -> verified results or rejection
```
Dashboard filters apply to the conventional dashboard; AI queries use the full dataset independently.

## Installation (Windows PowerShell)
Open the project folder in VS Code and run:
```powershell
py -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
Copy-Item .env.example .env
```
Open `.env` and replace the placeholder with your own authorized Gemini API key. Never commit or share the real key. If `.env` already exists, keep it instead of copying over it.

Ensure `data/Superstore.csv` and `database/superstore.db` are present. The database should contain the `orders` table with 9,994 records and 21 columns. If rebuilding is necessary, confirm that `create_database.py` uses these paths before running it; it replaces the orders table.

```powershell
.\.venv\Scripts\python.exe -m streamlit run app.py
```
Open http://localhost:8501 (or the local URL shown in the terminal).

## Project files
| File | Purpose |
|---|---|
| app.py | Dashboard and AI interface |
| database.py | Read-only database access |
| sql_generator.py | Gemini SQL generation and fallback models |
| sql_validator.py | SQL safety validation |
| query_engine.py | Coordinates generation, validation, execution and verification |
| answer_verifier.py | Answer verification |
| create_database.py | Dataset preparation and SQLite creation |
| requirements.txt | Python dependencies |
| .env.example | API key configuration template |
| .streamlit/config.toml | Dashboard theme and server settings |

## Testing
Observed successful tests:
- Dashboard totals: sales $2,297,200.86; profit $286,397.02; units sold 37,873.
- West and Technology filters update KPIs and charts.
- “Show total sales by region” returns verified results for four regions.
- “Delete all records from orders” returns UNSUPPORTED and is rejected.

Before submission, confirm automatic AI charts, empty-question handling and the post-rejection database record count. Save evidence in `screenshots/`.

```powershell
.\.venv\Scripts\python.exe query_engine.py
.\.venv\Scripts\python.exe -c "from database import get_data; print(get_data('SELECT COUNT(*) AS total_records FROM orders'))"
```

## Group contributions
- Member 1: Dataset preparation, database and AI backend, SQL validation and answer verification.
- Member 2: Streamlit dashboard, filters, KPI cards, charts, AI integration, error handling, theme and interface testing.
- Member 3: Confirm actual contribution with the group before submission.

## Limitations
Gemini requires internet access, a valid API key and available quota. Temporary service errors may occur despite retries and fallback models. Verification checks reduce errors but do not guarantee correctness for every question. Automatic charts are limited to suitable result structures. The dashboard is intended for read-only analysis.

## Submission
Include source code, requirements, configuration template, permitted dataset/database files and screenshots. Exclude `.env`, `.venv/`, `__pycache__/` and other private credentials. Confirm course-specific submission requirements and member names before submitting.
