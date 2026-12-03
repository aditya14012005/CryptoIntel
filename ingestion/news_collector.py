
import feedparser
import pandas as pd

from datetime import datetime, timezone
from pathlib import Path

from database.db import create_table, insert_articles


BASE_DIR = Path(__file__).resolve().parent.parent
RAW_FILE = BASE_DIR / "data" / "raw" / "crypto_news.csv"

RSS_FEEDS = {
    "CoinDesk": "https://www.coindesk.com/arc/outboundfeeds/rss/",
    "Cointelegraph": "https://cointelegraph.com/rss",
    "Decrypt": "https://decrypt.co/feed"
}


def fetch_news():
    """Fetch cryptocurrency news from configured RSS feeds."""

    articles = []

    for source, feed_url in RSS_FEEDS.items():
        print(f"\nFetching news from {source}...")

        try:
            feed = feedparser.parse(feed_url)

            if feed.bozo and not feed.entries:
                print(f"Could not read {source} feed.")
                continue

            print(f"Articles found: {len(feed.entries)}")

            for entry in feed.entries:
                article = {
                    "title": entry.get("title", "").strip(),
                    "description": entry.get(
                        "summary",
                        entry.get("description", "")
                    ),
                    "url": entry.get("link", "").strip(),
                    "source": source,
                    "published": entry.get("published", ""),
                    "collected_at": datetime.now(
                        timezone.utc
                    ).isoformat()
                }

                if article["title"] and article["url"]:
                    articles.append(article)

        except Exception as error:
            print(f"Error fetching {source}: {error}")

    # Remove duplicate URLs within this collection batch.
    unique_articles = {}
    for article in articles:
        unique_articles[article["url"]] = article

    result = list(unique_articles.values())

    print(f"\nTotal unique articles fetched: {len(result)}")
    return result


def save_news_to_csv(articles):
    """Append only previously unseen URLs to the historical CSV."""

    if not articles:
        print("No articles to save to CSV.")
        return 0

    RAW_FILE.parent.mkdir(parents=True, exist_ok=True)

    if RAW_FILE.exists():
        try:
            existing_df = pd.read_csv(
                RAW_FILE,
                keep_default_na=False
            )
            existing_urls = set(existing_df["url"].astype(str))
        except (pd.errors.EmptyDataError, KeyError):
            existing_urls = set()
    else:
        existing_urls = set()

    new_articles = [
        article for article in articles
        if article["url"] not in existing_urls
    ]

    if not new_articles:
        print("No new articles to append to CSV.")
        return 0

    new_df = pd.DataFrame(new_articles)

    new_df.to_csv(
        RAW_FILE,
        mode="a",
        header=not RAW_FILE.exists() or RAW_FILE.stat().st_size == 0,
        index=False,
        encoding="utf-8"
    )

    print(f"New articles appended to CSV: {len(new_df)}")
    return len(new_df)


def run_collection():
    """Run one complete RSS collection cycle."""

    print("=" * 55)
    print("       CRYPTOINTEL AI - LIVE NEWS COLLECTION")
    print("=" * 55)

    create_table()

    articles = fetch_news()

    if not articles:
        print("\nNo articles fetched. Collection cycle finished.")
        return

    # SQLite is the primary store.
    inserted = insert_articles(articles)

    # Keep the raw CSV updated without duplicating URLs.
    save_news_to_csv(articles)

    print("\nCollection cycle completed.")
    print(f"New database records: {inserted}")


if __name__ == "__main__":
    run_collection()
