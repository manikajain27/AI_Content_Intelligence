import pandas as pd
from backend.db import get_connection

def run_query(sql_query):
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute(sql_query)

    # Get column names
    columns = [col[0] for col in cursor.description]

    # Fetch data
    rows = cursor.fetchall()

    cursor.close()
    conn.close()

    # Return DataFrame
    return pd.DataFrame(rows, columns=columns)