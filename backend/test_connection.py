import mysql.connector

conn = mysql.connector.connect(
    host="127.0.0.1",
    port=3306,
    user="root",
    password="Root@123",
    database="ai_content_db"
)

cursor = conn.cursor()
cursor.execute("SELECT COUNT(*) FROM netflix_titles;")

result = cursor.fetchone()
print("Total rows in DB:", result[0])

cursor.close()
conn.close()