
import argparse
import html
import json
import re
import sqlite3
from pathlib import Path


# ============================================================
# 1. PROJECT CONFIGURATION
# ============================================================

BASE_DIR = Path(__file__).resolve().parent.parent
DB_PATH = BASE_DIR / "database" / "cryptointel.db"

CLASSIFIER_VERSION = "Keyword-based v2.0"


# ============================================================
# 2. CRYPTO RELEVANCE FILTER
# ============================================================

# Specific crypto-related terms and entities.
# Generic words such as "token" are intentionally excluded.

CRYPTO_PATTERNS = [
    r"\bbitcoin\b",
    r"\bbtc\b",
    r"\bethereum\b",
    r"\beth\b",
    r"\bsolana\b",
    r"\bxrp\b",
    r"\bripple\b",
    r"\bdogecoin\b",
    r"\bdoge\b",
    r"\bcardano\b",
    r"\bpolkadot\b",
    r"\bavalanche\b",
    r"\bchainlink\b",
    r"\bcosmos\b",
    r"\bzcash\b",
    r"\bcrypto(?:currency)?\b",
    r"\bblockchain\b",
    r"\bweb3\b",
    r"\bdefi\b",
    r"\bnft(?:s)?\b",
    r"\bstablecoins?\b",
    r"\bcrypto etfs?\b",
    r"\bspot bitcoin etfs?\b",
    r"\bdigital assets?\b",
    r"\bdigital currencies\b",
    r"\bcrypto mining\b",
    r"\bcrypto exchange\b",
    r"\bcrypto wallet\b",
    r"\bcrypto investment\b",
    r"\bcrypto market\b",
    r"\bsmart contracts?\b",
    r"\bon[- ]chain\b",
    r"\btokeni[sz]ed assets?\b",
    r"\btokeni[sz]ation\b",
    r"\bcoinbase\b",
    r"\bbinance\b",
    r"\bkraken\b",
    r"\buniswap\b",
    r"\baave\b",
    r"\brobinhood chain\b",
    r"\bxrp ledger\b",
]

CRYPTO_REGEX = re.compile(
    "|".join(f"(?:{p})" for p in CRYPTO_PATTERNS),
    re.IGNORECASE
)


# ============================================================
# 3. CATALYST KEYWORD DATABASE
# ============================================================

CATALYST_KEYWORDS = {

    "Regulatory": [
        "securities and exchange commission",
        "sec approval",
        "sec filing",
        "sec lawsuit",
        "regulation",
        "regulatory",
        "regulator",
        "ban",
        "lawsuit",
        "court ruling",
        "compliance",
        "etf approval",
        "stablecoin regulation",
        "regulatory framework",
        "cftc guidance",
        "cftc staff",
        "reserve requirements",
        "ownership cap",
        "regulatory guidance",
        "proposed regulation",
        "regulatory approval",
        "exchange regulation",
        "ico ban",
        "regulatory scrutiny",
        "event contract",
        "regulatory decision",
        "government policy",
        "regulatory proposal",
        "regulatory clarity",
        "crypto legislation",
        "crypto bill",
        "digital asset legislation",
        "crypto policy",
        "stablecoin bill",
    ],

    "Security": [
        "hack",
        "hacked",
        "hacker",
        "hackers",
        "security breach",
        "exploit",
        "vulnerability",
        "scam",
        "stolen",
        "attack",
        "cyberattack",
        "wallet breach",
        "data breach",
        "wallet flaw",
        "wallet vulnerability",
        "private key leak",
        "private key theft",
        "smart contract exploit",
        "protocol exploit",
        "funds stolen",
        "crypto theft",
        "wallet drained",
        "drained wallet",
        "bridge exploit",
        "flash loan attack",
        "funds drained",
        "security incident",
    ],

    "Institutional Adoption": [
        "institutional investment",
        "institutional adoption",
        "institutional investors",
        "institutional demand",
        "corporate treasury",
        "bitcoin purchase",
        "company buys bitcoin",
        "spot bitcoin etf",
        "asset management",
        "asset-management",
        "asset manager",
        "digital gold trades",
        "traditional banks",
        "bank-controlled stablecoins",
        "etf outflows",
        "etf inflows",
        "tokenized money market fund",
        "tokenized fund",
        "crypto etf",
        "crypto etfs",
        "buys bitcoin",
        "bought bitcoin",
        "bitcoin holdings",
        "institutional crypto",
        "tokenized assets",
        "digital asset fund",
        "institutional buying",
        "bitcoin investment",
        "crypto investment",
        "digital asset investment",
        "traditional banking",
        "banking integration",
        "payment systems",
        "bank settlement",
        "stablecoin payments",
        "stablecoin adoption",
        "institutional adoption",
        "institutional demand",
    ],

    "Technology": [
        "blockchain upgrade",
        "network upgrade",
        "mainnet",
        "testnet",
        "protocol upgrade",
        "scalability",
        "hard fork",
        "software upgrade",
        "network improvement",
        "protocol change",
        "block processing",
        "quantum security",
        "quantum computing",
        "quantum-safe",
        "post-quantum",
        "cryptographic security",
        "cryptography",
        "encryption",
        "protocol security",
        "code vulnerability",
        "blockchain technology",
        "network development",
        "protocol development",
        "technical upgrade",
        "developer update",
        "blockchain innovation",
        "smart contract",
        "consensus rules",
        "open-source protocol",
        "blockchain network",
        "layer 2",
        "zero-knowledge proof",
        "zero knowledge proof",
    ],

    "Macroeconomic": [
        "federal reserve",
        "interest rate",
        "interest rates",
        "inflation",
        "monetary policy",
        "recession",
        "economic data",
        "central bank",
        "fomc",
        "tariffs",
        "trade war",
        "economic policy",
        "stock market",
        "economic outlook",
        "rate cuts",
        "rate hike",
        "rate hikes",
        "consumer price index",
        "cpi data",
        "unemployment data",
        "treasury yields",
        "bond yields",
        "economic growth",
        "global economy",
    ],

    "Partnership": [
        "partnership",
        "collaboration",
        "strategic alliance",
        "integration",
        "joins forces",
        "joint venture",
        "strategic partnership",
        "technology partnership",
        "business collaboration",
    ],

    "Exchange Listing": [
        "listed on",
        "listing",
        "delisting",
        "exchange listing",
        "trading pairs",
        "token listing",
        "new listing",
        "exchange delisting",
        "listed for trading",
        "will list",
        "listing announcement",
    ],

    "Funding & Acquisition": [
        "funding round",
        "venture capital",
        "raises funding",
        "acquisition",
        "acquires",
        "merger",
        "investment round",
        "series a funding",
        "series b funding",
        "capital raise",
        "raised millions",
        "buyout",
        "strategic acquisition",
        "raises $",
        "raised $",
    ],

    "Market Activity": [
        "price movement",
        "price decline",
        "price drop",
        "bitcoin falls",
        "bitcoin drops",
        "bitcoin rallies",
        "bitcoin rebound",
        "bitcoin dipped",
        "bitcoin dips",
        "bitcoin sell-off",
        "falls below",
        "drops below",
        "pulls back",
        "rally",
        "gains",
        "losses",
        "market recovery",
        "trading growth",
        "trading volume",
        "trading activity",
        "liquidation",
        "liquidations",
        "volatility",
        "underwater",
        "outflow",
        "outflows",
        "hedge",
        "hedging",
        "sell-off",
        "market movement",
        "record low",
        "record high",
        "debt repayment",
        "oversold",
        "short sellers",
        "crypto markets soar",
        "market correction",
        "market rally",
        "price surge",
        "price crash",
        "market downturn",
        "market sentiment",
        "etf inflows",
        "etf outflows",
        "exchange volume",
        "open interest",
        "liquidation event",
    ],

    "Tokenomics": [
        "token burn",
        "token unlock",
        "tokenomics",
        "staking",
        "rewards",
        "circulating supply",
        "total supply",
        "supply reduction",
        "vesting",
        "emissions",
        "minting",
        "meme coin launchpad",
        "token buyback",
        "buyback proposal",
        "token launchpad",
        "token supply",
        "token distribution",
        "token allocation",
        "token issuance",
        "burn mechanism",
        "staking rewards",
    ],

    "Mining & Validators": [
        "validator",
        "validators",
        "bitcoin miner",
        "bitcoin miners",
        "crypto mining",
        "bitcoin mining",
        "mining farm",
        "mining facility",
        "mining pool",
        "mining difficulty",
        "mining rewards",
        "hashrate",
        "hash rate",
        "block production",
        "proof of stake",
        "proof of work",
        "orphaned block",
        "slashing",
        "validator rewards",
        "validator network",
        "mining operation",
    ],

    "Legal & Enforcement": [
        "criminal pursuit",
        "criminal charges",
        "criminal investigation",
        "prosecution",
        "enforcement action",
        "law enforcement",
        "regulator investigates",
        "charged with",
        "court proceedings",
        "legal action",
        "charged over",
        "court declines to block",
        "court rejects",
        "criminal case",
        "fraud investigation",
        "money laundering",
        "illegal crypto operations",
        "criminal conviction",
        "regulatory enforcement",
        "ponzi scheme",
        "pleads guilty",
        "sentenced to",
        "convicted of",
        "fraud charges",
        "court order",
        "criminal fraud",
        "crypto fraud",
        "investor fraud",
    ],
}


# ============================================================
# 4. PRIMARY CATEGORY PRIORITY
# ============================================================

CATEGORY_PRIORITY = [
    "Security",
    "Legal & Enforcement",
    "Regulatory",
    "Institutional Adoption",
    "Technology",
    "Mining & Validators",
    "Tokenomics",
    "Funding & Acquisition",
    "Exchange Listing",
    "Macroeconomic",
    "Partnership",
    "Market Activity",
]


# ============================================================
# 5. TEXT PREPROCESSING
# ============================================================

def clean_text(text):
    """Remove HTML markup and normalize article text."""

    if text is None:
        return ""

    text = html.unescape(str(text))
    text = re.sub(r"<[^>]+>", " ", text)
    text = re.sub(r"https?://\S+", " ", text)
    text = re.sub(r"\s+", " ", text)

    return text.strip().lower()


def is_crypto_relevant(text):
    """Check whether an article contains crypto-specific context."""

    cleaned = clean_text(text)

    return bool(CRYPTO_REGEX.search(cleaned))


def keyword_present(text, keyword):
    """Match a complete word or phrase, not a partial word."""

    pattern = (
        r"\b"
        + r"\s+".join(
            re.escape(word)
            for word in keyword.lower().split()
        )
        + r"\b"
    )

    return re.search(
        pattern,
        text,
        flags=re.IGNORECASE
    ) is not None


# ============================================================
# 6. CATALYST DETECTION
# ============================================================

def detect_catalysts(text):
    """
    Detect crypto catalysts using relevance filtering
    and keyword-based classification.

    Category scores are keyword counts, not probabilities.
    """

    cleaned_text = clean_text(text)

    # Step 1: Check crypto relevance.
    if not is_crypto_relevant(cleaned_text):

        return {
            "primary_category": "Out of Scope",
            "matched_categories": [],
            "matched_keywords": [],
            "category_scores": {},
            "relevance_status": "out_of_scope",
        }

    matched_categories = []
    matched_keywords = []
    category_scores = {}

    # Step 2: Detect catalyst categories.
    for category, keywords in CATALYST_KEYWORDS.items():

        category_matches = [
            keyword
            for keyword in keywords
            if keyword_present(cleaned_text, keyword)
        ]

        if category_matches:

            matched_categories.append(category)

            category_scores[category] = len(
                category_matches
            )

            matched_keywords.extend(category_matches)

    matched_keywords = list(
        dict.fromkeys(matched_keywords)
    )

    # Step 3: No catalyst found.
    if not matched_categories:

        return {
            "primary_category": "Unclassified",
            "matched_categories": [],
            "matched_keywords": [],
            "category_scores": {},
            "relevance_status": "crypto_relevant",
        }

    # Step 4: Select the highest-scoring category.
    primary_category = max(
        matched_categories,
        key=lambda category: (
            category_scores[category],
            -CATEGORY_PRIORITY.index(category)
        )
    )

    return {
        "primary_category": primary_category,
        "matched_categories": matched_categories,
        "matched_keywords": matched_keywords,
        "category_scores": category_scores,
        "relevance_status": "crypto_relevant",
    }


# ============================================================
# 7. DATABASE ANALYSIS
# ============================================================

def analyze_database(reclassify_all=False):

    connection = sqlite3.connect(DB_PATH)

    try:

        cursor = connection.cursor()

        cursor.execute("PRAGMA foreign_keys = ON")

        cursor.execute("""
            CREATE TABLE IF NOT EXISTS catalyst_results (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                news_id INTEGER UNIQUE,
                primary_category TEXT NOT NULL,
                matched_categories TEXT,
                matched_keywords TEXT,
                detection_method TEXT,
                FOREIGN KEY (news_id) REFERENCES news(id)
            )
        """)

        connection.commit()

        # Normal mode: process only new articles.
        # Reclassification mode: process all existing articles.
        if reclassify_all:

            cursor.execute("""
                SELECT id, title, description
                FROM news
                ORDER BY id
            """)

        else:

            cursor.execute("""
                SELECT
                    n.id,
                    n.title,
                    n.description
                FROM news n
                LEFT JOIN catalyst_results c
                    ON n.id = c.news_id
                WHERE c.news_id IS NULL
                ORDER BY n.id
            """)

        articles = cursor.fetchall()

        print(
            "\nArticles pending catalyst detection:",
            len(articles)
        )

        records = []

        for news_id, title, description in articles:

            article_text = (
                f"{title or ''}. {description or ''}"
            )

            result = detect_catalysts(article_text)

            records.append((
                news_id,
                result["primary_category"],
                json.dumps(result["matched_categories"]),
                json.dumps(result["matched_keywords"]),
                CLASSIFIER_VERSION,
            ))

        if records:

            if reclassify_all:

                # Update existing classifications safely.
                cursor.executemany("""
                    INSERT INTO catalyst_results (
                        news_id,
                        primary_category,
                        matched_categories,
                        matched_keywords,
                        detection_method
                    )
                    VALUES (?, ?, ?, ?, ?)
                    ON CONFLICT(news_id) DO UPDATE SET
                        primary_category = excluded.primary_category,
                        matched_categories = excluded.matched_categories,
                        matched_keywords = excluded.matched_keywords,
                        detection_method = excluded.detection_method
                """, records)

            else:

                cursor.executemany("""
                    INSERT OR IGNORE INTO catalyst_results (
                        news_id,
                        primary_category,
                        matched_categories,
                        matched_keywords,
                        detection_method
                    )
                    VALUES (?, ?, ?, ?, ?)
                """, records)

            connection.commit()

        print(
            "\nNew catalyst records processed:",
            len(records)
        )

        # Category distribution.
        cursor.execute("""
            SELECT primary_category, COUNT(*)
            FROM catalyst_results
            GROUP BY primary_category
            ORDER BY COUNT(*) DESC
        """)

        print("\n========== CATALYST DISTRIBUTION ==========")

        for category, count in cursor.fetchall():
            print(f"{category}: {count}")

        # Total records.
        cursor.execute("""
            SELECT COUNT(*)
            FROM catalyst_results
        """)

        print(
            "\nTotal catalyst records:",
            cursor.fetchone()[0]
        )

        # Sample classifications.
        cursor.execute("""
            SELECT
                n.title,
                c.primary_category,
                c.matched_categories,
                c.matched_keywords
            FROM catalyst_results c
            JOIN news n ON n.id = c.news_id
            ORDER BY n.id DESC
            LIMIT 15
        """)

        print("\n========== SAMPLE CLASSIFICATIONS ==========")

        for title, primary, categories, keywords in cursor.fetchall():

            print("\nTitle:", title)
            print("Primary category:", primary)
            print("Matched categories:", categories)
            print("Matched keywords:", keywords)

        print(
            "\n[OK] Catalyst detection completed.",
            CLASSIFIER_VERSION
        )

    except Exception:

        connection.rollback()
        raise

    finally:

        connection.close()


# ============================================================
# 8. MAIN EXECUTION
# ============================================================

if __name__ == "__main__":

    parser = argparse.ArgumentParser(
        description="CryptoIntel AI Catalyst Detection"
    )

    parser.add_argument(
        "--reclassify-all",
        action="store_true",
        help="Reclassify every existing article"
    )

    args = parser.parse_args()

    analyze_database(
        reclassify_all=args.reclassify_all
    )
