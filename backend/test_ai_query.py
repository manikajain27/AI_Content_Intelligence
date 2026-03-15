from nl_to_sql import convert_to_sql
from query_engine import run_query

question = "How many movies are there?"

sql_query = convert_to_sql(question)

if sql_query:
    result = run_query(sql_query)
    print("Answer:", result[0][0])
else:
    print("Sorry, I don't understand the question.")