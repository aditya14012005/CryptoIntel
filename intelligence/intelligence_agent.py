
import json
import sqlite3

from pathlib import Path
from datetime import datetime, timezone


# ============================================================
# CONFIGURATION
# ============================================================

BASE_DIR = Path(__file__).resolve().parent.parent

DB_PATH = BASE_DIR / "database" / "cryptointel.db"

AGENT_VERSION = "2.0"


# ============================================================
# DATABASE CONNECTION
# ============================================================

def get_connection():

    if not DB_PATH.exists():
        raise FileNotFoundError(
            f"Database not found: {DB_PATH}"
        )

    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row

    return conn


# ============================================================
# JSON HELPER
# ============================================================

def safe_json_load(value):

    if not value:
        return []

    try:
        result = json.loads(value)

        if isinstance(result, list):
            return result

        return []

    except (json.JSONDecodeError, TypeError):
        return []


# ============================================================
# MARKET IMPLICATION GENERATOR
# ============================================================

def generate_implication(category, sentiment):

    category = (category or "Unclassified").strip()
    sentiment = (sentiment or "neutral").lower()

    implications = {

        "Regulatory":
            "Regulatory developments may influence "
            "compliance requirements, institutional participation, "
            "and market sentiment.",

        "Security":
            "Security incidents may affect investor confidence, "
            "platform reliability, and perceived ecosystem risk.",

        "Institutional Adoption":
            "Institutional participation may influence "
            "market access, liquidity, and long-term adoption.",

        "Technology":
            "Technology developments may affect network "
            "capabilities, scalability, and ecosystem adoption.",

        "Macroeconomic":
            "Macroeconomic developments may influence "
            "risk appetite and broader digital asset sentiment.",

        "Partnership":
            "Partnership developments may create opportunities "
            "for ecosystem expansion and adoption.",

        "Exchange Listing":
            "Exchange-related developments may influence "
            "asset accessibility and trading participation.",

        "Funding & Acquisition":
            "Funding and acquisition developments may indicate "
            "changes in ecosystem investment and expansion.",

        "Market Activity":
            "Market activity developments may provide context "
            "about trading conditions and market participation.",

        "Tokenomics":
            "Tokenomics developments may affect token supply, "
            "distribution, and incentive structures.",

        "Mining & Validators":
            "Mining and validator developments may influence "
            "network security and operational participation.",

        "Legal & Enforcement":
            "Legal and enforcement developments may affect "
            "regulatory uncertainty and market confidence."
    }

    implication = implications.get(
        category,
        "No specific market implication can be established "
        "from the detected catalyst category."
    )

    if sentiment == "positive":
        implication += (
            " The article tone is positive, but this does "
            "not establish a bullish price movement."
        )

    elif sentiment == "negative":
        implication += (
            " The article tone is negative, but this does "
            "not establish a bearish price movement."
        )

    else:
        implication += (
            " The article tone is neutral or inconclusive."
        )

    return implication


# ============================================================
# INTELLIGENCE REPORT BUILDER
# ============================================================

def build_intelligence_report(article):

    title = article["title"] or "Untitled Article"

    description = article["description"] or ""

    summary = description.strip() if description.strip() else title

    sentiment = article["sentiment"] or "unavailable"

    confidence = article["confidence"]

    category = (
        article["primary_category"] or "Unclassified"
    )

    matched_categories = safe_json_load(
        article["matched_categories"]
    )

    matched_keywords = safe_json_load(
        article["matched_keywords"]
    )

    implication = generate_implication(
        category,
        sentiment
    )

    evidence = {

        "article_title": title,

        "article_source": article["source"],

        "sentiment": sentiment,

        "sentiment_confidence": confidence,

        "primary_catalyst": category,

        "matched_categories": matched_categories,

        "matched_keywords": matched_keywords,

        "analysis_method": "FinBERT and keyword-based detection"
    }

    uncertainty = [

        "Sentiment represents article tone, not price direction.",

        "Catalyst detection uses keyword matching and may "
        "require manual verification.",

        "The available article content may not contain "
        "all relevant market information.",

        "Potential implications are analytical context, "
        "not guaranteed market outcomes."

    ]

    return {

        "news_id": article["id"],

        "title": title,

        "summary": summary,

        "source": article["source"],

        "url": article["url"],

        "published": article["published"],

        "sentiment": sentiment,

        "sentiment_confidence": confidence,

        "primary_category": category,

        "matched_categories": matched_categories,

        "matched_keywords": matched_keywords,

        "potential_implication": implication,

        "evidence": evidence,

        "uncertainty": uncertainty
    }


# ============================================================
# CREATE INTELLIGENCE TABLE
# ============================================================

def create_intelligence_table(cursor):

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS intelligence_reports (

            id INTEGER PRIMARY KEY AUTOINCREMENT,

            news_id INTEGER UNIQUE,

            title TEXT,

            summary TEXT,

            source TEXT,

            url TEXT,

            published TEXT,

            sentiment TEXT,

            sentiment_confidence REAL,

            primary_category TEXT,

            matched_categories TEXT,

            matched_keywords TEXT,

            potential_implication TEXT,

            evidence TEXT,

            uncertainty TEXT,

            generated_at TEXT,

            agent_version TEXT,

            FOREIGN KEY (news_id)
                REFERENCES news(id)
        )
    """)

    # Add LLM columns without destroying existing reports.
    cursor.execute("""
        PRAGMA table_info(intelligence_reports)
    """)

    existing_columns = {
        row["name"] for row in cursor.fetchall()
    }

    llm_columns = {

        "ai_summary": "TEXT",

        "assets_entities": "TEXT",

        "why_it_matters": "TEXT",

        "bullish_scenarios": "TEXT",

        "bearish_scenarios": "TEXT",

        "confirmed_facts": "TEXT",

        "uncertainties": "TEXT",

        "market_relevance": "TEXT",

        "llm_model": "TEXT",

        "llm_generated_at": "TEXT",

        "llm_status": "TEXT"
    }

    for column, data_type in llm_columns.items():

        if column not in existing_columns:

            cursor.execute(
                f"""
                ALTER TABLE intelligence_reports
                ADD COLUMN {column} {data_type}
                """
            )


# ============================================================
# SAVE INTELLIGENCE REPORT
# ============================================================

def save_report(cursor, report):

    generated_at = datetime.now(
        timezone.utc
    ).isoformat()

    cursor.execute("""

        INSERT INTO intelligence_reports (

            news_id,
            title,
            summary,
            source,
            url,
            published,
            sentiment,
            sentiment_confidence,
            primary_category,
            matched_categories,
            matched_keywords,
            potential_implication,
            evidence,
            uncertainty,
            generated_at,
            agent_version

        )

        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)

        ON CONFLICT(news_id) DO NOTHING

    """, (

        report["news_id"],

        report["title"],

        report["summary"],

        report["source"],

        report["url"],

        report["published"],

        report["sentiment"],

        report["sentiment_confidence"],

        report["primary_category"],

        json.dumps(report["matched_categories"]),

        json.dumps(report["matched_keywords"]),

        report["potential_implication"],

        json.dumps(report["evidence"]),

        json.dumps(report["uncertainty"]),

        generated_at,

        AGENT_VERSION

    ))


# ============================================================
# FETCH PENDING ARTICLES
# ============================================================

def fetch_pending_articles(cursor):

    cursor.execute("""

        SELECT

            n.id,
            n.title,
            n.description,
            n.source,
            n.url,
            n.published,

            s.sentiment,
            s.confidence,

            c.primary_category,
            c.matched_categories,
            c.matched_keywords

        FROM news n

        INNER JOIN sentiment_results s
            ON n.id = s.news_id

        INNER JOIN catalyst_results c
            ON n.id = c.news_id

        LEFT JOIN intelligence_reports ir
            ON n.id = ir.news_id

        WHERE ir.news_id IS NULL

        ORDER BY n.id ASC

    """)

    return cursor.fetchall()


# ============================================================
# MAIN INTELLIGENCE AGENT
# ============================================================

def run_intelligence_agent():

    print("\n========== CRYPTOINTEL INTELLIGENCE AGENT ==========")

    print("Database:", DB_PATH)

    conn = get_connection()

    try:

        cursor = conn.cursor()

        create_intelligence_table(cursor)

        conn.commit()

        articles = fetch_pending_articles(cursor)

        print(
            "Pending intelligence reports:",
            len(articles)
        )

        if not articles:

            print("No new intelligence reports required.")

        processed = 0

        for article in articles:

            try:

                report = build_intelligence_report(article)

                save_report(
                    cursor,
                    report
                )

                processed += 1

                print(
                    f"Report generated for News ID: {article['id']}"
                )

            except Exception as error:

                print(
                    f"Failed News ID {article['id']}: {error}"
                )

        conn.commit()

        total = cursor.execute("""

            SELECT COUNT(*)
            FROM intelligence_reports

        """).fetchone()[0]

        print("\n========== INTELLIGENCE SUMMARY ==========")

        print("New reports generated:", processed)

        print("Total stored reports:", total)

        print("\nIntelligence agent completed.")

    except Exception:

        conn.rollback()

        raise

    finally:

        conn.close()


# ============================================================
# ENTRY POINT
# ============================================================

if __name__ == "__main__":

    run_intelligence_agent()
