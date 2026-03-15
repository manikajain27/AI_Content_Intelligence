import os
import re
from groq import Groq
from dotenv import load_dotenv

# ---------------------------------
# Load Environment Variables
# ---------------------------------
load_dotenv()

api_key = os.getenv("GROQ_API_KEY")

if not api_key:
    raise ValueError("GROQ_API_KEY not found in environment variables.")

client = Groq(api_key=api_key)

# ---------------------------------
# Safety: Block Dangerous Queries
# ---------------------------------
FORBIDDEN_KEYWORDS = ["DROP", "DELETE", "UPDATE", "INSERT", "ALTER", "TRUNCATE"]

def is_query_safe(sql_query: str) -> bool:
    upper_query = sql_query.upper()
    return not any(keyword in upper_query for keyword in FORBIDDEN_KEYWORDS)


# ---------------------------------
# Clean SQL Output
# ---------------------------------
def clean_sql_output(raw_sql: str) -> str:
    """
    Remove markdown formatting and extract only SQL.
    """
    cleaned = raw_sql.replace("```sql", "").replace("```", "").strip()

    match = re.search(r"(SELECT .*?;)", cleaned, re.IGNORECASE | re.DOTALL)
    if match:
        return match.group(1).strip()

    return cleaned.strip()


# ---------------------------------
# Auto Fix Subquery Issues
# ---------------------------------
def fix_subquery_issue(sql_query: str) -> str:
    """
    Automatically add LIMIT 1 if subquery uses '='
    and may return multiple rows.
    """
    if "=" in sql_query and "SELECT" in sql_query.upper():
        if "LIMIT" not in sql_query.upper():
            sql_query = sql_query.rstrip(";") + " LIMIT 1;"
    return sql_query


# ---------------------------------
# Smart Rule-Based Override
# ---------------------------------
def rule_based_override(question: str) -> str | None:
    """
    Handle risky similarity queries safely without LLM.
    """
    question_lower = question.lower()

    if "similar" in question_lower and "duration" in question_lower:
        # Extract movie title after 'like'
        match = re.search(r"like (.+)", question_lower)
        if match:
            title = match.group(1).strip()

            return f"""
            SELECT *
            FROM netflix_titles
            WHERE duration = (
                SELECT duration
                FROM netflix_titles
                WHERE title LIKE '%{title}%'
                LIMIT 1
            )
            AND title NOT LIKE '%{title}%';
            """

    return None


# ---------------------------------
# Main Function
# ---------------------------------
def convert_to_sql(question: str) -> str:

    if not question.strip():
        raise ValueError("Question cannot be empty.")

    # Rule-based override first (safer)
    rule_query = rule_based_override(question)
    if rule_query:
        return rule_query.strip()

    prompt = f"""
You are a senior MySQL database engineer.

Database: ai_content_db
Table: netflix_titles

Columns:
- show_id
- type
- title
- director
- cast
- country
- date_added
- release_year
- rating
- duration
- listed_in
- description

STRICT RULES:
1. Use ONLY table name: netflix_titles
2. Generate only SELECT queries
3. Do NOT use any other table
4. Do NOT generate destructive queries
5. Return ONLY valid MySQL query
6. No explanation
7. No markdown
8. NEVER generate subqueries that return multiple rows
9. If using subquery with '=', ALWAYS use LIMIT 1
10. Prefer JOIN instead of subquery if possible

User Question:
{question}
"""

    try:
        response = client.chat.completions.create(
            model="llama-3.3-70b-versatile",
            messages=[{"role": "user", "content": prompt}],
            temperature=0
        )

        raw_sql = response.choices[0].message.content
        sql_query = clean_sql_output(raw_sql)

        if not sql_query.upper().startswith("SELECT"):
            raise ValueError("Generated query is not a SELECT statement.")

        if not is_query_safe(sql_query):
            raise ValueError("Unsafe SQL query detected.")

        # Fix possible multi-row subquery issue
        sql_query = fix_subquery_issue(sql_query)

        return sql_query

    except Exception as e:
        raise RuntimeError(f"SQL generation failed: {str(e)}")