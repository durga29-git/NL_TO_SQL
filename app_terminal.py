import os
import google.generativeai as genai
import streamlit as st


from dotenv import load_dotenv
from database import execute_query

# --------------------------------------------------
# Load Environment Variables
# --------------------------------------------------
load_dotenv()

genai.configure(
    api_key=os.getenv("GEMINI_API_KEY")
)

model = genai.GenerativeModel("gemini-2.5-flash")

# --------------------------------------------------
# Database Schema
# --------------------------------------------------
SCHEMA = """
Table Name: sales

Columns:
order_id INTEGER
customer_name TEXT
region TEXT
product TEXT
amount REAL
order_date DATE
"""

# --------------------------------------------------
# Validate Business Question
# --------------------------------------------------
def validate_business_question(question):

    prompt = f"""
You are a database assistant.

Database contains ONLY the following schema:

{SCHEMA}

Determine whether the user's question can be answered
using ONLY the above schema.

Return ONLY one word:

VALID

or

INVALID

User Question:
{question}
"""

    try:
        response = model.generate_content(prompt)

        result = response.text.strip().upper()

        if "VALID" in result:
            return True

        return False

    except Exception as e:
        print(f"\n❌ Validation Error: {e}")
        return False


# --------------------------------------------------
# Generate SQL
# --------------------------------------------------
def generate_sql(question):

    prompt = f"""
You are an expert SQL developer.

Database Schema:

{SCHEMA}

Rules:
1. Generate ONLY SQL.
2. Use ONLY the schema provided.
3. Do NOT explain anything.
4. Return ONLY SQL query.

Question:
{question}
"""

    try:

        response = model.generate_content(prompt)

        sql = response.text.strip()

        sql = sql.replace("```sql", "")
        sql = sql.replace("```", "")
        sql = sql.strip()

        return sql

    except Exception as e:

        print(f"\n❌ SQL Generation Error: {e}")
        return None


# --------------------------------------------------
# Validate SQL
# --------------------------------------------------
# --------------------------------------------------
# Validate SQL
# --------------------------------------------------
def validate_sql(sql):

    if not sql:
        return False, "❌ Empty SQL generated."

    sql_upper = sql.upper().strip()

    # Allow SELECT and CTE (WITH)
    if not (
        sql_upper.startswith("SELECT")
        or sql_upper.startswith("WITH")
    ):
        return False, (
            "⚠️ The generated query is not a valid read-only query."
        )

    # Block dangerous SQL
    blocked_keywords = [
        "DELETE",
        "DROP",
        "UPDATE",
        "INSERT",
        "TRUNCATE",
        "ALTER",
        "CREATE",
        "MERGE"
    ]

    for keyword in blocked_keywords:

        if keyword in sql_upper:
            return False, (
                f"🚫 Unsafe SQL operation detected ({keyword}). "
                "Only read-only queries are allowed."
            )

    # Unsupported SQLite Functions
    unsupported_keywords = [
        "PERCENTILE_CONT",
        "MEDIAN",
        "STDDEV",
        "VARIANCE"
    ]

    for keyword in unsupported_keywords:

        if keyword in sql_upper:
            return False, (
                f"⚠️ The requested analysis requires '{keyword}', "
                "which is not supported by the current SQLite database.\n\n"
                "Try asking:\n"
                "- Show total revenue by customer\n"
                "- Show lowest revenue customers\n"
                "- Show bottom 5 customers by revenue"
            )

    return True, "VALID"

# --------------------------------------------------
# Main Application
# --------------------------------------------------
print("\n===================================")
print(" AI Powered Natural Language to SQL")
print("===================================\n")

while True:

    question = input("Ask Question (or type exit): ")

    if question.lower() == "exit":
        print("\n👋 Exiting Application...")
        break

    # --------------------------------------
    # Step 1: Validate User Question
    # --------------------------------------
    is_valid_question = validate_business_question(question)

    if not is_valid_question:

        print("\n⚠️ Warning:")
        print("The requested information is not available in the database.")
        print("Available Table: sales")
        print("Available Columns:")
        print(" - order_id")
        print(" - customer_name")
        print(" - region")
        print(" - product")
        print(" - amount")
        print(" - order_date")
        print()

        continue

    # --------------------------------------
    # Step 2: Generate SQL
    # --------------------------------------
    sql_query = generate_sql(question)

    if not sql_query:

        print("\n❌ Failed to generate SQL.\n")
        continue

    print("\nGenerated SQL:")
    print(sql_query)

    # --------------------------------------
    # Step 3: Validate SQL
    # --------------------------------------
    is_valid_sql, message = validate_sql(sql_query)

    if not is_valid_sql:

        print(f"\n{message}\n")
        continue

    # --------------------------------------
    # Step 4: Execute Query
    # --------------------------------------
    try:

        result = execute_query(sql_query)

        if isinstance(result, str):

            print("\n❌ SQL Execution Error")
            print(result)
            print()

        elif result.empty:

            print("\n⚠️ No matching records found.\n")

        else:

            print("\nResults:")
            print(result)
            print()

    except Exception as e:

        print(f"\n❌ Unexpected Error: {e}\n")