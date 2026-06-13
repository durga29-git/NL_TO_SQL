import sqlite3
import pandas as pd

def execute_query(query):

    conn = sqlite3.connect("sales.db")

    try:
        result = pd.read_sql_query(query, conn)
        return result

    except Exception as e:
        return f"Error : {e}"

    finally:
        conn.close()