import pandas as pd
from backend.query_engine import run_query


def recommend_by_genre(genre: str):
    """
    Simple genre-based recommendation using SQL LIKE search.
    """
    query = f"""
        SELECT title, type, listed_in, release_year
        FROM netflix_titles
        WHERE listed_in LIKE '%{genre}%'
        LIMIT 10
    """

    df = run_query(query)

    if df is not None and not df.empty:
        return df
    return pd.DataFrame()


