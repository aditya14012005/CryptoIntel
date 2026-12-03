
import os
import sys
import logging

from intelligence.ranking_engine import run_ranking_engine
from pathlib import Path
from datetime import datetime

from apscheduler.schedulers.blocking import BlockingScheduler
from apscheduler.executors.pool import ThreadPoolExecutor
from apscheduler.jobstores.memory import MemoryJobStore


# ============================================================
# CONFIGURATION
# ============================================================

BASE_DIR = Path(__file__).resolve().parent

os.chdir(BASE_DIR)

sys.path.insert(0, str(BASE_DIR))

LOG_DIR = BASE_DIR / "logs"

LOG_DIR.mkdir(
    parents=True,
    exist_ok=True
)

POLL_INTERVAL_MINUTES = 5

GROQ_BATCH_LIMIT = 3


# ============================================================
# LOGGING CONFIGURATION
# ============================================================

LOG_FILE = LOG_DIR / "pipeline.log"

logging.basicConfig(

    level=logging.INFO,

    format=(
        "%(asctime)s | "
        "%(levelname)s | "
        "%(message)s"
    ),

    handlers=[

        logging.FileHandler(
            LOG_FILE,
            encoding="utf-8"
        ),

        logging.StreamHandler(sys.stdout)

    ]

)

logger = logging.getLogger("CryptoIntelPipeline")


# ============================================================
# DATABASE STATUS
# ============================================================

def show_database_status():

    import sqlite3

    db_path = BASE_DIR / "database" / "cryptointel.db"

    if not db_path.exists():

        logger.warning("Database does not exist yet.")

        return

    conn = sqlite3.connect(db_path)

    try:

        cursor = conn.cursor()

        tables = {

            row[0]

            for row in cursor.execute("""

                SELECT name
                FROM sqlite_master
                WHERE type = 'table'

            """).fetchall()

        }

        logger.info("========== DATABASE STATUS ==========")

        table_queries = {

            "News": "news",

            "Sentiment": "sentiment_results",

            "Catalysts": "catalyst_results",

            "Intelligence": "intelligence_reports"

        }

        for label, table in table_queries.items():

            if table in tables:

                count = cursor.execute(

                    f"SELECT COUNT(*) FROM {table}"

                ).fetchone()[0]

                logger.info("%s: %s", label, count)

        if "intelligence_reports" in tables:

            columns = {

                row[1]

                for row in cursor.execute(

                    "PRAGMA table_info(intelligence_reports)"

                ).fetchall()

            }

            if "llm_status" in columns:

                success = cursor.execute("""

                    SELECT COUNT(*)

                    FROM intelligence_reports

                    WHERE llm_status = 'success'

                """).fetchone()[0]

                logger.info("Successful AI enrichments: %s", success)

    finally:

        conn.close()


# ============================================================
# PIPELINE EXECUTION
# ============================================================

def run_pipeline_cycle():

    start_time = datetime.now()

    logger.info("")
    logger.info("=" * 65)
    logger.info("CRYPTOINTEL AI PIPELINE STARTED")
    logger.info("=" * 65)

    try:

        # ----------------------------------------------------
        # STEP 1: NEWS COLLECTION
        # ----------------------------------------------------

        logger.info("STEP 1/5: Collecting crypto news")

        from ingestion.news_collector import run_collection

        run_collection()

        # ----------------------------------------------------
        # STEP 2: SENTIMENT ANALYSIS
        # ----------------------------------------------------

        logger.info("STEP 2/5: Running FinBERT sentiment analysis")

        from nlp.sentiment_analyzer import analyze_database

        analyze_database()

        # ----------------------------------------------------
        # STEP 3: CATALYST DETECTION
        # ----------------------------------------------------

        logger.info("STEP 3/5: Running catalyst detection")

        from catalyst_detection.catalyst_detector import analyze_database

        analyze_database()

        # ----------------------------------------------------
        # STEP 4: INTELLIGENCE REPORT GENERATION
        # ----------------------------------------------------

        logger.info("STEP 4/5: Generating intelligence reports")

        from intelligence.intelligence_agent import run_intelligence_agent

        run_intelligence_agent()

        # ----------------------------------------------------
        # STEP 5: GROQ AI ENRICHMENT
        # ----------------------------------------------------

        logger.info("STEP 5/5: Running Groq AI enrichment")

        from intelligence.llm_enricher import run_enrichment

        run_enrichment(
            limit=GROQ_BATCH_LIMIT
        )
        logger.info("Starting news ranking...")
        run_ranking_engine()
        logger.info("News ranking completed.")

        # ----------------------------------------------------
        # FINAL STATUS
        # ----------------------------------------------------

        show_database_status()

        elapsed = (
            datetime.now() - start_time
        ).total_seconds()

        logger.info("=" * 65)

        logger.info(
            "PIPELINE COMPLETED SUCCESSFULLY"
        )

        logger.info(
            "Execution time: %.2f seconds",
            elapsed
        )

        logger.info("=" * 65)

    except Exception:

        logger.exception(
            "PIPELINE CYCLE FAILED. "
            "Pending work will be retried during a later cycle."
        )


# ============================================================
# SCHEDULER CONFIGURATION
# ============================================================

def create_scheduler():

    scheduler = BlockingScheduler(

        jobstores={

            "default": MemoryJobStore()

        },

        executors={

            "default": ThreadPoolExecutor(1)

        },

        job_defaults={

            "coalesce": True,

            "max_instances": 1,

            "misfire_grace_time": 120

        },

        timezone="Asia/Kolkata"

    )

    scheduler.add_job(

        run_pipeline_cycle,

        trigger="interval",

        minutes=POLL_INTERVAL_MINUTES,

        id="cryptointel_pipeline",

        name="CryptoIntel AI Automated Pipeline",

        replace_existing=True

    )

    return scheduler


# ============================================================
# MAIN
# ============================================================

def main():

    logger.info("")
    logger.info("CRYPTOINTEL AI AUTOMATION SYSTEM")
    logger.info("Project directory: %s", BASE_DIR)

    logger.info(
        "News collection interval: %s minutes",
        POLL_INTERVAL_MINUTES
    )

    logger.info(
        "Groq batch limit per cycle: %s",
        GROQ_BATCH_LIMIT
    )

    scheduler = create_scheduler()

    try:

        # Execute one cycle immediately.
        run_pipeline_cycle()

        logger.info(
            "Initial pipeline execution finished."
        )

        logger.info(
            "Scheduler is now active."
        )

        logger.info(
            "Next pipeline cycle will run after %s minutes.",
            POLL_INTERVAL_MINUTES
        )

        scheduler.start()

    except (KeyboardInterrupt, SystemExit):

        logger.info("Shutdown signal received.")

    finally:

        if scheduler.running:

            scheduler.shutdown(
                wait=True
            )

        logger.info("CryptoIntel AI scheduler stopped.")


# ============================================================
# ENTRY POINT
# ============================================================

if __name__ == "__main__":

    main()
