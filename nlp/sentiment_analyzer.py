
import sqlite3
from datetime import datetime, timezone
from transformers import pipeline

MODEL_NAME = "ProsusAI/finbert"
DB_PATH = "database/cryptointel.db"

print("Loading FinBERT model...")

sentiment_pipeline = pipeline(
    "sentiment-analysis",
    model=MODEL_NAME,
    tokenizer=MODEL_NAME,
    device=-1
)

print("FinBERT loaded successfully!")


def analyze_sentiment(text):
    result = sentiment_pipeline(
        text,
        truncation=True
    )[0]

    return {
        "sentiment": result["label"],
        "confidence": round(result["score"], 4)
    }


def analyze_database():

    print("\nConnecting to CryptoIntel database...")

    connection = sqlite3.connect(DB_PATH)
    cursor = connection.cursor()

    # Create a separate table for sentiment results
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS sentiment_results (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            news_id INTEGER UNIQUE,
            sentiment TEXT NOT NULL,
            confidence REAL,
            analyzed_at TEXT,
            FOREIGN KEY (news_id) REFERENCES news(id)
        )
    """)

    # Fetch articles that have not yet been analyzed
    cursor.execute("""
        SELECT n.id, n.title, n.description
        FROM news n
        LEFT JOIN sentiment_results s
        ON n.id = s.news_id
        WHERE s.news_id IS NULL
    """)

    articles = cursor.fetchall()

    print("Articles pending analysis:", len(articles))

    if not articles:
        print("All articles have already been analyzed!")
        connection.close()
        return

    records = []

    for news_id, title, description in articles:

        # Use title and description together
        text = f"{title}. {description}".strip()

        if not description:
            text = title

        result = analyze_sentiment(text)

        records.append((
            news_id,
            result["sentiment"],
            result["confidence"],
            datetime.now(timezone.utc).isoformat()
        ))

    # Save results in SQLite
    cursor.executemany("""
        INSERT OR IGNORE INTO sentiment_results
        (news_id, sentiment, confidence, analyzed_at)
        VALUES (?, ?, ?, ?)
    """, records)

    connection.commit()

    print("\nSentiment analysis completed!")
    print("New results saved:", cursor.rowcount)

    # Display sentiment distribution
    cursor.execute("""
        SELECT sentiment, COUNT(*)
        FROM sentiment_results
        GROUP BY sentiment
    """)

    print("\nSentiment distribution:")

    for sentiment, count in cursor.fetchall():
        print(f"{sentiment}: {count}")

    connection.close()


if __name__ == "__main__":
    analyze_database()
