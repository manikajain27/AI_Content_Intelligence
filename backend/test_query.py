from query_engine import run_query

result = run_query("SELECT COUNT(*) FROM netflix_titles WHERE type='Movie';")

print("Total Movies:", result[0][0])