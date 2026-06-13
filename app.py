import os
import google.generativeai as genai
import streamlit as st

from dotenv import load_dotenv
from database import execute_query

# st.title("THIS IS MY NL TO SQL APPLICATION")
# --------------------------------------------------
# Load Environment Variables
# --------------------------------------------------
load_dotenv()
print("API Key:", os.getenv("GEMINI_API_KEY"))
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

        return result == "VALID"

    except Exception as e:
        st.error(f"Validation Error: {e}")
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

        st.error(f"SQL Generation Error: {e}")
        return None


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
# Streamlit UI
# --------------------------------------------------

st.set_page_config(
    page_title="AI Powered NL to SQL",
    page_icon="🤖",
    layout="wide"
)

# -------------------------
# Custom Styling
# -------------------------
st.markdown("""
<style>

.main {
    padding-top: 1rem;
}

.header {
    text-align: center;
    padding: 20px;
    border-radius: 10px;
    background-color: #0E1117;
    color: white;
    margin-bottom: 20px;
}

.small-text {
    color: #A0A0A0;
    text-align: center;
}

</style>
""", unsafe_allow_html=True)

# -------------------------
# Header
# -------------------------
st.markdown("""
<div class="header">
    <h1>🤖 AI Powered Natural Language to SQL</h1>
    <p>Generate SQL Queries using Google Gemini AI</p>
</div>
""", unsafe_allow_html=True)

st.info("""
### 💡 Sample Questions You Can Ask

📊 Revenue Analysis
- Show total revenue by customer
- Show total revenue by region
- Show total revenue by product
- Which customer generated the highest revenue?
- Show top 5 customers by revenue

""")

# -------------------------
# Sidebar
# -------------------------
with st.sidebar:

    st.header("📌 Application Info")

    st.success("NL to SQL Generator")

    st.markdown("""
### Technologies Used

- Python
- Streamlit
- Google Gemini
- SQLAlchemy
- Pandas
""")

    st.markdown("---")

    st.header("📊 Available Schema")

    st.code("""
sales

order_id
customer_name
region
product
amount
order_date
""")

# -------------------------
# Dashboard Metrics
# -------------------------
col1, col2, col3 = st.columns(3)

with col1:
    st.metric(
        label="Database",
        value="Sales"
    )

with col2:
    st.metric(
        label="AI Model",
        value="Gemini"
    )

with col3:
    st.metric(
        label="Query Mode",
        value="Read Only"
    )

st.markdown("---")

# -------------------------
# Input Section
# -------------------------
st.subheader("Ask Your Question")

question = st.text_area(
    "",
    placeholder="Example: Show top 5 customers by revenue",
    height=120
)

generate_button = st.button(
    "🚀 Generate SQL & Execute Query",
    use_container_width=True
)

# -------------------------
# Processing
# -------------------------
if generate_button:

    if not question.strip():

        st.warning("Please enter a question.")
        st.stop()

    # Step 1
    with st.spinner("🔍 Validating question..."):

        is_valid_question = validate_business_question(question)

    if not is_valid_question:

        st.error(
            "The requested information is not available in the database."
        )

        st.info("""
Available Table: sales

Available Columns:
- order_id
- customer_name
- region
- product
- amount
- order_date
""")

        st.stop()

    # Step 2
    with st.spinner("🤖 Generating SQL..."):

        sql_query = generate_sql(question)

    if not sql_query:

        st.error("Failed to generate SQL.")
        st.stop()

    # SQL Section
    st.markdown("---")
    st.subheader("📝 Generated SQL")

    st.code(
        sql_query,
        language="sql"
    )

    st.download_button(
        label="📥 Download SQL",
        data=sql_query,
        file_name="generated_query.sql",
        mime="text/plain"
    )

    # Step 3
    is_valid_sql, message = validate_sql(sql_query)

    if not is_valid_sql:

        st.error(message)
        st.stop()

    # Step 4
    try:

        with st.spinner("⚡ Executing Query..."):

            result = execute_query(sql_query)

        if isinstance(result, str):

            st.error("SQL Execution Error")

            st.code(result)

        elif result.empty:

            st.warning("No matching records found.")

        else:

            st.markdown("---")

            st.subheader("📊 Query Results")

            st.dataframe(
                result,
                use_container_width=True
            )

            st.success(
                f"Successfully returned {len(result)} row(s)"
            )

            csv = result.to_csv(index=False)

            st.download_button(
                label="📥 Download Results",
                data=csv,
                file_name="query_results.csv",
                mime="text/csv"
            )

    except Exception as e:

        st.error(
            f"Unexpected Error: {e}"
        )

# -------------------------
# Footer
# -------------------------
st.markdown("---")

st.caption(
    "Developed using Streamlit • Google Gemini • SQLAlchemy • Pandas"
)