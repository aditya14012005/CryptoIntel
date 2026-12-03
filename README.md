# CryptoIntel AI 
### AI-Powered Cryptocurrency News & Catalyst Intelligence Agent

CryptoIntel AI is an automated cryptocurrency news intelligence platform that collects crypto-related news, analyzes financial sentiment, detects important market catalysts, generates AI-powered insights, and ranks articles according to their importance.

The platform combines **FinBERT, rule-based catalyst detection, Groq LLM enrichment, and a weighted ranking engine** to help users identify significant cryptocurrency developments without manually reviewing hundreds of news articles.

> **Project status:** Core development and local testing completed. GitHub upload and cloud deployment are the next steps.

---

## ✨ Key Features

- **Automated News Collection:** Collects cryptocurrency news from CoinDesk, Cointelegraph, and Decrypt through RSS feeds.
- **Duplicate Detection:** Prevents duplicate articles using unique URLs and SQLite constraints.
- **Financial Sentiment Analysis:** Uses FinBERT to classify news as Positive, Negative, or Neutral.
- **Catalyst Detection:** Identifies important crypto events across 12 categories using a rule-based classification engine.
- **AI-Powered Intelligence:** Uses Groq LLM integration to enrich news with contextual analysis.
- **Priority Ranking:** Calculates a weighted score to identify high-priority news.
- **Interactive Dashboard:** Visualizes sentiment, catalysts, intelligence reports, and ranked articles using Streamlit.
- **Automated Processing:** Uses APScheduler to run the news analysis pipeline at five-minute intervals.

## 🧠 Technology Stack

| Component | Technology |
|---|---|
| Programming Language | Python 3.13 |
| Data Processing | Pandas |
| Database | SQLite |
| News Ingestion | RSS Feeds |
| Sentiment Analysis | FinBERT |
| NLP Model | ProsusAI/finbert |
| Catalyst Detection | Python, Rule-Based Classification |
| LLM Integration | Groq API |
| Configured LLM | openai/gpt-oss-120b |
| Dashboard | Streamlit |
| Data Visualization | Plotly |
| Task Scheduling | APScheduler |
| Version Control | Git and GitHub |

## 🏗️ System Architecture

The application follows a multi-stage news intelligence pipeline.

```text
       RSS NEWS SOURCES
              |
              v
       NEWS INGESTION
              |
              v
       PREPROCESSING
              |
              v
       SQLITE DATABASE
              |
              v
      FINBERT SENTIMENT
          ANALYSIS
              |
              v
       CATALYST DETECTION
              |
              v
       INTELLIGENCE AGENT
              |
              v
        GROQ AI ENRICHMENT
              |
              v
       PRIORITY RANKING
              |
              v
       STREAMLIT DASHBOARD
```

### News Sources

1. CoinDesk
2. Cointelegraph
3. Decrypt

## 📂 Project Structure

```text
CryptoIntel-AI/
│
├── data/
│   ├── raw/
│   │   └── crypto_news.csv
│   └── processed/
│       └── cleaned_news.csv
│
├── database/
│   └── db.py
│
├── ingestion/
│   └── news_collector.py
│
├── preprocessing/
│   └── news_cleaner.py
│
├── nlp/
│   └── sentiment_analyzer.py
│
├── catalyst_detection/
│   └── catalyst_detector.py
│
├── intelligence/
│   ├── intelligence_agent.py
│   ├── llm_enricher.py
│   └── ranking_engine.py
│
├── dashboard/
│   ├── __init__.py
│   └── app.py
│
├── pipeline_runner.py
├── config.py
├── requirements.txt
├── .env.example
├── .gitignore
└── README.md
```

The SQLite database and generated datasets are created locally during execution. They are not required to be committed to GitHub.

## ⚙️ Installation and Setup

### 1. Clone the repository

```bash
git clone https://github.com/YOUR_USERNAME/CryptoIntel-AI.git
cd CryptoIntel-AI
```

Replace `YOUR_USERNAME` with your GitHub username.

### 2. Create a virtual environment

**Windows PowerShell:**

```powershell
python -m venv venv
```

Activate it:

```powershell
.\venv\Scripts\Activate.ps1
```

### 3. Install dependencies

```powershell
python -m pip install --upgrade pip
pip install -r requirements.txt
```

### 4. Configure environment variables

Create a `.env` file in the project root.

```env
GROQ_API_KEY=your_groq_api_key
GROQ_MODEL=openai/gpt-oss-120b
```

Obtain your API key from the [Groq Console](https://console.groq.com/).

**Security:** Never upload `.env` or expose your API key in source code, screenshots, or public repositories. Use `.env.example` for placeholder configuration and keep `.env` in `.gitignore`.

## ▶️ Running the Application

### Option 1: Run the complete automated pipeline

```powershell
python pipeline_runner.py
```

The pipeline performs the following operations:

1. Collects new RSS articles.
2. Runs FinBERT sentiment analysis.
3. Detects cryptocurrency catalysts.
4. Generates intelligence reports.
5. Performs Groq AI enrichment.
6. Calculates article priority scores.

The scheduler starts with an immediate execution and then schedules subsequent executions every five minutes while the process remains running.

Stop the scheduler using:

```text
Ctrl + C
```

### Option 2: Run individual modules

**News collection**

```powershell
python -m ingestion.news_collector
```

**Sentiment analysis**

```powershell
python -m nlp.sentiment_analyzer
```

**Catalyst detection**

```powershell
python -m catalyst_detection.catalyst_detector
```

**Reclassify all articles**

```powershell
python -m catalyst_detection.catalyst_detector --reclassify-all
```

**Priority ranking**

```powershell
python -m intelligence.ranking_engine
```

### Option 3: Launch the dashboard

```powershell
python -m streamlit run dashboard/app.py
```

Streamlit will display a local URL in the terminal. Open that URL in your browser to access the dashboard.

Run the scheduler and dashboard in separate terminal windows when using both together.

## 📊 Catalyst Detection

The catalyst detection engine uses predefined keyword patterns and cryptocurrency relevance checks to identify important events.

### Supported catalyst categories

| Category | Description |
|---|---|
| Regulatory | Cryptocurrency regulations and policy changes |
| Security | Hacks, exploits, and security incidents |
| Institutional Adoption | Institutional investment and adoption |
| Technology | Blockchain and protocol developments |
| Macroeconomic | Interest rates and economic developments |
| Partnership | Strategic partnerships |
| Exchange Listing | New cryptocurrency exchange listings |
| Funding & Acquisition | Investments, funding, and acquisitions |
| Market Activity | Price movements, trading volume, and market activity |
| Tokenomics | Token supply, burns, and distribution |
| Mining & Validators | Mining and validator developments |
| Legal & Enforcement | Legal proceedings and enforcement actions |

The classifier also uses two special outcomes:

- **Out of Scope:** Articles that do not meet its cryptocurrency relevance criteria.
- **Unclassified:** Potentially relevant cryptocurrency articles without a recognized catalyst category.

The current classifier is rule-based, not a separately trained machine-learning model.

## 📈 Priority Ranking Engine

CryptoIntel AI uses a weighted scoring methodology to prioritize news articles.

### Scoring parameters

| Parameter | Weight |
|---|---:|
| Market Relevance | 30% |
| Catalyst Impact | 30% |
| Sentiment Strength | 20% |
| News Freshness | 20% |
| **Total** | **100%** |

### Scoring formula

\[
\begin{aligned}
Final\ Score ={}&
(Market\ Relevance \times 0.30)\\
&+(Catalyst\ Impact \times 0.30)\\
&+(Sentiment\ Strength \times 0.20)\\
&+(News\ Freshness \times 0.20)
\end{aligned}
\]

### Priority levels

| Score | Priority |
|---|---|
| 80–100 | 🔴 Critical |
| 60–79.99 | 🟠 High |
| 40–59.99 | 🟡 Medium |
| Below 40 | 🟢 Low |

Articles classified as **Out of Scope** are excluded from priority ranking. Unclassified articles remain eligible for ranking.

**Important:** The final score represents news priority, not the probability of a cryptocurrency price increase or decrease. It is not a validated price prediction or trading signal.

## 📊 Dashboard Modules

The Streamlit dashboard contains seven main sections:

1. **Full Dashboard** – Overall platform analytics.
2. **Platform Overview** – News and system statistics.
3. **Sentiment Analysis** – Positive, Negative, and Neutral sentiment insights.
4. **Catalyst Analysis** – Distribution of detected cryptocurrency catalysts.
5. **AI Intelligence Feed** – AI-enriched news intelligence.
6. **Priority Intelligence Feed** – Articles ranked by calculated priority.
7. **System Status** – Database and processing status.

## 🧪 Development and Testing Results

**Development snapshot: 3 December 2026**

The following results were observed during local testing.

### Database and processing statistics

| Metric | Result |
|---|---:|
| Total News Articles | 191 |
| Sentiment Records | 191 |
| Catalyst Records | 191 |
| Intelligence Reports | 191 |
| Successful AI Enrichments | 191 |
| Out of Scope Articles | 65 |
| Articles Eligible for Ranking | 126 |

### Catalyst classification distribution

| Category | Articles |
|---|---:|
| Out of Scope | 65 |
| Unclassified | 43 |
| Market Activity | 28 |
| Security | 18 |
| Regulatory | 10 |
| Technology | 9 |
| Mining & Validators | 6 |
| Institutional Adoption | 4 |
| Macroeconomic | 3 |
| Tokenomics | 2 |
| Legal & Enforcement | 2 |
| Funding & Acquisition | 1 |
| **Total** | **191** |

### Priority ranking distribution

| Priority | Articles |
|---|---:|
| Critical | 7 |
| High | 60 |
| Medium | 49 |
| Low | 10 |
| **Total** | **126** |

The ranking distribution can change between executions because article freshness scores decrease as articles become older.

### Testing performed

- RSS news collection tested.
- Duplicate URL prevention verified.
- SQLite database integration verified.
- FinBERT sentiment analysis executed.
- Catalyst classifier tested with sample cases.
- Full catalyst reclassification executed.
- Groq AI enrichment completed for the collected dataset.
- Out of Scope articles excluded from ranking.
- Streamlit dashboard pages tested locally.
- Repeated pipeline invocation verified to avoid unnecessary reprocessing.

**Testing note:** The recurring scheduler's next five-minute execution within the same uninterrupted process has not yet been independently verified. The reported results are development test results, not production service-level guarantees.

## 🔐 Security and Configuration

- Store API credentials in environment variables.
- Never commit `.env`.
- Keep database credentials and private configuration outside public source code.
- Use `.env.example` for configuration documentation.
- Store production secrets in the hosting platform's secret-management settings.
- Configure persistent storage for production database records.

## ⚠️ Current Limitations

1. **RSS dependency:** News discovery depends on publisher RSS feed updates.
2. **Rule-based classification:** Catalyst detection may produce false positives or false negatives.
3. **Validation dataset:** A manually labelled dataset has not yet been established, so measured classifier accuracy is not available.
4. **Sentiment limitations:** Sentiment does not independently establish future market direction.
5. **No validated price prediction:** The platform currently prioritizes news rather than forecasting cryptocurrency prices.
6. **Cloud persistence:** The local SQLite database needs persistent storage or migration to a managed database in production.
7. **Background scheduling:** Continuous five-minute processing requires a reliable background worker in production.

## ☁️ Deployment Architecture

The planned production architecture separates the dashboard from the background processing service.

| Component | Responsibility |
|---|---|
| GitHub | Source code and version control |
| Streamlit Hosting | Interactive dashboard |
| Background Worker | Scheduled news processing |
| Persistent Database | News and analysis storage |
| Environment Secrets | Secure API configuration |

The dashboard and worker must connect to the same persistent database. Deploying separate services with independent temporary SQLite files would cause inconsistent data.

Cloud deployment and production verification are pending.

## 🔮 Future Improvements

- Improve cryptocurrency relevance detection.
- Add manually labelled data for classifier evaluation.
- Explore machine-learning-based catalyst classification.
- Add entity recognition for cryptocurrencies and blockchain projects.
- Introduce historical catalyst trend analysis.
- Improve explainability of priority scores.
- Add more reliable news sources.
- Migrate to PostgreSQL for production scalability.
- Implement persistent cloud storage and monitoring.
- Evaluate market-impact analysis against historical data.

## 👨‍💻 Project Information

**Project Name:** CryptoIntel AI  
**Project Type:** AI / NLP / Data Intelligence  
**Primary Language:** Python  
**Application:** Cryptocurrency News Intelligence  
**Development Status:** Core application locally tested

## 📄 License

Choose and add an appropriate open-source license before publishing the repository. Until a license is added, do not assume that others have permission to reuse or redistribute the project.

---

### Disclaimer

CryptoIntel AI is an educational and informational news intelligence project. It does not provide financial advice, guarantee market outcomes, or generate validated automated trading signals. AI-generated analysis may contain errors and should be independently verified.

**Built with Python, NLP, AI, and a focus on cryptocurrency news intelligence.**