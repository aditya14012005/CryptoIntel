
"""
CryptoIntel AI - Intelligent News Ranking Engine

Version: 1.2

Calculates a transparent 0-100 news priority score using:
1. Market relevance    - 30%
2. Catalyst impact     - 30%
3. Sentiment strength  - 20%
4. News freshness      - 20%

This is a news-priority score, NOT a price prediction.

Version 1.2 improvements:
- Excludes Out of Scope articles from ranking.
- Deletes previously saved rankings for Out of Scope articles.
- Filters Out of Scope articles from ranking distribution.
- Filters Out of Scope articles from Top 10.
- Keeps Unclassified crypto articles eligible for ranking.
"""

import sqlite3
from pathlib import Path
from datetime import datetime, timezone
from email.utils import parsedate_to_datetime


# ---------------------------------------------------------
# 1. PROJECT CONFIGURATION
# ---------------------------------------------------------

BASE_DIR = Path(__file__).resolve().parent.parent
DB_PATH = BASE_DIR / "database" / "cryptointel.db"

SCORING_VERSION = "1.2"

WEIGHTS = {
    "market_relevance": 0.30,
    "catalyst_impact": 0.30,
    "sentiment_strength": 0.20,
    "freshness": 0.20,
}


# ---------------------------------------------------------
# 2. CATALYST IMPACT WEIGHTS
# ---------------------------------------------------------

CATALYST_WEIGHTS = {
    "Security": 100,
    "Regulatory": 95,
    "Legal & Enforcement": 95,
    "Exchange Listing": 90,
    "Macroeconomic": 90,
    "Institutional Adoption": 85,
    "Funding & Acquisition": 80,
    "Technology": 75,
    "Tokenomics": 75,
    "Partnership": 65,
    "Mining & Validators": 65,
    "Market Activity": 60,
    "Unclassified": 20,
}


# ---------------------------------------------------------
# 3. DATABASE CONNECTION
# ---------------------------------------------------------

def get_connection():

    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row

    return conn


# ---------------------------------------------------------
# 4. CREATE RANKING TABLE
# ---------------------------------------------------------

def create_ranking_table():

    conn = get_connection()

    try:

        conn.execute("""
            CREATE TABLE IF NOT EXISTS news_rankings (

                id INTEGER PRIMARY KEY AUTOINCREMENT,

                news_id INTEGER NOT NULL UNIQUE,

                market_relevance_score REAL,
                catalyst_impact_score REAL,
                sentiment_strength_score REAL,
                freshness_score REAL,

                final_score REAL NOT NULL,
                priority TEXT NOT NULL,

                scoring_version TEXT,
                computed_at TEXT,

                FOREIGN KEY(news_id) REFERENCES news(id)
            )
        """)

        conn.execute("""
            CREATE INDEX IF NOT EXISTS idx_news_rankings_score
            ON news_rankings(final_score DESC)
        """)

        conn.commit()

        print("[OK] News ranking table is ready.")

    finally:
        conn.close()


# ---------------------------------------------------------
# 5. MARKET RELEVANCE SCORE
# ---------------------------------------------------------

def calculate_market_relevance(value):

    if value is None:
        return 0.0

    value = str(value).strip().lower()

    if not value:
        return 0.0

    if value in ("none", "not relevant", "irrelevant"):
        return 0.0

    if value == "high":
        return 100.0

    if value in ("medium", "moderate"):
        return 70.0

    if value == "low":
        return 40.0

    return 0.0


# ---------------------------------------------------------
# 6. CATALYST IMPACT SCORE
# ---------------------------------------------------------

def calculate_catalyst_impact(category):

    if category is None:
        return 0.0

    category = str(category).strip()

    return float(CATALYST_WEIGHTS.get(category, 0.0))


# ---------------------------------------------------------
# 7. SENTIMENT STRENGTH SCORE
# ---------------------------------------------------------

def calculate_sentiment_strength(sentiment, confidence):

    sentiment = str(sentiment or "neutral").strip().lower()

    try:
        confidence = float(confidence)
    except (TypeError, ValueError):
        confidence = 0.0

    # Keep confidence between 0 and 1.
    confidence = max(0.0, min(1.0, confidence))

    if sentiment in ("positive", "negative"):
        return round(confidence * 100, 2)

    if sentiment == "neutral":
        return round(confidence * 40, 2)

    return 0.0


# ---------------------------------------------------------
# 8. NEWS PUBLICATION DATE PARSER
# ---------------------------------------------------------

def parse_published_date(value):

    if not value:
        return None

    value = str(value).strip()

    # Try ISO date format.
    try:

        parsed = datetime.fromisoformat(
            value.replace("Z", "+00:00")
        )

        if parsed.tzinfo is None:
            parsed = parsed.replace(tzinfo=timezone.utc)

        return parsed.astimezone(timezone.utc)

    except (ValueError, TypeError):
        pass

    # Try common RSS date formats.
    try:

        parsed = parsedate_to_datetime(value)

        if parsed.tzinfo is None:
            parsed = parsed.replace(tzinfo=timezone.utc)

        return parsed.astimezone(timezone.utc)

    except (TypeError, ValueError, OverflowError):
        return None


# ---------------------------------------------------------
# 9. NEWS FRESHNESS SCORE
# ---------------------------------------------------------

def calculate_freshness(published):

    published_date = parse_published_date(published)

    # Missing or invalid dates get conservative freshness.
    if published_date is None:
        return 10.0

    now = datetime.now(timezone.utc)

    age_hours = (
        now - published_date
    ).total_seconds() / 3600

    # Reject future publication dates.
    if age_hours < 0:
        return 10.0

    if age_hours <= 1:
        return 100.0

    elif age_hours <= 6:
        return 90.0

    elif age_hours <= 24:
        return 75.0

    elif age_hours <= 72:
        return 50.0

    elif age_hours <= 168:
        return 25.0

    return 10.0


# ---------------------------------------------------------
# 10. FINAL PRIORITY SCORE
# ---------------------------------------------------------

def calculate_priority_score(
    market_relevance,
    catalyst_impact,
    sentiment_strength,
    freshness
):

    final_score = (
        market_relevance * WEIGHTS["market_relevance"]
        + catalyst_impact * WEIGHTS["catalyst_impact"]
        + sentiment_strength * WEIGHTS["sentiment_strength"]
        + freshness * WEIGHTS["freshness"]
    )

    return round(final_score, 2)


# ---------------------------------------------------------
# 11. PRIORITY CLASSIFICATION
# ---------------------------------------------------------

def classify_priority(score):

    if score >= 80:
        return "Critical"

    elif score >= 60:
        return "High"

    elif score >= 40:
        return "Medium"

    return "Low"


# ---------------------------------------------------------
# 12. FETCH ARTICLES
# ---------------------------------------------------------

def fetch_articles(conn):

    query = """
        SELECT
            n.id AS news_id,
            n.title,
            n.source,
            n.published,

            s.sentiment,
            s.confidence AS sentiment_confidence,

            c.primary_category,

            r.market_relevance,
            r.llm_status

        FROM news n

        LEFT JOIN sentiment_results s
            ON n.id = s.news_id

        LEFT JOIN catalyst_results c
            ON n.id = c.news_id

        LEFT JOIN intelligence_reports r
            ON n.id = r.news_id

        ORDER BY n.id DESC
    """

    return conn.execute(query).fetchall()


# ---------------------------------------------------------
# 13. SAVE OR UPDATE RANKING
# ---------------------------------------------------------

def save_ranking(conn, article, scores, final_score, priority):

    conn.execute("""
        INSERT INTO news_rankings (

            news_id,
            market_relevance_score,
            catalyst_impact_score,
            sentiment_strength_score,
            freshness_score,
            final_score,
            priority,
            scoring_version,
            computed_at

        )

        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)

        ON CONFLICT(news_id)
        DO UPDATE SET

            market_relevance_score =
                excluded.market_relevance_score,

            catalyst_impact_score =
                excluded.catalyst_impact_score,

            sentiment_strength_score =
                excluded.sentiment_strength_score,

            freshness_score =
                excluded.freshness_score,

            final_score =
                excluded.final_score,

            priority =
                excluded.priority,

            scoring_version =
                excluded.scoring_version,

            computed_at =
                excluded.computed_at

    """, (

        article["news_id"],

        scores["market_relevance"],
        scores["catalyst_impact"],
        scores["sentiment_strength"],
        scores["freshness"],

        final_score,
        priority,

        SCORING_VERSION,
        datetime.now(timezone.utc).isoformat()

    ))


# ---------------------------------------------------------
# 14. REMOVE OUT OF SCOPE RANKINGS
# ---------------------------------------------------------

def remove_out_of_scope_rankings(conn):

    cursor = conn.execute("""
        DELETE FROM news_rankings

        WHERE news_id IN (

            SELECT news_id

            FROM catalyst_results

            WHERE primary_category = 'Out of Scope'

        )
    """)

    deleted_count = cursor.rowcount

    print(
        f"Removed outdated Out of Scope rankings: "
        f"{deleted_count}"
    )

    return deleted_count


# ---------------------------------------------------------
# 15. MAIN RANKING ENGINE
# ---------------------------------------------------------

def run_ranking_engine():

    print("\n" + "=" * 60)
    print("CRYPTOINTEL AI - NEWS RANKING ENGINE")
    print(f"SCORING VERSION: {SCORING_VERSION}")
    print("=" * 60)

    create_ranking_table()

    conn = get_connection()

    try:

        articles = fetch_articles(conn)

        print(f"\nArticles found: {len(articles)}")

        # Remove rankings that are no longer eligible.
        remove_out_of_scope_rankings(conn)

        processed = 0
        skipped_out_of_scope = 0
        skipped_sentiment = 0
        skipped_catalyst = 0
        skipped_llm = 0

        for article in articles:

            # ---------------------------------------------
            # EXCLUDE OUT OF SCOPE ARTICLES
            # ---------------------------------------------

            if article["primary_category"] == "Out of Scope":

                skipped_out_of_scope += 1
                continue

            # ---------------------------------------------
            # REQUIRE SENTIMENT ANALYSIS
            # ---------------------------------------------

            if article["sentiment"] is None:

                skipped_sentiment += 1
                continue

            # ---------------------------------------------
            # REQUIRE CATALYST CLASSIFICATION
            # ---------------------------------------------

            if article["primary_category"] is None:

                skipped_catalyst += 1
                continue

            # ---------------------------------------------
            # REQUIRE SUCCESSFUL LLM ENRICHMENT
            # ---------------------------------------------

            if article["llm_status"] != "success":

                skipped_llm += 1
                continue

            # ---------------------------------------------
            # CALCULATE INDIVIDUAL COMPONENT SCORES
            # ---------------------------------------------

            scores = {

                "market_relevance":
                    calculate_market_relevance(
                        article["market_relevance"]
                    ),

                "catalyst_impact":
                    calculate_catalyst_impact(
                        article["primary_category"]
                    ),

                "sentiment_strength":
                    calculate_sentiment_strength(
                        article["sentiment"],
                        article["sentiment_confidence"]
                    ),

                "freshness":
                    calculate_freshness(
                        article["published"]
                    )

            }

            # ---------------------------------------------
            # CALCULATE FINAL WEIGHTED SCORE
            # ---------------------------------------------

            final_score = calculate_priority_score(
                scores["market_relevance"],
                scores["catalyst_impact"],
                scores["sentiment_strength"],
                scores["freshness"]
            )

            # ---------------------------------------------
            # ASSIGN PRIORITY
            # ---------------------------------------------

            priority = classify_priority(final_score)

            # ---------------------------------------------
            # SAVE RANKING
            # ---------------------------------------------

            save_ranking(
                conn,
                article,
                scores,
                final_score,
                priority
            )

            processed += 1

        # Save all ranking updates and deletions.
        conn.commit()

        # ---------------------------------------------
        # PROCESSING SUMMARY
        # ---------------------------------------------

        print("\n========== PROCESSING SUMMARY ==========")

        print(f"Articles ranked: {processed}")

        print(
            f"Skipped - Out of Scope: "
            f"{skipped_out_of_scope}"
        )

        print(
            f"Skipped - sentiment pending: "
            f"{skipped_sentiment}"
        )

        print(
            f"Skipped - catalyst pending: "
            f"{skipped_catalyst}"
        )

        print(
            f"Skipped - LLM pending/failed: "
            f"{skipped_llm}"
        )

        # ---------------------------------------------
        # RANKING DISTRIBUTION
        # ---------------------------------------------

        print("\n========== RANKING DISTRIBUTION ==========")

        distribution = conn.execute("""

            SELECT
                r.priority,
                COUNT(*) AS total

            FROM news_rankings r

            INNER JOIN catalyst_results c
                ON r.news_id = c.news_id

            WHERE c.primary_category != 'Out of Scope'

            GROUP BY r.priority

            ORDER BY
                CASE r.priority
                    WHEN 'Critical' THEN 1
                    WHEN 'High' THEN 2
                    WHEN 'Medium' THEN 3
                    WHEN 'Low' THEN 4
                END

        """).fetchall()

        for row in distribution:

            print(
                f"{row['priority']:12} : "
                f"{row['total']}"
            )

        # ---------------------------------------------
        # TOP 10 PRIORITY NEWS
        # ---------------------------------------------

        print("\n========== TOP 10 PRIORITY NEWS ==========")
        print("-" * 60)

        top_articles = conn.execute("""

            SELECT
                n.id,
                n.title,
                n.source,
                c.primary_category,
                r.final_score,
                r.priority,
                r.scoring_version

            FROM news_rankings r

            JOIN news n
                ON n.id = r.news_id

            INNER JOIN catalyst_results c
                ON n.id = c.news_id

            WHERE c.primary_category != 'Out of Scope'

            ORDER BY
                r.final_score DESC,
                r.news_id DESC

            LIMIT 10

        """).fetchall()

        if not top_articles:

            print("No eligible ranked articles found.")

        for index, row in enumerate(top_articles, start=1):

            print(f"\n{index}. {row['title']}")

            print(
                f"   Score: {row['final_score']}/100"
            )

            print(
                f"   Priority: {row['priority']}"
            )

            print(
                f"   Catalyst: {row['primary_category']}"
            )

            print(
                f"   Source: {row['source']}"
            )

            print(
                f"   Scoring version: {row['scoring_version']}"
            )

        print("\n[OK] Ranking engine completed successfully.")

    except Exception as error:

        conn.rollback()

        print(f"\n[ERROR] Ranking engine failed: {error}")

        raise

    finally:

        conn.close()


# ---------------------------------------------------------
# 16. SCRIPT ENTRY POINT
# ---------------------------------------------------------

if __name__ == "__main__":

    run_ranking_engine()
