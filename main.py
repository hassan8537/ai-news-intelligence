"""
main.py
-------
Orchestrates the full AI News Intelligence pipeline:
1. Scrape news articles
2. Process and clean data
3. LLM analysis (summarize, headline, sentiment)
4. Generate visualizations
5. Generate HTML report
"""

import logging
import sys
import json
import time
from pathlib import Path
from typing import List, Dict, Optional

from constants import STOPWORDS
from text_utils import get_global_keywords

# Setup logging
Path("logs").mkdir(exist_ok=True)
logging.basicConfig(
    handlers=[
        logging.FileHandler("logs/main.log"),
        logging.StreamHandler(sys.stdout),
    ],
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
)
logger = logging.getLogger(__name__)

# Import project modules
from scraper import scrape_news
from processor import process, save_to_excel
from llm_utils import enrich_dataframe, generate_executive_summary, generate_insights
from visualizations import generate_all_visuals
from report_generator import generate_report

TOPIC = "Artificial Intelligence"


def print_banner() -> None:
    """Print pipeline banner."""
    print("\n" + "=" * 60)
    print("    AI-Powered News Intelligence System")
    print(f"       Topic: {TOPIC}")
    print("=" * 60 + "\n")


def main() -> None:
    """Execute the full news intelligence pipeline with error handling."""
    start_time = time.time()
    print_banner()

    try:
        # STEP 1: Scrape
        print("\n── STEP 1: Scraping News Articles ──────────────────────────")
        articles = scrape_news()
        if not articles:
            logger.error("No articles scraped. Exiting.")
            print("\n❌ Pipeline failed: No articles scraped")
            sys.exit(1)

        logger.info(f"Step 1 complete: {len(articles)} articles scraped")

        # STEP 2: Process
        print("\n── STEP 2: Processing & Cleaning Data ──────────────────────")
        df = process()

        if df.empty:
            logger.error("Processing returned empty DataFrame")
            print("\n❌ Pipeline failed: No articles after processing")
            sys.exit(1)

        logger.info(f"Step 2 complete: {len(df)} articles processed")

        # STEP 3: LLM Analysis
        print("\n── STEP 3: Groq AI Analysis ────────────────────────────")
        try:
            df = enrich_dataframe(df)
            logger.info("Step 3 complete: LLM enrichment successful")
        except Exception as e:
            logger.error(f"LLM enrichment failed: {e}")
            print(f"\n⚠️  LLM analysis failed: {e}")
            print("   Continuing with placeholder data...")
            # Continue with empty sentiment/summary columns
            df["ai_summary"] = df.get("ai_summary", "")
            df["ai_headline"] = df.get("ai_headline", "")
            df["sentiment"] = df.get("sentiment", "Neutral")

        # Save enriched data
        save_to_excel(df)
        logger.info("Enriched dataset saved to Excel")

        # STEP 4: Visualizations
        print("\n── STEP 4: Generating Visualizations ───────────────────────")
        try:
            visual_paths = generate_all_visuals(df)
            logger.info("Step 4 complete: Visualizations generated")
        except Exception as e:
            logger.error(f"Visualization generation failed: {e}")
            print(f"\n⚠️  Visualization error: {e}")
            visual_paths = {
                "sentiment": "",
                "keywords": "",
                "timeline": "",
                "categories": "",
                "wordcloud": "",
            }

        # STEP 5: Report Content Generation
        print("\n── STEP 5: Generating Report Content with Groq ───────────")

        # Build overview for executive summary
        sentiment_counts = df["sentiment"].value_counts().to_dict()
        categories = df["category"].value_counts().to_dict()
        top_keywords = get_global_keywords(
            (df["title"] + " " + df["full_content"]).tolist()
        )
        top5_titles = "\n".join(f"- {t}" for t in df["title"].head(10).tolist())
        articles_overview = (
            f"Topic: {TOPIC}\n"
            f"Total articles: {len(df)}\n"
            f"Date range: {df['date'].min()} to {df['date'].max()}\n"
            f"Sources: {df['source'].nunique()} unique sources\n"
            f"Sentiment breakdown: {sentiment_counts}\n"
            f"Categories: {categories}\n"
            f"Top keywords: {', '.join(top_keywords)}\n\n"
            f"Sample article titles:\n{top5_titles}"
        )

        try:
            print("     Generating executive summary...")
            executive_summary = generate_executive_summary(articles_overview)

            print("    Generating insights and recommendations...")
            insights = generate_insights(sentiment_counts, top_keywords, categories)
            logger.info("Step 5 complete: Report content generated")
        except Exception as e:
            logger.error(f"Report content generation failed: {e}")
            print(f"\n⚠️  Report generation error: {e}")
            executive_summary = "Unable to generate executive summary due to API error."
            insights = "Unable to generate insights due to API error."

        # STEP 6: Generate HTML Report
        print("\n── STEP 6: Building HTML Report ────────────────────────────")
        try:
            report_path = generate_report(
                df, executive_summary, insights, visual_paths, TOPIC
            )
            logger.info("Step 6 complete: HTML report generated")
        except Exception as e:
            logger.error(f"Report generation failed: {e}")
            print(f"\n❌ Failed to generate report: {e}")
            sys.exit(1)

        # Summary
        elapsed = round(time.time() - start_time, 1)
        print("\n" + "=" * 60)
        print("    Pipeline Complete!")
        print(f"     Total time: {elapsed}s")
        print(f"    Articles analyzed: {len(df)}")
        print(f"    Visuals saved: reports/visuals/")
        print(f"    Report: {report_path}")
        print("=" * 60 + "\n")
        logger.info(f"Pipeline complete in {elapsed}s — {len(df)} articles processed")

    except KeyboardInterrupt:
        print("\n\n❌ Pipeline interrupted by user")
        logger.info("Pipeline interrupted by user")
        sys.exit(1)
    except Exception as e:
        print(f"\n❌ Unexpected pipeline error: {e}")
        logger.exception("Unexpected error in main pipeline")
        sys.exit(1)


if __name__ == "__main__":
    main()
