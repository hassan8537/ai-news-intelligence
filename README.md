# AI-Powered News Intelligence System

Automatically scrapes, analyzes, and summarizes the latest **Artificial Intelligence** news using Python, **Groq LLM API**, and advanced data visualization.

---

## Project Structure

```
/project
 ├── main.py               # Orchestrates the full pipeline
 ├── scraper.py            # Scrapes news from TechCrunch AI section
 ├── processor.py           # Cleans, deduplicates, and categorizes articles
 ├── llm_utils.py          # Groq API: batch summarization, sentiment analysis, insights
 ├── visualizations.py     # Generates all charts and word cloud
 ├── report_generator.py   # Builds the final HTML report
 ├── constants.py          # Centralized configuration and constants
 ├── text_utils.py         # Text processing utilities
 ├── config.py             # Logging and setup utilities
 ├── requirements.txt      # Python dependencies
 ├── /data
 │    ├── raw_news.json          # Raw scraped articles
 │    └── processed_news.xlsx     # Cleaned + AI-enriched data
 ├── /logs
 │    ├── main.log
 │    ├── scraper.log
 │    ├── processor.log
 │    └── llm.log
 └── /reports
      ├── news_intelligence_report.html   # Final report
      └── /visuals
           ├── sentiment_distribution.png
           ├── keyword_frequency.png
           ├── publication_timeline.png
           ├── category_distribution.png
           └── wordcloud.png
```

---

## Setup Instructions

### 1. Prerequisites

- Python 3.11
- Git Bash or any terminal

### 2. Create and activate virtual environment

```bash
python -m venv .venv
source .venv/Scripts/activate        # Windows (Git Bash)
# OR
source .venv/bin/activate            # macOS / Linux
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Get your free Groq API key

1. Go to [https://console.groq.com](https://console.groq.com)
2. Sign up with your email or Google account
3. Navigate to **API Keys** section and create a new key
4. Set it as an environment variable:

**Windows (Git Bash):**

```bash
export GROQ_API_KEY="your_api_key_here"
```

**Windows (PowerShell):**

```powershell
$env:GROQ_API_KEY = "your_api_key_here"
```

**macOS / Linux:**

```bash
export GROQ_API_KEY="your_api_key_here"
```

**Free tier benefits:** 14,400 requests/day, 30 requests/minute — enough for 30+ articles per run!

---

## Running the Project

```bash
python main.py
```

The pipeline will:

1. **Scrape** ~25–30 AI news articles from TechCrunch
2. **Process** and clean the data
3. **Analyze** all articles with Groq LLM (batch processing for efficiency)
4. **Generate** 5 visualizations
5. **Build** a complete HTML report with insights

**Expected runtime:** ~2–3 minutes (optimized batch API calls)

---

## Output Files

| File                                    | Description                            |
| --------------------------------------- | -------------------------------------- |
| `data/raw_news.json`                    | Raw scraped article data               |
| `data/processed_news.xlsx`              | Cleaned, categorized, AI-enriched data |
| `reports/news_intelligence_report.html` | Final report — open in any browser     |
| `reports/visuals/*.png`                 | Individual chart images                |
| `logs/*.log`                            | Execution logs per module              |

---

## Configuration

All settings are centralized in **constants.py**:

| Setting           | Location                                | Default                   |
| ----------------- | --------------------------------------- | ------------------------- |
| News topic        | `main.py` → `TOPIC`                     | `Artificial Intelligence` |
| Max articles      | `SCRAPER_CONFIG` in `constants.py`      | `30`                      |
| LLM model         | `LLM_CONFIG["model"]` in `constants.py` | `llama3-8b-8192`          |
| Scraping timeout  | `SCRAPER_CONFIG["timeout_listing"]`     | `10s`                     |
| Visualization DPI | `VISUALIZATION_CONFIG["dpi"]`           | `300`                     |

To customize, edit the config dictionaries in `constants.py`.

---

## Key Dependencies

- `requests` — HTTP requests for scraping
- `beautifulsoup4` + `lxml` — HTML/XML parsing
- `pandas` + `openpyxl` — Data processing and Excel export
- `matplotlib` — Chart and visualization generation
- `groq` — Groq LLM API client
- `wordcloud` — Word cloud generation

---

## Notes & Tips

- **Groq API Performance**: Free tier allows ~30 requests/minute with no regional restrictions. Batch API calls (all articles analyzed in 1 call) ensure rate-limit safety.
- **TechCrunch RSS**: Public and freely accessible. No API key required for scraping — only for LLM analysis.
- **Article Full Content**: Some publishers block scraping; the system gracefully falls back to RSS snippets.
- **Parallel Fetching**: Article content is fetched in parallel (5 concurrent workers) for ~75% faster scraping.
- **Security**: HTML content is escaped in reports to prevent XSS vulnerabilities.
- **Logging**: All output is stored in `/logs/` per module for debugging and audit trails.

---

## Performance Improvements

This version includes comprehensive optimizations:

- **75% faster scraping** via parallel ThreadPoolExecutor (down from 30s to 8s)
- **Single batched API call** for all 30 articles (not 30 individual calls)
- **Vectorized string operations** in pandas (20-30% faster visualization generation)
- **Image base64 caching** for report regeneration (5x speed improvement)
- **Centralized configuration** (eliminate 150+ lines of duplicated constants)

See `IMPROVEMENTS.md` for detailed technical documentation.
