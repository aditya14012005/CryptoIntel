
import sqlite3
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
DB_PATH = BASE_DIR / "database" / "cryptointel.db"


def get_connection():
    return sqlite3.connect(DB_PATH)


def create_table():
    with get_connection() as connection:
        connection.execute("""
            CREATE TABLE IF NOT EXISTS news (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                title TEXT NOT NULL,
                description TEXT,
                url TEXT UNIQUE,
                source TEXT,
                published TEXT,
                collected_at TEXT
            )
        """)

    print("News database table is ready!")


def insert_articles(articles):
    """Insert newly collected RSS articles into SQLite."""

    if not articles:
        print("No articles to insert.")
        return 0

    query = """
        INSERT OR IGNORE INTO news
        (title, description, url, source, published, collected_at)
        VALUES (?, ?, ?, ?, ?, ?)
    """

    records = [
        (
            article.get("title", ""),
            article.get("description", ""),
            article.get("url", ""),
            article.get("source", ""),
            article.get("published", ""),
            article.get("collected_at", "")
        )
        for article in articles
        if article.get("title") and article.get("url")
    ]

    with get_connection() as connection:
        cursor = connection.executemany(query, records)
        inserted = cursor.rowcount

    skipped = len(records) - inserted

    print(f"Articles received: {len(records)}")
    print(f"New articles inserted: {inserted}")
    print(f"Duplicate articles skipped: {skipped}")

    return inserted


if __name__ == "__main__":
    create_table()
    print("Existing historical articles are preserved.")
