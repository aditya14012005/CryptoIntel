
import json
import sqlite3
from pathlib import Path

import pandas as pd
import plotly.express as px
import streamlit as st


# ==========================================================
# 1. PAGE CONFIGURATION
# ==========================================================

st.set_page_config(
    page_title="CryptoIntel AI",
    page_icon="₿",
    layout="wide",
    initial_sidebar_state="expanded"
)

BASE_DIR = Path(__file__).resolve().parent.parent
DB_PATH = BASE_DIR / "database" / "cryptointel.db"


# ==========================================================
# 2. DARK THEME
# ==========================================================

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap');

:root {
    color-scheme: dark;
}

html, body, [class*="css"] {
    font-family: 'Inter', sans-serif;
}

.stApp {
    background:
        radial-gradient(circle at 15% 0%, #14233c 0%, transparent 32%),
        linear-gradient(135deg, #080E1B 0%, #0B1220 55%, #10182A 100%);
    color: #E6EDF7;
}

.block-container {
    padding-top: 2rem;
    padding-bottom: 2rem;
    max-width: 1500px;
}

header[data-testid="stHeader"] {
    background: rgba(8, 14, 27, 0.96);
}

section[data-testid="stSidebar"] {
    background: linear-gradient(180deg, #0B1424, #080E1B);
    border-right: 1px solid #263B58;
}

section[data-testid="stSidebar"] * {
    color: #DCE7F5;
}

h1, h2, h3, h4 {
    color: #F1F5F9 !important;
    font-weight: 700 !important;
}

p, label, .stMarkdown {
    color: #C7D2E2;
}

div[data-testid="stMetric"] {
    background: linear-gradient(145deg, #142238, #101A2C);
    border: 1px solid #263B58;
    border-radius: 15px;
    padding: 18px 20px;
    box-shadow: 0 6px 20px rgba(0,0,0,0.18);
}

div[data-testid="stMetricLabel"] {
    color: #9FB2CA !important;
}

div[data-testid="stMetricValue"] {
    color: #22D3EE !important;
    font-weight: 800;
}

.stButton > button,
.stLinkButton > a {
    background: linear-gradient(90deg, #0891B2, #2563EB);
    color: white !important;
    border: none;
    border-radius: 9px;
    font-weight: 600;
}

.stButton > button:hover,
.stLinkButton > a:hover {
    background: linear-gradient(90deg, #06B6D4, #3B82F6);
    color: white !important;
}

.stTextInput input,
.stTextArea textarea {
    background: #111E31 !important;
    color: #E6EDF7 !important;
    border: 1px solid #2B405D !important;
    border-radius: 9px !important;
}

div[data-baseweb="select"] > div {
    background: #111E31 !important;
    color: #E6EDF7 !important;
    border: 1px solid #2B405D !important;
    border-radius: 9px !important;
}

div[data-baseweb="select"] span {
    color: #E6EDF7 !important;
}

div[data-baseweb="popover"],
div[data-baseweb="menu"],
div[role="option"] {
    background: #111E31 !important;
    color: #E6EDF7 !important;
}

div[role="option"]:hover {
    background: #1D3553 !important;
}

div[data-testid="stExpander"] {
    background: rgba(17, 30, 49, 0.88) !important;
    border: 1px solid #2B405D !important;
    border-radius: 13px !important;
    overflow: hidden;
}

div[data-testid="stExpander"] summary {
    background: #142238 !important;
    color: #E6EDF7 !important;
}

div[data-testid="stExpander"] summary:hover {
    background: #1A2D47 !important;
}

div[data-testid="stExpander"] summary p {
    color: #E6EDF7 !important;
    font-weight: 600;
}

div[data-testid="stExpander"] div[data-testid="stExpanderDetails"] {
    background: #101A2C !important;
    color: #DCE7F5 !important;
}

pre, .stCode {
    background: #0B1424 !important;
    color: #DCE7F5 !important;
}

hr {
    border-color: #263B58 !important;
}

div[data-testid="stDataFrame"] {
    border: 1px solid #263B58;
    border-radius: 10px;
}

a {
    color: #22D3EE !important;
}

.status-good {
    color: #34D399;
    font-weight: 600;
}

.small-muted {
    color: #8FA3BC;
    font-size: 0.85rem;
}

.section-card {
    background: linear-gradient(145deg, #142238, #101A2C);
    border: 1px solid #263B58;
    border-radius: 14px;
    padding: 18px;
    margin-bottom: 12px;
}

.entity-chip {
    display: inline-block;
    background: #153047;
    border: 1px solid #17617A;
    color: #67E8F9;
    padding: 5px 11px;
    margin: 4px;
    border-radius: 20px;
    font-size: 0.85rem;
}

.info-card {
    background: #111E31;
    border: 1px solid #263B58;
    padding: 15px;
    border-radius: 12px;
    min-height: 100px;
}

.footer {
    text-align: center;
    color: #71839B;
    font-size: 0.82rem;
    padding: 25px 0 5px 0;
}
</style>
""", unsafe_allow_html=True)


# ==========================================================
# 3. DATABASE HELPERS
# ==========================================================

def get_connection():

    if not DB_PATH.exists():
        st.error(f"Database not found: {DB_PATH}")
        st.stop()

    return sqlite3.connect(DB_PATH)


def get_table_columns(connection, table_name):

    try:
        rows = connection.execute(
            f"PRAGMA table_info({table_name})"
        ).fetchall()

        return {row[1] for row in rows}

    except sqlite3.Error:
        return set()


def select_field(
    columns,
    candidates,
    alias,
    table_alias,
    joined=True
):

    if not joined:
        return f"NULL AS {alias}"

    for column in candidates:
        if column in columns:
            return f"{table_alias}.{column} AS {alias}"

    return f"NULL AS {alias}"


# ==========================================================
# 4. LOAD MAIN DATABASE DATA
# ==========================================================

@st.cache_data(ttl=60)
def load_data():

    connection = get_connection()

    try:

        news_columns = get_table_columns(connection, "news")

        sentiment_columns = get_table_columns(
            connection, "sentiment_results"
        )

        catalyst_columns = get_table_columns(
            connection, "catalyst_results"
        )

        intelligence_columns = get_table_columns(
            connection, "intelligence_reports"
        )

        if not news_columns:
            return pd.DataFrame()

        sentiment_join = (
            "news_id" in sentiment_columns
            and "id" in news_columns
        )

        catalyst_join = (
            "news_id" in catalyst_columns
            and "id" in news_columns
        )

        intelligence_join = (
            "news_id" in intelligence_columns
            and "id" in news_columns
        )

        fields = [

            select_field(news_columns, ["id"], "news_id", "n"),
            select_field(news_columns, ["title"], "title", "n"),
            select_field(news_columns, ["description"], "description", "n"),
            select_field(news_columns, ["url"], "url", "n"),
            select_field(news_columns, ["source"], "source", "n"),
            select_field(news_columns, ["published"], "published", "n"),
            select_field(news_columns, ["collected_at"], "collected_at", "n"),

            select_field(
                sentiment_columns,
                ["sentiment", "sentiment_label", "label"],
                "sentiment",
                "s",
                sentiment_join
            ),

            select_field(
                sentiment_columns,
                ["confidence", "score"],
                "confidence",
                "s",
                sentiment_join
            ),

            select_field(
                catalyst_columns,
                ["primary_category"],
                "primary_category",
                "c",
                catalyst_join
            ),

            select_field(
                catalyst_columns,
                ["matched_categories"],
                "matched_categories",
                "c",
                catalyst_join
            ),

            select_field(
                catalyst_columns,
                ["matched_keywords"],
                "matched_keywords",
                "c",
                catalyst_join
            ),

            select_field(
                intelligence_columns,
                ["ai_summary"],
                "ai_summary",
                "i",
                intelligence_join
            ),

            select_field(
                intelligence_columns,
                ["assets_entities"],
                "assets_entities",
                "i",
                intelligence_join
            ),

            select_field(
                intelligence_columns,
                ["why_it_matters"],
                "why_it_matters",
                "i",
                intelligence_join
            ),

            select_field(
                intelligence_columns,
                ["bullish_scenarios"],
                "bullish_scenarios",
                "i",
                intelligence_join
            ),

            select_field(
                intelligence_columns,
                ["bearish_scenarios"],
                "bearish_scenarios",
                "i",
                intelligence_join
            ),

            select_field(
                intelligence_columns,
                ["confirmed_facts"],
                "confirmed_facts",
                "i",
                intelligence_join
            ),

            select_field(
                intelligence_columns,
                ["uncertainties"],
                "uncertainties",
                "i",
                intelligence_join
            ),

            select_field(
                intelligence_columns,
                ["market_relevance"],
                "market_relevance",
                "i",
                intelligence_join
            ),

            select_field(
                intelligence_columns,
                ["llm_status"],
                "llm_status",
                "i",
                intelligence_join
            ),

            select_field(
                intelligence_columns,
                ["llm_generated_at"],
                "llm_generated_at",
                "i",
                intelligence_join
            )
        ]

        joins = []

        if sentiment_join:
            joins.append(
                "LEFT JOIN sentiment_results s ON n.id = s.news_id"
            )

        if catalyst_join:
            joins.append(
                "LEFT JOIN catalyst_results c ON n.id = c.news_id"
            )

        if intelligence_join:
            joins.append(
                "LEFT JOIN intelligence_reports i ON n.id = i.news_id"
            )

        query = f"""
            SELECT {", ".join(fields)}
            FROM news n
            {" ".join(joins)}
            ORDER BY n.id DESC
        """

        return pd.read_sql_query(query, connection)

    except Exception as error:

        st.error(f"Database error: {error}")
        return pd.DataFrame()

    finally:
        connection.close()


# ==========================================================
# 5. LOAD RANKING DATA
# ==========================================================

@st.cache_data(ttl=60)
def load_rankings():

    connection = get_connection()

    try:

        ranking_columns = get_table_columns(
            connection, "news_rankings"
        )

        required_columns = {
            "news_id",
            "final_score",
            "priority"
        }

        if not required_columns.issubset(ranking_columns):
            return pd.DataFrame()

        query = """
        SELECT
            nr.news_id,
            nr.market_relevance_score,
            nr.catalyst_impact_score,
            nr.sentiment_strength_score,
            nr.freshness_score,
            nr.final_score,
            nr.priority,
            nr.computed_at

        FROM news_rankings nr

        INNER JOIN catalyst_results cr
            ON nr.news_id = cr.news_id

        WHERE cr.primary_category != 'Out of Scope'

        ORDER BY nr.final_score DESC
     """

        return pd.read_sql_query(query, connection)

    except Exception as error:

        st.warning(f"Ranking data unavailable: {error}")
        return pd.DataFrame()

    finally:
        connection.close()


# ==========================================================
# 6. DATA PREPARATION
# ==========================================================

df = load_data()
ranking_df = load_rankings()

if not df.empty:

    if not ranking_df.empty:

        df = df.merge(
            ranking_df,
            on="news_id",
            how="left",
            validate="one_to_one"
        )

    else:

        for column in [
            "market_relevance_score",
            "catalyst_impact_score",
            "sentiment_strength_score",
            "freshness_score",
            "final_score",
            "priority",
            "computed_at"
        ]:
            df[column] = None

    for column in [
        "sentiment",
        "primary_category",
        "market_relevance",
        "llm_status"
    ]:

        if column in df.columns:

            default = (
                "pending"
                if column == "llm_status"
                else "Unknown"
            )

            df[column] = df[column].fillna(default)

    for column in [
        "confidence",
        "final_score",
        "market_relevance_score",
        "catalyst_impact_score",
        "sentiment_strength_score",
        "freshness_score"
    ]:

        if column in df.columns:

            df[column] = pd.to_numeric(
                df[column],
                errors="coerce"
            )


# ==========================================================
# 7. PLATFORM METRICS
# ==========================================================

total_news = len(df)

if not df.empty:

    analyzed_news = (
        df["sentiment"].ne("Unknown").sum()
        if "sentiment" in df.columns else 0
    )

    catalyst_news = (
        df["primary_category"].ne("Unknown").sum()
        if "primary_category" in df.columns else 0
    )

    enriched_news = (
        df["llm_status"].eq("success").sum()
        if "llm_status" in df.columns else 0
    )

    ranked_news = (
        df["final_score"].notna().sum()
        if "final_score" in df.columns else 0
    )

else:

    analyzed_news = 0
    catalyst_news = 0
    enriched_news = 0
    ranked_news = 0


def show_metrics():

    col1, col2, col3, col4 = st.columns(4)

    col1.metric("Total News Articles", total_news)
    col2.metric("Sentiment Analyzed", analyzed_news)
    col3.metric("Catalyst Records", catalyst_news)
    col4.metric("AI Enriched Reports", enriched_news)


# ==========================================================
# 8. SENTIMENT CHARTS
# ==========================================================

def show_sentiment_charts():

    if df.empty or "sentiment" not in df.columns:

        st.info("No sentiment data available.")
        return

    data = (
        df[df["sentiment"] != "Unknown"]["sentiment"]
        .value_counts()
        .reset_index()
    )

    data.columns = ["Sentiment", "Count"]

    if data.empty:

        st.info("No sentiment records found.")
        return

    col1, col2 = st.columns(2)

    with col1:

        st.subheader("Sentiment Distribution")

        fig = px.pie(
            data,
            names="Sentiment",
            values="Count",
            hole=0.58,
            template="plotly_dark"
        )

        fig.update_layout(
            paper_bgcolor="rgba(0,0,0,0)",
            plot_bgcolor="rgba(0,0,0,0)"
        )

        st.plotly_chart(fig, use_container_width=True)

    with col2:

        st.subheader("Sentiment Volume")

        fig = px.bar(
            data,
            x="Sentiment",
            y="Count",
            color="Sentiment",
            template="plotly_dark"
        )

        fig.update_layout(
            paper_bgcolor="rgba(0,0,0,0)",
            plot_bgcolor="rgba(0,0,0,0)",
            showlegend=False
        )

        st.plotly_chart(fig, use_container_width=True)


# ==========================================================
# 9. CATALYST CHART
# ==========================================================

def show_catalyst_chart():

    if df.empty or "primary_category" not in df.columns:

        st.info("No catalyst data available.")
        return

    data = (
        df[df["primary_category"] != "Unknown"]["primary_category"]
        .value_counts()
        .reset_index()
    )

    data.columns = ["Catalyst", "Count"]

    if data.empty:

        st.info("No catalyst records found.")
        return

    st.subheader("Catalyst Category Distribution")

    fig = px.bar(
        data,
        x="Count",
        y="Catalyst",
        orientation="h",
        color="Count",
        template="plotly_dark"
    )

    fig.update_layout(
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        yaxis={"categoryorder": "total ascending"},
        coloraxis_showscale=False
    )

    st.plotly_chart(fig, use_container_width=True)


# ==========================================================
# 10. AI FEED HELPERS
# ==========================================================

def parse_json_field(value):

    if value is None:
        return []

    if isinstance(value, (list, dict)):
        return value

    text = str(value).strip()

    if not text:
        return []

    try:
        return json.loads(text)

    except (json.JSONDecodeError, TypeError):
        return [text]


def show_entity_list(value):

    entities = parse_json_field(value)

    if not entities:

        st.caption("No entities identified in this article.")
        return

    if isinstance(entities, dict):

        entities = [
            f"{key}: {val}"
            for key, val in entities.items()
        ]

    if not isinstance(entities, list):
        entities = [entities]

    for entity in entities:

        if isinstance(entity, dict):

            name = (
                entity.get("name")
                or entity.get("symbol")
                or entity.get("asset")
                or str(entity)
            )

        else:

            name = str(entity)

        safe_name = (
            name.replace("&", "&amp;")
            .replace("<", "&lt;")
            .replace(">", "&gt;")
        )

        st.markdown(
            f'<span class="entity-chip">{safe_name}</span>',
            unsafe_allow_html=True
        )


def show_list_or_text(value, empty_message):

    items = parse_json_field(value)

    if not items:

        st.caption(empty_message)
        return

    if isinstance(items, dict):

        items = [
            f"{key}: {val}"
            for key, val in items.items()
        ]

    if not isinstance(items, list):
        items = [items]

    for item in items:

        if isinstance(item, dict):

            st.write(
                "• " + json.dumps(item, ensure_ascii=False)
            )

        else:

            st.markdown(f"- {item}")


# ==========================================================
# 11. AI INTELLIGENCE FEED
# ==========================================================

def show_intelligence_feed():

    st.subheader("AI Intelligence Feed")

    if df.empty:

        st.warning("No news articles available.")
        return

    feed = df.copy()

    if "llm_status" in feed.columns:

        feed = feed[
            feed["llm_status"] == "success"
        ]

    st.caption(
        f"{len(feed)} AI-enriched articles available"
    )

    if feed.empty:

        st.info("No AI-enriched articles available yet.")
        return

    col1, col2, col3 = st.columns(3)

    with col1:

        options = ["All"] + sorted(
            feed["sentiment"].dropna().astype(str).unique().tolist()
        )

        selected_sentiment = st.selectbox(
            "Sentiment",
            options,
            key="ai_sentiment_filter"
        )

    with col2:

        options = ["All"] + sorted(
            feed["primary_category"].dropna().astype(str).unique().tolist()
        )

        selected_catalyst = st.selectbox(
            "Catalyst",
            options,
            key="ai_catalyst_filter"
        )

    with col3:

        options = ["All"] + sorted(
            feed["market_relevance"].dropna().astype(str).unique().tolist()
        )

        selected_relevance = st.selectbox(
            "Market Relevance",
            options,
            key="ai_relevance_filter"
        )

    search_text = st.text_input(
        "Search articles",
        placeholder="Search by title, source, or keyword...",
        key="ai_search"
    )

    if selected_sentiment != "All":

        feed = feed[
            feed["sentiment"] == selected_sentiment
        ]

    if selected_catalyst != "All":

        feed = feed[
            feed["primary_category"] == selected_catalyst
        ]

    if selected_relevance != "All":

        feed = feed[
            feed["market_relevance"] == selected_relevance
        ]

    if search_text:

        searchable = (
            feed["title"].fillna("").astype(str)
            + " "
            + feed["source"].fillna("").astype(str)
            + " "
            + feed["description"].fillna("").astype(str)
        )

        feed = feed[
            searchable.str.contains(
                search_text,
                case=False,
                na=False,
                regex=False
            )
        ]

    st.caption(
        f"Showing {len(feed)} matching articles"
    )

    if feed.empty:

        st.info("No articles match the selected filters.")
        return

    for _, article in feed.iterrows():

        title = str(article.get("title") or "Untitled article")
        source = str(article.get("source") or "Unknown source")
        sentiment = str(article.get("sentiment") or "Unknown")
        catalyst = str(article.get("primary_category") or "Unknown")
        relevance = str(article.get("market_relevance") or "Unknown")

        with st.expander(f"News: {title}"):

            st.markdown(
                f"**Source:** {source} | "
                f"**Sentiment:** {sentiment} | "
                f"**Catalyst:** {catalyst} | "
                f"**Market Relevance:** {relevance}"
            )

            published = article.get("published")

            if pd.notna(published) and str(published).strip():

                st.caption(f"Published: {published}")

            st.divider()

            st.markdown("### AI Summary")

            st.write(
                article.get("ai_summary")
                or "No AI summary available."
            )

            st.markdown("### Assets / Entities")

            show_entity_list(
                article.get("assets_entities")
            )

            st.divider()

            st.markdown("### Why It Matters")

            st.write(
                article.get("why_it_matters")
                or "Not available."
            )

            st.divider()

            col1, col2 = st.columns(2)

            with col1:

                st.markdown("### Bullish Scenarios")

                show_list_or_text(
                    article.get("bullish_scenarios"),
                    "No supported bullish scenario identified."
                )

            with col2:

                st.markdown("### Bearish Scenarios")

                show_list_or_text(
                    article.get("bearish_scenarios"),
                    "No supported bearish scenario identified."
                )

            st.divider()

            col3, col4 = st.columns(2)

            with col3:

                st.markdown("### Confirmed Facts")

                show_list_or_text(
                    article.get("confirmed_facts"),
                    "No confirmed facts available."
                )

            with col4:

                st.markdown("### Uncertainties")

                show_list_or_text(
                    article.get("uncertainties"),
                    "No additional uncertainties listed."
                )

            st.divider()

            url = article.get("url")

            if (
                pd.notna(url)
                and str(url).startswith(("http://", "https://"))
            ):

                st.link_button(
                    "Read Original Article",
                    str(url)
                )

            st.caption(
                "AI-generated analysis is informational, not a "
                "price prediction or investment recommendation."
            )


# ==========================================================
# 12. PRIORITY INTELLIGENCE FEED
# ==========================================================

def show_priority_feed():

    st.subheader("Priority Intelligence Feed")

    if df.empty or "final_score" not in df.columns:

        st.info("No ranking data available.")
        return

    feed = df.dropna(
        subset=["final_score"]
    ).copy()

    if feed.empty:

        st.info("No ranked articles available yet.")
        return

    feed["final_score"] = pd.to_numeric(
        feed["final_score"],
        errors="coerce"
    )

    feed = feed.dropna(
        subset=["final_score"]
    )

    # Priority metrics
    critical = (feed["priority"] == "Critical").sum()
    high = (feed["priority"] == "High").sum()
    medium = (feed["priority"] == "Medium").sum()
    low = (feed["priority"] == "Low").sum()

    st.markdown("### Ranking Overview")

    col1, col2, col3, col4 = st.columns(4)

    col1.metric("Critical", int(critical))
    col2.metric("High", int(high))
    col3.metric("Medium", int(medium))
    col4.metric("Low", int(low))

    st.divider()

    # Filters
    col1, col2, col3 = st.columns(3)

    with col1:

        selected_priority = st.selectbox(
            "Priority Level",
            ["All", "Critical", "High", "Medium", "Low"],
            key="priority_level_filter"
        )

    with col2:

        catalyst_options = ["All"] + sorted(
            feed["primary_category"]
            .dropna()
            .astype(str)
            .unique()
            .tolist()
        )

        selected_catalyst = st.selectbox(
            "Catalyst Category",
            catalyst_options,
            key="priority_catalyst_filter"
        )

    with col3:

        min_score = st.slider(
            "Minimum Priority Score",
            min_value=0,
            max_value=100,
            value=0,
            key="priority_min_score"
        )

    search_text = st.text_input(
        "Search Priority Articles",
        placeholder="Search title, source, or description...",
        key="priority_search"
    )

    # Apply filters
    if selected_priority != "All":

        feed = feed[
            feed["priority"] == selected_priority
        ]

    if selected_catalyst != "All":

        feed = feed[
            feed["primary_category"] == selected_catalyst
        ]

    feed = feed[
        feed["final_score"] >= min_score
    ]

    if search_text:

        searchable = (
            feed["title"].fillna("").astype(str)
            + " "
            + feed["source"].fillna("").astype(str)
            + " "
            + feed["description"].fillna("").astype(str)
        )

        feed = feed[
            searchable.str.contains(
                search_text,
                case=False,
                na=False,
                regex=False
            )
        ]

    feed = feed.sort_values(
        "final_score",
        ascending=False
    )

    st.caption(
        f"Showing {len(feed)} ranked articles"
    )

    if feed.empty:

        st.info("No articles match these filters.")
        return

    # Display ranked articles
    for rank, (_, article) in enumerate(
        feed.iterrows(),
        start=1
    ):

        title = str(
            article.get("title") or "Untitled article"
        )

        priority = str(
            article.get("priority") or "Unknown"
        )

        score = float(article["final_score"])

        source = str(
            article.get("source") or "Unknown source"
        )

        catalyst = str(
            article.get("primary_category") or "Unknown"
        )

        sentiment = str(
            article.get("sentiment") or "Unknown"
        )

        priority_icons = {
            "Critical": "🔴",
            "High": "🟠",
            "Medium": "🔵",
            "Low": "⚪"
        }

        icon = priority_icons.get(priority, "⚪")

        with st.expander(
            f"#{rank}  {icon} {title}  |  {score:.2f}/100",
            expanded=(rank == 1)
        ):

            col1, col2, col3 = st.columns(3)

            col1.metric(
                "Priority Score",
                f"{score:.2f}/100"
            )

            col2.metric(
                "Priority",
                priority
            )

            col3.metric(
                "Catalyst",
                catalyst
            )

            st.progress(
                min(max(score / 100, 0.0), 1.0)
            )

            st.markdown(
                f"**Source:** {source} | "
                f"**Sentiment:** {sentiment}"
            )

            published = article.get("published")

            if pd.notna(published):
                st.caption(f"Published: {published}")

            st.divider()

            st.markdown("### Score Breakdown")

            score_fields = [
                ("Market Relevance", "market_relevance_score"),
                ("Catalyst Impact", "catalyst_impact_score"),
                ("Sentiment Strength", "sentiment_strength_score"),
                ("News Freshness", "freshness_score")
            ]

            for label, field in score_fields:

                value = article.get(field)

                if pd.notna(value):

                    value = float(value)

                    col_a, col_b = st.columns([2, 5])

                    with col_a:
                        st.write(label)

                    with col_b:

                        st.progress(
                            min(max(value / 100, 0.0), 1.0)
                        )

                        st.caption(
                            f"{value:.2f}/100"
                        )

            st.divider()

            st.markdown("### AI Intelligence")

            st.write(
                article.get("ai_summary")
                or "AI summary not available."
            )

            st.markdown("### Assets / Entities")

            show_entity_list(
                article.get("assets_entities")
            )

            st.markdown("### Why It Matters")

            st.write(
                article.get("why_it_matters")
                or "Not available."
            )

            col_a, col_b = st.columns(2)

            with col_a:

                st.markdown("### Bullish Scenarios")

                show_list_or_text(
                    article.get("bullish_scenarios"),
                    "No supported bullish scenario identified."
                )

            with col_b:

                st.markdown("### Bearish Scenarios")

                show_list_or_text(
                    article.get("bearish_scenarios"),
                    "No supported bearish scenario identified."
                )

            st.divider()

            url = article.get("url")

            if (
                pd.notna(url)
                and str(url).startswith(("http://", "https://"))
            ):

                st.link_button(
                    "Read Original Article",
                    str(url)
                )

            st.caption(
                "Priority score represents news importance. "
                "It is not a probability of price movement "
                "or an investment recommendation."
            )


# ==========================================================
# 13. SYSTEM STATUS
# ==========================================================

def show_system_status():

    st.subheader("System Status")

    col1, col2, col3, col4, col5 = st.columns(5)

    col1.metric("News Records", total_news)
    col2.metric("Sentiment Records", analyzed_news)
    col3.metric("Catalyst Records", catalyst_news)
    col4.metric("AI Reports", enriched_news)
    col5.metric("Ranked Articles", ranked_news)

    st.divider()

    st.markdown("### Database Information")

    st.write(f"**Database:** `{DB_PATH}`")

    st.write(
        f"**Database exists:** "
        f"{'Yes' if DB_PATH.exists() else 'No'}"
    )

    if not df.empty:

        if "collected_at" in df.columns:

            dates = df["collected_at"].dropna().astype(str)

            if not dates.empty:

                st.write(
                    f"**Latest news collection:** {dates.max()}"
                )

        if "llm_generated_at" in df.columns:

            dates = df["llm_generated_at"].dropna().astype(str)

            if not dates.empty:

                st.write(
                    f"**Latest AI enrichment:** {dates.max()}"
                )

    st.divider()

    st.markdown("### Processing Coverage")

    if total_news:

        st.write(
            f"Sentiment analysis: {analyzed_news}/{total_news}"
        )

        st.progress(
            min(analyzed_news / total_news, 1.0)
        )

        st.write(
            f"Catalyst detection: {catalyst_news}/{total_news}"
        )

        st.progress(
            min(catalyst_news / total_news, 1.0)
        )

        st.write(
            f"AI enrichment: {enriched_news}/{total_news}"
        )

        st.progress(
            min(enriched_news / total_news, 1.0)
        )

        st.write(
            f"News ranking: {ranked_news}/{total_news}"
        )

        st.progress(
            min(ranked_news / total_news, 1.0)
        )

    st.divider()

    st.markdown("### Recent Articles")

    if not df.empty:

        columns = [
            col for col in [
                "title",
                "source",
                "sentiment",
                "primary_category",
                "market_relevance",
                "final_score",
                "priority",
                "llm_status"
            ]
            if col in df.columns
        ]

        st.dataframe(
            df[columns].head(10),
            use_container_width=True,
            hide_index=True
        )


# ==========================================================
# 14. SIDEBAR NAVIGATION
# ==========================================================

with st.sidebar:

    st.markdown("# ₿ CryptoIntel AI")

    st.caption("NEWS • CATALYST • INTELLIGENCE")

    st.divider()

    page = st.radio(
        "NAVIGATION",
        [
            "Full Dashboard",
            "Platform Overview",
            "Sentiment Analysis",
            "Catalyst Analysis",
            "AI Intelligence Feed",
            "Priority Intelligence Feed",
            "System Status"
        ],
        key="main_navigation"
    )

    st.divider()

    st.markdown("### Platform")

    st.markdown(
        '<span class="status-good">● System Interface Ready</span>',
        unsafe_allow_html=True
    )

    st.caption("AI-powered crypto news intelligence")

    if st.button(
        "Refresh Dashboard",
        use_container_width=True
    ):

        st.cache_data.clear()
        st.rerun()


# ==========================================================
# 15. PAGE HEADER
# ==========================================================

st.markdown(
    '<h1 style="margin-bottom:0;">CryptoIntel AI</h1>',
    unsafe_allow_html=True
)

st.markdown(
    '<p style="color:#8FA3BC;">'
    'AI-powered cryptocurrency news and catalyst intelligence platform'
    '</p>',
    unsafe_allow_html=True
)

st.divider()


# ==========================================================
# 16. PAGE ROUTING
# ==========================================================

if page == "Full Dashboard":

    show_metrics()

    st.divider()

    st.markdown("## Market Intelligence Overview")

    col1, col2 = st.columns(2)

    with col1:
        show_sentiment_charts()

    with col2:
        show_catalyst_chart()

    st.divider()

    show_priority_feed()

    st.divider()

    show_intelligence_feed()


elif page == "Platform Overview":

    show_metrics()

    st.divider()

    st.subheader("Platform Overview")

    st.markdown("""
    CryptoIntel AI is an AI-assisted cryptocurrency news
    intelligence platform. It collects news, analyzes sentiment,
    identifies potential catalysts, generates structured
    intelligence reports, and ranks news by priority.

    **Processing Pipeline**

    1. News ingestion from crypto news sources
    2. Text cleaning and database storage
    3. FinBERT sentiment analysis
    4. Rule-based catalyst detection
    5. Intelligence report generation
    6. LLM-powered news enrichment using Groq
    7. Intelligent news ranking
    8. Interactive intelligence dashboard
    """)

    st.info(
        "Market relevance, priority scores, and scenarios are "
        "qualitative analytical outputs. They are not calibrated "
        "price predictions."
    )


elif page == "Sentiment Analysis":

    st.subheader("Sentiment Analysis")

    show_sentiment_charts()

    if not df.empty:

        st.markdown("### Sentiment Records")

        columns = [
            col for col in [
                "title",
                "source",
                "sentiment",
                "confidence"
            ]
            if col in df.columns
        ]

        st.dataframe(
            df[columns],
            use_container_width=True,
            hide_index=True
        )


elif page == "Catalyst Analysis":

    st.subheader("Catalyst Analysis")

    show_catalyst_chart()

    if not df.empty:

        st.markdown("### Catalyst Records")

        columns = [
            col for col in [
                "title",
                "source",
                "primary_category",
                "matched_categories",
                "matched_keywords"
            ]
            if col in df.columns
        ]

        st.dataframe(
            df[columns],
            use_container_width=True,
            hide_index=True
        )


elif page == "AI Intelligence Feed":

    show_intelligence_feed()


elif page == "Priority Intelligence Feed":

    show_priority_feed()


elif page == "System Status":

    show_system_status()


# ==========================================================
# 17. FOOTER
# ==========================================================

st.divider()

st.markdown("""
<div class="footer">
    <b>CryptoIntel AI</b> · AI-Powered Crypto News & Catalyst Intelligence
    <br>
    Research and informational purposes only.
    This platform does not provide financial or investment advice.
</div>
""", unsafe_allow_html=True)
