import streamlit as st
import sys
import os

# ---------------------------------------------------
# Fix Import Path
# ---------------------------------------------------
ROOT_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
if ROOT_DIR not in sys.path:
    sys.path.append(ROOT_DIR)

from backend.nl_to_sql import convert_to_sql
from backend.query_engine import run_query
from backend.recommender import recommend_by_genre

# ---------------------------------------------------
# Page Config
# ---------------------------------------------------
st.set_page_config(
    page_title="Cinematic AI Movie Agent",
    layout="wide"
)

# ---------------------------------------------------
# PREMIUM BEHANCE STYLE CSS
# ---------------------------------------------------
st.markdown("""
<style>

@import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;600;800&display=swap');

html, body, [class*="css"] {
    font-family: 'Inter', sans-serif;
    background-color: #0B0F19;
    color: #F5F7FA;
}

.main {
    background-color: #0B0F19;
}

.hero {
    padding: 80px 0px;
    text-align: center;
}

.hero-title {
    font-size: 60px;
    font-weight: 800;
    background: linear-gradient(90deg, #8A2BE2, #FF4D6D);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
}

.hero-sub {
    font-size: 18px;
    color: #A0AEC0;
    margin-top: 10px;
}

.glass-card {
    background: rgba(255, 255, 255, 0.05);
    backdrop-filter: blur(12px);
    padding: 25px;
    border-radius: 15px;
    transition: 0.3s ease-in-out;
}

.glass-card:hover {
    transform: translateY(-5px);
    background: rgba(255, 255, 255, 0.08);
}

.movie-title {
    font-weight: 600;
    font-size: 16px;
    margin-bottom: 5px;
}

.movie-meta {
    font-size: 13px;
    color: #A0AEC0;
}

button[kind="primary"] {
    background: linear-gradient(90deg, #8A2BE2, #FF4D6D);
    border: none;
}

</style>
""", unsafe_allow_html=True)


# ---------------------------------------------------
# HERO SECTION
# ---------------------------------------------------
st.markdown("""
<div class="hero">
    <div class="hero-title">Cinematic AI</div>
    <div class="hero-sub">Discover. Analyze. Recommend. Powered by AI.</div>
</div>
""", unsafe_allow_html=True)


# ---------------------------------------------------
# MODE SELECT
# ---------------------------------------------------
mode = st.radio("", ["Ask AI", "Recommendations"], horizontal=True)


# ===================================================
# ASK AI MODE
# ===================================================
if mode == "Ask AI":

    question = st.text_input("Ask something about movies...")

    if st.button("Search", type="primary"):

        if question.strip():

            try:
                sql_query = convert_to_sql(question)
                result = run_query(sql_query)

                st.markdown("### Generated SQL")
                st.code(sql_query, language="sql")

                if result is not None and not result.empty:

                    st.markdown("### Results")

                    cols = st.columns(4)

                    for i, (_, row) in enumerate(result.iterrows()):
                        with cols[i % 4]:
                            st.markdown(f"""
                            <div class="glass-card">
                                <div class="movie-title">{row.get('title','')}</div>
                                <div class="movie-meta">
                                    {row.get('type','')} • {row.get('release_year','')}
                                </div>
                            </div>
                            """, unsafe_allow_html=True)

                else:
                    st.info("No results found.")

            except Exception as e:
                st.error(str(e))


# ===================================================
# RECOMMENDATIONS MODE
# ===================================================
if mode == "Recommendations":

    genre = st.text_input("Enter genre (Comedy, Drama, Horror...)")

    if st.button("Get Recommendations", type="primary"):

        if genre.strip():

            try:
                df = recommend_by_genre(genre)

                if df is not None and not df.empty:

                    st.markdown("### Recommended Movies")

                    cols = st.columns(4)

                    for i, (_, row) in enumerate(df.iterrows()):
                        with cols[i % 4]:
                            st.markdown(f"""
                            <div class="glass-card">
                                <div class="movie-title">{row.get('title','')}</div>
                                <div class="movie-meta">
                                    {row.get('type','')} • {row.get('release_year','')}
                                </div>
                            </div>
                            """, unsafe_allow_html=True)

                else:
                    st.info("No recommendations found.")

            except Exception as e:
                st.error(str(e))