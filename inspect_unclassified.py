
import sqlite3

DB_PATH = "database/cryptointel.db"

connection = sqlite3.connect(DB_PATH)
cursor = connection.cursor()

query = """
SELECT
    n.title,
    n.description
FROM news n
JOIN catalyst_results r
    ON n.id = r.news_id
WHERE r.primary_category = ?
LIMIT 15
"""

cursor.execute(query, ("Unclassified",))

articles = cursor.fetchall()

print("Unclassified articles:", len(articles))

for index, (title, description) in enumerate(articles, start=1):

    print("\n" + "=" * 70)
    print(f"ARTICLE {index}")
    print("=" * 70)

    print("TITLE:", title)
    print("DESCRIPTION:", (description or "No description")[:300])

connection.close()
