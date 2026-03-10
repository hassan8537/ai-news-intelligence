"""
processor.py
------------
Cleans, normalizes, deduplicates, and categorizes raw scraped news data.
Outputs a structured Excel file for downstream analysis.
"""

import json
import re
import logging
import pandas as pd
from pathlib import Path
from typing import List, Optional
from constants import STOPWORDS, CATEGORY_KEYWORDS, PROCESSOR_CONFIG
from text_utils import clean_text, extract_keywords, get_global_keywords

# ── Logging setup ──────────────────────────────────────────────────────────
logging.basicConfig(
    filename="logs/processor.log",
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
)
logger = logging.getLogger(__name__)

# ── Paths ──────────────────────────────────────────────────────────────────
RAW_DATA_PATH = Path("data/raw_news.json")
PROCESSED_PATH = Path("data/processed_news.xlsx")


def categorize_article(title: str, content: str) -> str:
    """
    Assign a category based on keyword matching in title + content.

    Args:
        title: Article title
        content: Article content

    Returns:
        Category name or "General" if no keywords match
    """
    combined = (title + " " + content).lower()
    scores = {cat: 0 for cat in CATEGORY_KEYWORDS}

    for category, keywords in CATEGORY_KEYWORDS.items():
        for kw in keywords:
            scores[category] += combined.count(kw)

    best = max(scores, key=scores.get)
    return best if scores[best] > 0 else "General"


def load_raw_data() -> List[dict]:
    """
    Load raw JSON data from disk.

    Returns:
        List of raw article dictionaries

    Raises:
        FileNotFoundError: If raw data file doesn't exist
    """
    if not RAW_DATA_PATH.exists():
        logger.error(f"Raw data file not found: {RAW_DATA_PATH}")
        raise FileNotFoundError(f"{RAW_DATA_PATH} not found. Run scraper.py first.")
    with open(RAW_DATA_PATH, "r", encoding="utf-8") as f:
        data = json.load(f)
    logger.info(f"Loaded {len(data)} raw articles")
    return data


def process_articles(articles: List[dict]) -> pd.DataFrame:
    """
    Full processing pipeline:
    1. Clean text fields
    2. Remove duplicates and invalid entries
    3. Categorize articles
    4. Extract keywords

    Args:
        articles: List of raw article dictionaries

    Returns:
        Processed pandas DataFrame
    """
    print(f"⚙️  Processing {len(articles)} raw articles...")

    df = pd.DataFrame(articles)

    # ── Step 1: Clean text ─────────────────────────────────────────────
    df["title"] = df["title"].fillna("").apply(clean_text)
    df["snippet"] = df["snippet"].fillna("").apply(clean_text)
    df["full_content"] = df["full_content"].fillna("").apply(clean_text)
    df["author"] = df["author"].fillna("N/A").apply(clean_text)

    # ── Step 2: Drop invalid / duplicate entries ───────────────────────
    before = len(df)
    df = df[df["title"].str.len() > PROCESSOR_CONFIG["min_title_length"]]
    df = df[df["url"].str.startswith("http")]
    df = df.drop_duplicates(subset=["title"])
    df = df.drop_duplicates(subset=["url"])
    logger.info(f"Removed {before - len(df)} duplicate/invalid entries")
    print(f"   🗑️  Removed {before - len(df)} duplicates/invalid entries")

    # ── Step 3: Categorize ─────────────────────────────────────────────
    df["category"] = df.apply(
        lambda row: categorize_article(row["title"], row["full_content"]),
        axis=1,
    )

    # ── Step 4: Extract keywords per article ───────────────────────────
    df["keywords"] = df.apply(
        lambda row: ", ".join(
            extract_keywords(row["title"] + " " + row["full_content"])
        ),
        axis=1,
    )

    # ── Step 5: Add placeholder columns for LLM output ────────────────
    df["ai_summary"] = ""
    df["ai_headline"] = ""
    df["sentiment"] = ""

    # Reorder columns
    df = df[
        [
            "title",
            "date",
            "author",
            "source",
            "url",
            "category",
            "keywords",
            "snippet",
            "full_content",
            "ai_summary",
            "ai_headline",
            "sentiment",
        ]
    ]

    df = df.reset_index(drop=True)
    logger.info(f"Processing complete. {len(df)} clean articles.")
    print(f"✅ Processing complete — {len(df)} clean articles")
    return df


def save_to_excel(df: pd.DataFrame) -> None:
    """
    Save processed DataFrame to Excel with formatting.

    Args:
        df: DataFrame to save
    """
    PROCESSED_PATH.parent.mkdir(parents=True, exist_ok=True)

    with pd.ExcelWriter(PROCESSED_PATH, engine="openpyxl") as writer:
        df.to_excel(writer, index=False, sheet_name="Processed News")

        # Auto-size columns
        ws = writer.sheets["Processed News"]
        for col in ws.columns:
            max_len = max(
                (len(str(cell.value)) if cell.value else 0 for cell in col),
                default=10,
            )
            ws.column_dimensions[col[0].column_letter].width = min(max_len + 4, 50)

    logger.info(f"Saved processed data to {PROCESSED_PATH}")
    print(f"💾 Saved processed data → {PROCESSED_PATH}")


def process() -> pd.DataFrame:
    """
    Entry point: load → process → save → return DataFrame.

    Returns:
        Processed DataFrame
    """
    articles = load_raw_data()
    df = process_articles(articles)
    save_to_excel(df)
    return df


if __name__ == "__main__":
    process()
