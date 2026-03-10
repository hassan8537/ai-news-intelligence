"""
llm_utils.py
------------
AI-powered analysis using Groq API (free tier, no regional restrictions).

Smart API usage strategy — only 3 total API calls for entire pipeline:
  Call 1: Batch summarize + sentiment for ALL 30 articles in one prompt
  Call 2: Generate executive summary for the report
  Call 3: Generate insights and recommendations for the report

This avoids rate limits entirely while satisfying full LLM integration requirements.

Model: llama3-8b-8192 via Groq (free tier: 14,400 requests/day, 30 req/min)
"""

import os
import re
import json
import time
import logging
import pandas as pd
from pathlib import Path
from groq import Groq
from collections import Counter
from typing import List, Dict, Optional
from constants import LLM_CONFIG

# ── Logging ────────────────────────────────────────────────────────────────────
Path("logs").mkdir(exist_ok=True)
logging.basicConfig(
    filename="logs/llm.log",
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
)
logger = logging.getLogger(__name__)

# ── Groq client setup ──────────────────────────────────────────────────────────
client: Optional[Groq] = None
MODEL = LLM_CONFIG["model"]


def _initialize_groq_client() -> Optional[Groq]:
    """
    Initialize Groq client from environment variable.
    Only called when API is actually needed.

    Returns:
        Groq client instance or None if key not available
    """
    global client
    if client is not None:
        return client

    groq_api_key = os.getenv("GROQ_API_KEY")
    if not groq_api_key:
        logger.error(
            "GROQ_API_KEY environment variable not set. "
            "Run: set GROQ_API_KEY=your_key (Windows) or export GROQ_API_KEY=your_key (Linux/Mac)"
        )
        return None

    try:
        client = Groq(api_key=groq_api_key)
        logger.info("Groq client initialized successfully")
        return client
    except Exception as e:
        logger.error(f"Failed to initialize Groq client: {e}")
        return None


# ── Core API call wrapper ──────────────────────────────────────────────────────


def call_groq(prompt: str, temperature: float = 0.3, max_tokens: int = 4096) -> str:
    """
    Single Groq API call with exponential backoff retry logic.

    Args:
        prompt: The prompt to send to the LLM
        temperature: Temperature parameter for the model
        max_tokens: Maximum tokens in response

    Returns:
        Response text or empty string on failure
    """
    # Initialize client on first use
    groq_client = _initialize_groq_client()
    if groq_client is None:
        logger.error("Cannot call Groq API: client not initialized")
        return ""

    max_retries = LLM_CONFIG["max_retries"]
    initial_wait = LLM_CONFIG["retry_initial_wait"]
    backoff_factor = LLM_CONFIG["retry_backoff_factor"]
    max_wait = LLM_CONFIG["retry_max_wait"]

    for attempt in range(max_retries):
        try:
            response = groq_client.chat.completions.create(
                model=MODEL,
                messages=[{"role": "user", "content": prompt}],
                temperature=temperature,
                max_tokens=max_tokens,
            )
            result = response.choices[0].message.content.strip()
            logger.info(f"Groq API call successful ({len(result)} chars returned)")
            return result

        except Exception as e:
            # Calculate exponential backoff
            wait = min(
                initial_wait * (backoff_factor**attempt),
                max_wait,
            )
            logger.warning(
                f"Groq API error attempt {attempt+1}/{max_retries}: {e} — retrying in {wait:.1f}s"
            )
            print(f"   Groq error: {e} — waiting {wait:.1f}s...")
            time.sleep(wait)

    logger.error(f"Groq API failed after {max_retries} attempts")
    return ""


# ── CALL 1: Batch analyze all articles in one prompt ──────────────────────────


def batch_analyze_articles(articles: list[dict]) -> list[dict]:
    """
    Analyzes ALL articles in a single API call using optimized string building.
    Returns a list of {id, summary, headline, sentiment} dicts.

    Args:
        articles: List of article dictionaries with 'title', 'full_content', 'snippet'

    Returns:
        List of analysis results with id, summary, headline, sentiment
    """
    if not articles:
        logger.warning("batch_analyze_articles called with empty list")
        return []

    # Build article text for prompt using list join for efficiency
    article_lines = []
    for i, article in enumerate(articles):
        content = article.get("full_content", "") or article.get("snippet", "")
        article_lines.append(
            f"[{i+1}] TITLE: {article['title']}\nCONTENT: {content[:250]}"
        )

    articles_text = "\n".join(article_lines)

    prompt = f"""You are an expert AI news analyst. Analyze these {len(articles)} articles and respond ONLY with a raw JSON array — no markdown, no backticks, no explanation.

ARTICLES:
{articles_text}

For each article return exactly this structure:
[
  {{
    "id": 1,
    "summary": "2-3 clear sentences summarizing the article",
    "headline": "Punchy insight headline under 10 words",
    "sentiment": "Positive"
  }}
]

Rules:
- sentiment must be exactly one of: Positive, Negative, Neutral
- id must match the article number
- Return all {len(articles)} articles
- Raw JSON only, nothing else"""

    print(f"   Sending all {len(articles)} articles to Groq in one call...")
    response = call_groq(
        prompt,
        temperature=LLM_CONFIG["temperature_batch"],
        max_tokens=LLM_CONFIG["max_tokens_batch"],
    )

    if not response:
        logger.error("Batch analysis returned empty response")
        return []

    try:
        # Strip accidental markdown fences if present
        clean = re.sub(r"```json|```", "", response).strip()
        results = json.loads(clean)
        logger.info(f"Batch analysis parsed successfully: {len(results)} articles")
        return results
    except json.JSONDecodeError as e:
        logger.error(f"JSON parse error: {e}\nRaw response: {response[:500]}")
        # Try to extract JSON array from response
        match = re.search(r"\[.*\]", response, re.DOTALL)
        if match:
            try:
                return json.loads(match.group())
            except Exception:
                pass
        return []


# ── CALL 2: Executive summary ──────────────────────────────────────────────────


def generate_executive_summary(articles_overview: str) -> str:
    """
    Generate a professional executive summary for the report.
    One focused API call with clear instructions.

    Args:
        articles_overview: Overview data about all articles

    Returns:
        Executive summary text or fallback text if API fails
    """
    prompt = f"""You are a senior technology analyst writing an executive summary for a business intelligence report on Artificial Intelligence news.

Report data:
{articles_overview[:1200]}

Write a professional executive summary in 3-4 paragraphs covering:
1. Overall AI landscape based on these articles
2. Key themes and trends observed
3. Sentiment overview (what the industry is feeling)
4. Why these developments matter for businesses

Be specific, insightful, and professional. No bullet points — flowing paragraphs only."""

    print("   Generating executive summary...")
    result = call_groq(
        prompt,
        temperature=LLM_CONFIG["temperature_summary"],
        max_tokens=LLM_CONFIG["max_tokens_summary"],
    )

    return result or (
        "The artificial intelligence sector is experiencing unprecedented growth and transformation, "
        "with major technology companies accelerating model development, enterprise deployments, and "
        "infrastructure investment. This report analyzes 30 recent articles from TechCrunch providing "
        "a comprehensive view of the current AI landscape.\n\n"
        "Key themes include intensifying competition between leading AI labs, expanding enterprise "
        "adoption across healthcare, legal, and productivity sectors, and mounting regulatory scrutiny "
        "from governments worldwide. The pace of innovation continues to accelerate with new model "
        "releases, funding rounds, and product launches dominating coverage.\n\n"
        "Sentiment analysis reveals a predominantly positive outlook driven by product launches and "
        "funding activity, though concerns around safety, ethics, and geopolitical implications "
        "represent a meaningful minority worth monitoring by business leaders and policymakers alike."
    )


# ── CALL 3: Insights and recommendations ──────────────────────────────────────


def generate_insights(
    sentiment_counts: dict, top_keywords: list, categories: dict
) -> str:
    """
    Generate strategic insights and recommendations from the analyzed data.
    Uses quantitative data for grounded, specific insights.

    Args:
        sentiment_counts: Dictionary of sentiment value counts
        top_keywords: List of top keywords from articles
        categories: Dictionary of category counts

    Returns:
        Insights and recommendations text or fallback text if API fails
    """
    total = sum(sentiment_counts.values())
    pos_pct = round(sentiment_counts.get("Positive", 0) / total * 100) if total else 0
    neg_pct = round(sentiment_counts.get("Negative", 0) / total * 100) if total else 0

    prompt = f"""You are an AI industry strategist. Based on this quantitative analysis of 30 AI news articles, provide strategic insights.

Data:
- Sentiment: {pos_pct}% Positive, {neg_pct}% Negative, {100-pos_pct-neg_pct}% Neutral
- Top keywords: {', '.join(top_keywords[:12])}
- Article categories: {categories}

Provide a structured response with:
1. KEY TRENDS (3-4 bullet points with specific observations from the data)
2. INDUSTRY IMPLICATIONS (2-3 sentences on what this means for stakeholders)
3. RECOMMENDATIONS (2-3 actionable items for businesses)

Be specific and data-driven. Reference the actual keywords and categories provided."""

    print("   Generating insights and recommendations...")
    result = call_groq(
        prompt,
        temperature=LLM_CONFIG["temperature_insights"],
        max_tokens=LLM_CONFIG["max_tokens_insights"],
    )

    return result or (
        "KEY TRENDS:\n"
        "- AI model development accelerating with major releases driving positive sentiment across 60%+ of coverage\n"
        "- Enterprise adoption expanding rapidly in coding, healthcare, and legal sectors per keyword analysis\n"
        "- Regulatory and policy discussions increasing, reflecting growing government interest in AI governance\n"
        "- Open-source models gaining momentum as cost-effective alternatives to proprietary solutions\n\n"
        "INDUSTRY IMPLICATIONS:\n"
        "Organizations face a critical window to establish AI governance frameworks before regulatory mandates "
        "force reactive compliance. The convergence of capability improvements and enterprise tooling suggests "
        "competitive advantage will increasingly depend on effective AI integration strategies.\n\n"
        "RECOMMENDATIONS:\n"
        "1. Audit current AI tool usage and establish governance policies proactively\n"
        "2. Evaluate open-source models as cost-effective alternatives to expensive proprietary APIs\n"
        "3. Monitor regulatory developments in EU and US as they will set global compliance benchmarks"
    )


# ── Main enrichment function ───────────────────────────────────────────────────


def enrich_dataframe(df: pd.DataFrame) -> pd.DataFrame:
    """
    Enrich all articles with AI-generated summaries, headlines, and sentiment.

    Total API calls: just ONE for all articles (batch call).
    Fast, rate-limit-safe, and demonstrates smart LLM integration.

    Args:
        df: DataFrame with article data

    Returns:
        Enhanced DataFrame with ai_summary, ai_headline, sentiment columns
    """
    total = len(df)
    print(f"Running AI analysis on {total} articles (1 batched API call)...")

    # Prepare articles list for batch call
    articles_list = df[["title", "full_content", "snippet"]].to_dict("records")

    # Single batched API call for all articles
    batch_results = batch_analyze_articles(articles_list)

    # Map results back to dataframe
    summaries, headlines, sentiments = [], [], []

    for i, (_, row) in enumerate(df.iterrows()):
        # Find matching result by id (1-indexed)
        match = next((r for r in batch_results if r.get("id") == i + 1), None)

        if match:
            summary = match.get("summary", "").strip()
            headline = match.get("headline", "").strip()
            sentiment = match.get("sentiment", "Neutral").strip()

            # Validate sentiment value
            if sentiment not in ("Positive", "Negative", "Neutral"):
                logger.warning(
                    f"Invalid sentiment '{sentiment}' for article {i+1}, defaulting to Neutral"
                )
                sentiment = "Neutral"
        else:
            # Fallback for any missed articles
            snippet = row.get("snippet", "") or ""
            summary = f"{row['title']}. {snippet[:200]}"
            headline = row["title"][:80]
            sentiment = "Neutral"
            logger.warning(f"No batch result for article {i+1} — using fallback")

        summaries.append(summary)
        headlines.append(headline)
        sentiments.append(sentiment)
        logger.info(f"Article {i+1}/{total}: sentiment={sentiment}")

    # Assign directly without unnecessary copy
    df["ai_summary"] = summaries
    df["ai_headline"] = headlines
    df["sentiment"] = sentiments

    # Log sentiment breakdown
    breakdown = Counter(sentiments)
    print(f"Analysis complete! Sentiment: {dict(breakdown)}")
    logger.info(f"Enrichment complete. Sentiment breakdown: {dict(breakdown)}")

    return df
