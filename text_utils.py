"""
text_utils.py
-------------
Centralized text processing utilities used across the pipeline.
Provides unified keyword extraction, text cleaning, and text analysis functions.
"""

import re
import logging
from collections import Counter
from typing import List
from constants import STOPWORDS, TEXT_CLEANING_CONFIG, PROCESSOR_CONFIG

logger = logging.getLogger(__name__)


def clean_text(text: str) -> str:
    """
    Clean and normalize text.
    Removes HTML, URLs, excess whitespace, and non-ASCII characters.

    Args:
        text: Input text to clean

    Returns:
        Cleaned text string
    """
    if not isinstance(text, str):
        return ""

    text = re.sub(r"<[^>]+>", "", text)  # Strip HTML tags
    if TEXT_CLEANING_CONFIG["remove_urls"]:
        text = re.sub(r"http\S+", "", text)  # Remove URLs
    text = re.sub(r"\s+", " ", text)  # Collapse whitespace
    if TEXT_CLEANING_CONFIG["remove_non_ascii"]:
        text = re.sub(r"[^\x20-\x7E]", "", text)  # Remove non-ASCII
    return text.strip()


def extract_keywords(text: str, top_n: int = None) -> List[str]:
    """
    Extract top N keywords from text by frequency.
    Filters out common stopwords and short words.

    Args:
        text: Input text to analyze
        top_n: Number of keywords to return (default: from config)

    Returns:
        List of top keywords, ordered by frequency
    """
    if top_n is None:
        top_n = PROCESSOR_CONFIG["keywords_per_article"]

    if not text or not isinstance(text, str):
        return []

    min_word_length = TEXT_CLEANING_CONFIG["min_word_length"]
    words = re.findall(rf"\b[a-zA-Z]{{{min_word_length},}}\b", text.lower())
    filtered = [w for w in words if w not in STOPWORDS]

    if not filtered:
        return []

    most_common = Counter(filtered).most_common(top_n)
    return [word for word, _ in most_common]


def get_global_keywords(texts: List[str], top_n: int = None) -> List[str]:
    """
    Extract top N keywords from a list of texts combined.
    More efficient than extracting per-text and deduplicating.

    Args:
        texts: List of text strings to analyze
        top_n: Number of keywords to return

    Returns:
        List of top keywords across all texts
    """
    if top_n is None:
        top_n = PROCESSOR_CONFIG["top_keywords_limit"]

    if not texts:
        return []

    min_word_length = TEXT_CLEANING_CONFIG["min_word_length"]
    all_words = []

    for text in texts:
        if not text or not isinstance(text, str):
            continue
        words = re.findall(rf"\b[a-zA-Z]{{{min_word_length},}}\b", text.lower())
        filtered = [w for w in words if w not in STOPWORDS]
        all_words.extend(filtered)

    if not all_words:
        return []

    most_common = Counter(all_words).most_common(top_n)
    return [word for word, _ in most_common]


def normalize_text(text: str) -> str:
    """
    Normalize text for comparison (lowercase, strip whitespace).

    Args:
        text: Input text

    Returns:
        Normalized text
    """
    if not isinstance(text, str):
        return ""
    return text.lower().strip()
