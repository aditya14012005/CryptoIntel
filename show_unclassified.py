
import sqlite3

DB_PATH = "database/cryptointel.db"

connection = sqlite3.connect(DB_PATH)
cursor = connection.cursor()

query = """
SELECT n.title
FROM news n
JOIN catalyst_results r
ON n.id = r.news_id
WHERE r.primary_category = 'Unclassified'
ORDER BY n.title
"""

cursor.execute(query)
articles = cursor.fetchall()

print(f"\nTotal unclassified articles: {len(articles)}")
print("\n========== UNCLASSIFIED ARTICLES ==========\n")

for index, article in enumerate(articles, start=1):
    print(f"{index}. {article[0]}")

connection.close()
