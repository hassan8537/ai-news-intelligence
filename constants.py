"""
constants.py
-----------
Centralized constants for the AI News Intelligence pipeline.
Single source of truth for stopwords, categories, colors, and configuration values.
"""

# ── STOPWORDS ──────────────────────────────────────────────────────────────
STOPWORDS = {
    "the",
    "a",
    "an",
    "and",
    "or",
    "but",
    "in",
    "on",
    "at",
    "to",
    "for",
    "of",
    "with",
    "by",
    "from",
    "is",
    "it",
    "this",
    "that",
    "was",
    "are",
    "be",
    "as",
    "its",
    "will",
    "has",
    "have",
    "had",
    "not",
    "more",
    "also",
    "their",
    "they",
    "about",
    "up",
    "out",
    "can",
    "one",
    "said",
    "new",
    "would",
    "could",
    "which",
    "how",
    "what",
    "who",
    "when",
    "all",
    "your",
    "our",
    "into",
    "than",
    "over",
    "just",
    "been",
    "do",
    "we",
    "he",
    "she",
    "artificial",
    "intelligence",
    "says",
    "according",
    "year",
    "make",
    "use",
}

# ── CATEGORY KEYWORDS ──────────────────────────────────────────────────────
CATEGORY_KEYWORDS = {
    "Innovation": [
        "launch",
        "release",
        "new",
        "introduce",
        "breakthrough",
        "develop",
        "create",
        "build",
        "invent",
        "debut",
    ],
    "Policy": [
        "regulation",
        "law",
        "government",
        "ban",
        "policy",
        "rule",
        "congress",
        "senate",
        "legal",
        "compliance",
        "act",
    ],
    "Finance": [
        "invest",
        "fund",
        "billion",
        "million",
        "stock",
        "market",
        "revenue",
        "profit",
        "valuation",
        "ipo",
        "raise",
    ],
    "Research": [
        "study",
        "research",
        "paper",
        "model",
        "scientist",
        "university",
        "lab",
        "experiment",
        "findings",
        "publish",
    ],
    "Industry": [
        "company",
        "startup",
        "enterprise",
        "business",
        "industry",
        "sector",
        "partnership",
        "acquisition",
        "merger",
    ],
    "Ethics": [
        "bias",
        "safety",
        "ethics",
        "risk",
        "concern",
        "harm",
        "privacy",
        "responsible",
        "fairness",
        "transparency",
    ],
}

# ── COLOR PALETTES ─────────────────────────────────────────────────────────
SENTIMENT_COLORS = {
    "Positive": "#2ecc71",
    "Neutral": "#3498db",
    "Negative": "#e74c3c",
}

CHART_PALETTE = [
    "#3498db",
    "#2ecc71",
    "#e74c3c",
    "#f39c12",
    "#9b59b6",
    "#1abc9c",
    "#e67e22",
    "#e91e8c",
    "#34495e",
    "#16a085",
]

# ── SCRAPER CONFIGURATION ──────────────────────────────────────────────────
SCRAPER_CONFIG = {
    "max_articles": 30,
    "timeout_listing": 15,  # seconds
    "timeout_rss": 15,  # seconds
    "timeout_content": 12,  # seconds
    "crawl_delay": 0.8,  # seconds between requests
    "max_snippet_length": 300,  # characters
    "max_content_length": 3000,  # characters
}

# ── LLM CONFIGURATION ──────────────────────────────────────────────────────
LLM_CONFIG = {
    "model": "llama-3.3-70b-versatile",
    "max_retries": 3,
    "retry_initial_wait": 5,  # seconds
    "retry_backoff_factor": 2.0,
    "retry_max_wait": 30,  # seconds (cap)
    "temperature_batch": 0.2,
    "max_tokens_batch": 4096,
    "temperature_summary": 0.5,
    "max_tokens_summary": 600,
    "temperature_insights": 0.5,
    "max_tokens_insights": 500,
}

# ── PROCESSOR CONFIGURATION ────────────────────────────────────────────────
PROCESSOR_CONFIG = {
    "min_title_length": 10,  # characters
    "min_paragraph_length": 40,  # characters
    "keywords_per_article": 10,
    "top_keywords_limit": 15,
}

# ── VISUALIZATION CONFIGURATION ────────────────────────────────────────────
VISUALIZATION_CONFIG = {
    "sentiment_chart_figsize": (14, 6),
    "keyword_chart_figsize": (12, 7),
    "timeline_chart_figsize": (13, 6),
    "category_chart_figsize": (10, 6),
    "wordcloud_width": 1200,
    "wordcloud_height": 600,
    "wordcloud_max_words": 100,
    "dpi": 150,
}

# ── TEXT CLEANING CONFIGURATION ────────────────────────────────────────────
TEXT_CLEANING_CONFIG = {
    "min_word_length": 4,  # minimum characters for keyword extraction
    "remove_html": True,
    "remove_urls": True,
    "remove_non_ascii": True,
}

# ── REPORT CONFIGURATION ───────────────────────────────────────────────────
REPORT_CONFIG = {
    "min_summary_length": 20,  # characters
    "top_articles": 5,
}
