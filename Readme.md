# AI Powered Natural Language to SQL

A Streamlit application that converts natural language business questions into SQL queries using Google Gemini, runs the query against a sample SQLite sales database, and displays the results in an interactive table.

Live app: https://nltosql-dzzyh4xzlmbbx9n5en2rvv.streamlit.app/

## Features

- Convert plain English questions into SQL queries
- Validate whether a question can be answered from the available database schema
- Execute only read-only SQL queries
- Display query results in a Streamlit dataframe
- Download generated SQL as a `.sql` file
- Download query results as a `.csv` file
- Uses a sample SQLite database for sales analytics

## Tech Stack

- Python
- Streamlit
- Google Gemini API
- SQLite
- Pandas
- SQLAlchemy
- python-dotenv

## Project Structure

```text
NL_TO_SQL/
|-- app.py              # Main Streamlit application
|-- database.py         # SQLite query execution helper
|-- create_db.py        # Script to create the sample sales database
|-- sales.db            # Sample SQLite database
|-- requirements.txt    # Python dependencies
|-- .gitignore
`-- Readme.md
```

## Database Schema

The app currently works with a single table named `sales`.

| Column | Type |
| --- | --- |
| `order_id` | INTEGER |
| `customer_name` | TEXT |
| `region` | TEXT |
| `product` | TEXT |
| `amount` | REAL |
| `order_date` | DATE |

## Example Questions

You can ask questions such as:

- Show total revenue by customer
- Show total revenue by region
- Show total revenue by product
- Which customer generated the highest revenue?
- Show top 5 customers by revenue
- Show lowest revenue customers

## Getting Started

### 1. Clone the Repository

```bash
git clone <your-repository-url>
cd NL_TO_SQL
```

### 2. Create a Virtual Environment

```bash
python -m venv venv
```

Activate the virtual environment:

```bash
# Windows
venv\Scripts\activate

# macOS/Linux
source venv/bin/activate
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

### 4. Add Your Gemini API Key

Create a `.env` file in the project root:

```env
GEMINI_API_KEY=your_gemini_api_key_here
```

You can generate a Gemini API key from Google AI Studio:

https://aistudio.google.com/app/apikey

### 5. Create the Sample Database

If `sales.db` is not already present, run:

```bash
python create_db.py
```

### 6. Run the Streamlit App

```bash
streamlit run app.py
```

The app will open in your browser, usually at:

```text
http://localhost:8501
```

## Streamlit Cloud Deployment

To deploy this project on Streamlit Community Cloud:

1. Push the project to GitHub.
2. Go to https://share.streamlit.io/
3. Connect your GitHub repository.
4. Set the main file path as `app.py`.
5. Add your Gemini API key in Streamlit secrets or environment variables:

```toml
GEMINI_API_KEY = "your_gemini_api_key_here"
```

6. Deploy the app.

## Safety Notes

The application includes basic SQL safety checks:

- Only `SELECT` and `WITH` queries are allowed.
- Write operations such as `DELETE`, `DROP`, `UPDATE`, `INSERT`, `ALTER`, and `CREATE` are blocked.
- The user question is first validated against the known database schema.
- Unsupported SQLite analytics functions are rejected with a helpful message.

## Limitations

- The current version supports only the sample `sales` table.
- Query quality depends on the Gemini model response.
- The SQL validation layer is helpful for demos and learning projects, but production systems should use stronger database permissions, query parsing, logging, and access controls.

## Author

Built with Streamlit, Google Gemini, SQLite, and Python.
