"""
visualizations.py
-----------------
Generates and saves all required charts:
1. Sentiment Distribution (pie + bar)
2. Keyword Frequency (bar chart)
3. Publication Timeline (line chart)
4. Word Cloud (bonus)
"""

import logging
import re
import pandas as pd
import matplotlib
from typing import Dict, Optional

matplotlib.use("Agg")  # non-interactive backend for file saving
import matplotlib.pyplot as plt
from collections import Counter
from pathlib import Path

from constants import STOPWORDS, SENTIMENT_COLORS, CHART_PALETTE, VISUALIZATION_CONFIG
from text_utils import get_global_keywords

logger = logging.getLogger(__name__)

VISUALS_DIR = Path("reports/visuals")
VISUALS_DIR.mkdir(parents=True, exist_ok=True)


def plot_sentiment_distribution(df: pd.DataFrame) -> str:
    """
    Bar + Pie chart of sentiment distribution.

    Args:
        df: DataFrame with sentiment column

    Returns:
        Path to saved chart
    """
    sentiment_counts = df["sentiment"].value_counts()
    ordered = ["Positive", "Neutral", "Negative"]
    counts = [sentiment_counts.get(s, 0) for s in ordered]
    colors = [SENTIMENT_COLORS[s] for s in ordered]

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(14, 6))
    fig.suptitle(
        "Sentiment Distribution of AI News Articles",
        fontsize=16,
        fontweight="bold",
        y=1.02,
    )

    # Bar chart
    bars = ax1.bar(
        ordered, counts, color=colors, edgecolor="white", linewidth=1.5, width=0.5
    )
    ax1.set_title("Article Count by Sentiment", fontsize=13, pad=10)
    ax1.set_xlabel("Sentiment", fontsize=11)
    ax1.set_ylabel("Number of Articles", fontsize=11)
    ax1.set_ylim(0, max(counts) * 1.2 if max(counts) > 0 else 10)
    for bar, count in zip(bars, counts):
        ax1.text(
            bar.get_x() + bar.get_width() / 2,
            bar.get_height() + 0.3,
            str(count),
            ha="center",
            va="bottom",
            fontsize=12,
            fontweight="bold",
        )
    ax1.spines[["top", "right"]].set_visible(False)
    ax1.set_facecolor("#f9f9f9")

    # Pie chart
    non_zero = [(s, c) for s, c in zip(ordered, counts) if c > 0]
    if non_zero:
        labels, values = zip(*non_zero)
        pie_colors = [SENTIMENT_COLORS[s] for s in labels]
        wedges, texts, autotexts = ax2.pie(
            values,
            labels=labels,
            colors=pie_colors,
            autopct="%1.1f%%",
            startangle=140,
            wedgeprops={"edgecolor": "white", "linewidth": 2},
            textprops={"fontsize": 11},
        )
        for at in autotexts:
            at.set_fontweight("bold")
    ax2.set_title("Sentiment Breakdown (%)", fontsize=13, pad=10)

    plt.tight_layout()
    output_path = VISUALS_DIR / "sentiment_distribution.png"
    plt.savefig(output_path, dpi=VISUALIZATION_CONFIG["dpi"], bbox_inches="tight")
    plt.close()
    logger.info(f"Saved sentiment distribution chart to {output_path}")
    print(f"   📊 Saved: sentiment_distribution.png")
    return str(output_path)


def plot_keyword_frequency(df: pd.DataFrame) -> str:
    """
    Bar chart of top 15 keywords across all articles.

    Args:
        df: DataFrame with title and full_content columns

    Returns:
        Path to saved chart or empty string if no keywords found
    """
    # Use vectorized string concatenation for efficiency
    all_text = (
        (df["title"].fillna("") + " " + df["full_content"].fillna(""))
        .str.lower()
        .str.cat(sep=" ")
    )

    words = re.findall(r"\b[a-zA-Z]{4,}\b", all_text)
    filtered = [w for w in words if w not in STOPWORDS]
    top_keywords = Counter(filtered).most_common(15)

    if not top_keywords:
        logger.warning("No keywords found for frequency chart")
        return ""

    words_list, counts = zip(*top_keywords)

    fig, ax = plt.subplots(figsize=(12, 7))
    bars = ax.barh(
        list(reversed(words_list)),
        list(reversed(counts)),
        color=CHART_PALETTE[:15],
        edgecolor="white",
        linewidth=0.8,
    )

    ax.set_title(
        "Top 15 Keywords in AI News Articles", fontsize=15, fontweight="bold", pad=15
    )
    ax.set_xlabel("Frequency", fontsize=12)
    ax.set_ylabel("Keyword", fontsize=12)

    for bar, count in zip(bars, reversed(counts)):
        ax.text(
            bar.get_width() + 0.3,
            bar.get_y() + bar.get_height() / 2,
            str(count),
            va="center",
            fontsize=10,
            fontweight="bold",
        )

    ax.spines[["top", "right"]].set_visible(False)
    ax.set_facecolor("#f9f9f9")
    fig.patch.set_facecolor("#ffffff")
    plt.tight_layout()

    output_path = VISUALS_DIR / "keyword_frequency.png"
    plt.savefig(output_path, dpi=VISUALIZATION_CONFIG["dpi"], bbox_inches="tight")
    plt.close()
    logger.info(f"Saved keyword frequency chart to {output_path}")
    print(f"   📊 Saved: keyword_frequency.png")
    return str(output_path)


def plot_publication_timeline(df: pd.DataFrame) -> str:
    """
    Line chart of articles published over time.

    Args:
        df: DataFrame with date column

    Returns:
        Path to saved chart or empty string if no valid dates
    """
    df_copy = df.copy()
    df_copy["date"] = pd.to_datetime(df_copy["date"], errors="coerce")
    df_copy = df_copy.dropna(subset=["date"])

    if df_copy.empty:
        logger.warning("No valid dates for timeline chart")
        return ""

    timeline = df_copy.groupby(df_copy["date"].dt.date).size().reset_index()
    timeline.columns = ["date", "count"]
    timeline = timeline.sort_values("date")

    fig, ax = plt.subplots(figsize=(13, 6))
    ax.plot(
        timeline["date"],
        timeline["count"],
        color="#3498db",
        linewidth=2.5,
        marker="o",
        markersize=7,
        markerfacecolor="#2ecc71",
        markeredgecolor="white",
        markeredgewidth=1.5,
    )
    ax.fill_between(timeline["date"], timeline["count"], alpha=0.15, color="#3498db")

    ax.set_title(
        "AI News Publication Volume Over Time",
        fontsize=15,
        fontweight="bold",
        pad=15,
    )
    ax.set_xlabel("Date", fontsize=12)
    ax.set_ylabel("Articles Published", fontsize=12)
    ax.yaxis.set_major_locator(plt.MaxNLocator(integer=True))
    ax.spines[["top", "right"]].set_visible(False)
    ax.set_facecolor("#f9f9f9")
    fig.patch.set_facecolor("#ffffff")
    plt.xticks(rotation=30, ha="right")
    plt.tight_layout()

    output_path = VISUALS_DIR / "publication_timeline.png"
    plt.savefig(output_path, dpi=VISUALIZATION_CONFIG["dpi"], bbox_inches="tight")
    plt.close()
    logger.info(f"Saved publication timeline to {output_path}")
    print(f"   📊 Saved: publication_timeline.png")
    return str(output_path)


def plot_category_distribution(df: pd.DataFrame) -> str:
    """
    Bonus: Horizontal bar chart of article categories.

    Args:
        df: DataFrame with category column

    Returns:
        Path to saved chart
    """
    category_counts = df["category"].value_counts()

    fig, ax = plt.subplots(figsize=(10, 6))
    bars = ax.barh(
        category_counts.index,
        category_counts.values,
        color=CHART_PALETTE[: len(category_counts)],
        edgecolor="white",
    )
    for bar, count in zip(bars, category_counts.values):
        ax.text(
            bar.get_width() + 0.1,
            bar.get_y() + bar.get_height() / 2,
            str(count),
            va="center",
            fontsize=10,
            fontweight="bold",
        )

    ax.set_title(
        "Article Distribution by Category",
        fontsize=14,
        fontweight="bold",
        pad=12,
    )
    ax.set_xlabel("Number of Articles", fontsize=11)
    ax.spines[["top", "right"]].set_visible(False)
    ax.set_facecolor("#f9f9f9")
    plt.tight_layout()

    output_path = VISUALS_DIR / "category_distribution.png"
    plt.savefig(output_path, dpi=VISUALIZATION_CONFIG["dpi"], bbox_inches="tight")
    plt.close()
    print(f"   📊 Saved: category_distribution.png")
    return str(output_path)


def generate_wordcloud(df: pd.DataFrame) -> str:
    """
    Optional bonus: Word cloud of all article keywords.

    Args:
        df: DataFrame with keywords column

    Returns:
        Path to saved chart or empty string if wordcloud not installed
    """
    try:
        from wordcloud import WordCloud

        all_text = " ".join(df["title"].fillna("") + " " + df["keywords"].fillna(""))
        wc = WordCloud(
            width=VISUALIZATION_CONFIG["wordcloud_width"],
            height=VISUALIZATION_CONFIG["wordcloud_height"],
            background_color="white",
            colormap="Blues",
            max_words=VISUALIZATION_CONFIG["wordcloud_max_words"],
            stopwords=STOPWORDS,
        ).generate(all_text)

        fig, ax = plt.subplots(figsize=(14, 7))
        ax.imshow(wc, interpolation="bilinear")
        ax.axis("off")
        ax.set_title(
            "Word Cloud — AI News Keywords",
            fontsize=16,
            fontweight="bold",
            pad=15,
        )
        plt.tight_layout()

        output_path = VISUALS_DIR / "wordcloud.png"
        plt.savefig(output_path, dpi=VISUALIZATION_CONFIG["dpi"], bbox_inches="tight")
        plt.close()
        print(f"   📊 Saved: wordcloud.png")
        return str(output_path)
    except ImportError:
        logger.warning("wordcloud package not installed — skipping word cloud")
        print(
            "   ⚠️  wordcloud not installed, skipping. Install with: pip install wordcloud"
        )
        return ""


def generate_all_visuals(df: pd.DataFrame) -> Dict[str, str]:
    """
    Generate all visualizations and return paths.

    Args:
        df: Processed DataFrame with all article data

    Returns:
        Dictionary with keys for sentiment, keywords, timeline, categories, wordcloud
    """
    print("📈 Generating visualizations...")
    paths = {
        "sentiment": plot_sentiment_distribution(df),
        "keywords": plot_keyword_frequency(df),
        "timeline": plot_publication_timeline(df),
        "categories": plot_category_distribution(df),
        "wordcloud": generate_wordcloud(df),
    }
    print("✅ All visualizations saved")
    return paths
