"""
report_generator.py
-------------------
Generates a premium dark-themed HTML intelligence report.
Aesthetic: Editorial data journalism — think Bloomberg Terminal meets modern newsroom.
"""

import base64
import logging
import pandas as pd
from pathlib import Path
from datetime import datetime
from html import escape
from typing import Dict, Optional

logger = logging.getLogger(__name__)
REPORT_PATH = Path("reports/news_intelligence_report.html")


def image_to_base64(path: str) -> str:
    """
    Convert image file to base64 string for embedding in HTML.

    Args:
        path: Path to image file

    Returns:
        Base64 encoded string or empty string on error
    """
    try:
        with open(path, "rb") as f:
            return base64.b64encode(f.read()).decode("utf-8")
    except FileNotFoundError:
        logger.warning(f"Image file not found: {path}")
        return ""
    except (IOError, OSError) as e:
        logger.warning(f"Error reading image {path}: {e}")
        return ""
    except UnicodeDecodeError as e:
        logger.warning(f"Error encoding image {path} to base64: {e}")
        return ""


def build_html_report(
    df, executive_summary, insights, visual_paths, topic="Artificial Intelligence"
):
    today = datetime.now().strftime("%B %d, %Y")
    now_time = datetime.now().strftime("%H:%M UTC")
    total_articles = len(df)
    sentiment_counts = df["sentiment"].value_counts().to_dict()
    sources = df["source"].nunique()
    categories = df["category"].value_counts().to_dict()

    pos = sentiment_counts.get("Positive", 0)
    neu = sentiment_counts.get("Neutral", 0)
    neg = sentiment_counts.get("Negative", 0)
    total_s = pos + neu + neg or 1
    pos_pct = round(pos / total_s * 100)
    neu_pct = round(neu / total_s * 100)
    neg_pct = round(neg / total_s * 100)

    top5 = df[df["ai_summary"].str.len() > 20].head(5)

    # Cache for base64 encoded images to avoid re-reading/re-encoding
    b64_cache: Dict[str, str] = {}

    def image_to_base64_cached(path: str) -> str:
        """Load and cache base64 conversion of images."""
        if path in b64_cache:
            return b64_cache[path]
        b64_cache[path] = image_to_base64(path)
        return b64_cache[path]

    def img_tag(key, alt):
        path = visual_paths.get(key, "")
        if path and Path(path).exists():
            b64 = image_to_base64_cached(path)
            if b64:
                return f'<img src="data:image/png;base64,{b64}" alt="{escape(alt)}" class="chart-img">'
        return '<p class="no-chart">Chart unavailable</p>'

    # Generate category rows with HTML escaping
    cat_rows = "".join(
        f'<tr><td class="cat-name">{escape(str(cat))}</td><td class="cat-count">{count}</td><td><div class="cat-bar"><div class="cat-fill" style="width:{round(count/total_articles*100)}%"></div></div></td></tr>'
        for cat, count in categories.items()
    )

    # Generate article cards with HTML escaping
    article_cards = ""
    sentiment_icons = {"Positive": "▲", "Negative": "▼", "Neutral": "●"}
    for idx, (_, row) in enumerate(top5.iterrows()):
        s = row["sentiment"]
        icon = sentiment_icons.get(s, "●")
        article_cards += f"""
        <div class="article-card" data-sentiment="{s.lower()}">
            <div class="card-number">{str(idx+1).zfill(2)}</div>
            <div class="card-body">
                <div class="card-top">
                    <span class="sentiment-tag sentiment-{s.lower()}">{icon} {s}</span>
                    <span class="card-category">{escape(str(row['category']))}</span>
                    <span class="card-date">{escape(str(row['date']))}</span>
                </div>
                <h3 class="card-title">{escape(str(row['title']))}</h3>
                <p class="card-headline">"{escape(str(row['ai_headline']))}"</p>
                <p class="card-summary">{escape(str(row['ai_summary']))}</p>
                <a href="{escape(str(row['url']))}" target="_blank" class="card-link">READ FULL ARTICLE <span class="arrow">→</span></a>
            </div>
        </div>"""

    # Escape insights and executive summary before inserting into HTML
    insights_html = escape(str(insights)).replace("\n", "<br>")
    exec_html = (
        escape(str(executive_summary))
        .replace("\n\n", "</p><p class='exec-para'>")
        .replace("\n", " ")
    )

    html = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>AI Intelligence Report — {today}</title>
<link rel="preconnect" href="https://fonts.googleapis.com">
<link href="https://fonts.googleapis.com/css2?family=Bebas+Neue&family=IBM+Plex+Mono:wght@400;600&family=IBM+Plex+Sans:ital,wght@0,300;0,400;0,600;1,300&display=swap" rel="stylesheet">
<style>
:root {{
    --bg:        #0a0a0f;
    --surface:   #111118;
    --surface2:  #1a1a24;
    --border:    #2a2a3a;
    --accent:    #00d4ff;
    --accent2:   #7c3aed;
    --pos:       #00e676;
    --neg:       #ff1744;
    --neu:       #ffc400;
    --text:      #e8e8f0;
    --muted:     #6b6b80;
    --mono:      'IBM Plex Mono', monospace;
    --sans:      'IBM Plex Sans', sans-serif;
    --display:   'Bebas Neue', sans-serif;
}}

* {{ margin: 0; padding: 0; box-sizing: border-box; }}

html {{ scroll-behavior: smooth; }}

body {{
    background: var(--bg);
    color: var(--text);
    font-family: var(--sans);
    font-size: 15px;
    line-height: 1.7;
    overflow-x: hidden;
}}

/* ── NOISE TEXTURE OVERLAY ── */
body::before {{
    content: '';
    position: fixed;
    inset: 0;
    background-image: url("data:image/svg+xml,%3Csvg viewBox='0 0 256 256' xmlns='http://www.w3.org/2000/svg'%3E%3Cfilter id='noise'%3E%3CfeTurbulence type='fractalNoise' baseFrequency='0.9' numOctaves='4' stitchTiles='stitch'/%3E%3C/filter%3E%3Crect width='100%25' height='100%25' filter='url(%23noise)' opacity='0.03'/%3E%3C/svg%3E");
    pointer-events: none;
    z-index: 999;
    opacity: 0.4;
}}

/* ── SCROLLBAR ── */
::-webkit-scrollbar {{ width: 4px; }}
::-webkit-scrollbar-track {{ background: var(--bg); }}
::-webkit-scrollbar-thumb {{ background: var(--accent); border-radius: 2px; }}

/* ── TICKER BAR ── */
.ticker {{
    background: var(--accent);
    color: var(--bg);
    font-family: var(--mono);
    font-size: 11px;
    font-weight: 600;
    padding: 6px 0;
    overflow: hidden;
    white-space: nowrap;
    letter-spacing: 0.05em;
}}
.ticker-inner {{
    display: inline-block;
    animation: ticker 30s linear infinite;
}}
@keyframes ticker {{
    from {{ transform: translateX(100vw); }}
    to   {{ transform: translateX(-100%); }}
}}

/* ── HEADER ── */
.header {{
    position: relative;
    padding: 80px 60px 60px;
    border-bottom: 1px solid var(--border);
    overflow: hidden;
    background: radial-gradient(ellipse at 20% 50%, rgba(0,212,255,0.05) 0%, transparent 60%),
                radial-gradient(ellipse at 80% 20%, rgba(124,58,237,0.08) 0%, transparent 50%);
}}

.header-grid {{
    display: grid;
    grid-template-columns: 1fr auto;
    gap: 40px;
    align-items: end;
    max-width: 1200px;
    margin: 0 auto;
}}

.header-label {{
    font-family: var(--mono);
    font-size: 11px;
    color: var(--accent);
    letter-spacing: 0.2em;
    text-transform: uppercase;
    margin-bottom: 16px;
}}

.header h1 {{
    font-family: var(--display);
    font-size: clamp(52px, 8vw, 96px);
    line-height: 0.95;
    letter-spacing: 0.02em;
    color: var(--text);
    text-transform: uppercase;
}}

.header h1 span {{
    color: var(--accent);
    display: block;
}}

.header-meta {{
    text-align: right;
    font-family: var(--mono);
    font-size: 12px;
    color: var(--muted);
    line-height: 2;
}}

.header-meta .live-dot {{
    display: inline-block;
    width: 7px;
    height: 7px;
    background: var(--pos);
    border-radius: 50%;
    margin-right: 6px;
    animation: pulse 2s infinite;
}}

@keyframes pulse {{
    0%, 100% {{ opacity: 1; box-shadow: 0 0 0 0 rgba(0,230,118,0.4); }}
    50% {{ opacity: 0.8; box-shadow: 0 0 0 6px rgba(0,230,118,0); }}
}}

.topic-chip {{
    display: inline-block;
    margin-top: 24px;
    padding: 8px 20px;
    border: 1px solid var(--accent);
    color: var(--accent);
    font-family: var(--mono);
    font-size: 12px;
    letter-spacing: 0.15em;
    text-transform: uppercase;
}}

/* ── LAYOUT ── */
.container {{
    max-width: 1200px;
    margin: 0 auto;
    padding: 60px 60px;
}}

/* ── SECTION ── */
.section {{
    margin-bottom: 80px;
    animation: fadeUp 0.6s ease both;
}}

@keyframes fadeUp {{
    from {{ opacity: 0; transform: translateY(20px); }}
    to   {{ opacity: 1; transform: translateY(0); }}
}}

.section-header {{
    display: flex;
    align-items: center;
    gap: 16px;
    margin-bottom: 32px;
    padding-bottom: 16px;
    border-bottom: 1px solid var(--border);
}}

.section-num {{
    font-family: var(--mono);
    font-size: 11px;
    color: var(--accent);
    letter-spacing: 0.15em;
    opacity: 0.7;
}}

.section-title {{
    font-family: var(--display);
    font-size: 28px;
    letter-spacing: 0.06em;
    color: var(--text);
    text-transform: uppercase;
}}

/* ── METRICS GRID ── */
.metrics-grid {{
    display: grid;
    grid-template-columns: repeat(4, 1fr);
    gap: 2px;
    background: var(--border);
    border: 1px solid var(--border);
    margin-bottom: 2px;
}}

.metric-card {{
    background: var(--surface);
    padding: 32px 24px;
    position: relative;
    overflow: hidden;
    transition: background 0.2s;
}}

.metric-card::before {{
    content: '';
    position: absolute;
    top: 0; left: 0; right: 0;
    height: 2px;
    background: var(--accent);
    transform: scaleX(0);
    transition: transform 0.3s;
    transform-origin: left;
}}

.metric-card:hover::before {{ transform: scaleX(1); }}
.metric-card:hover {{ background: var(--surface2); }}

.metric-value {{
    font-family: var(--display);
    font-size: 52px;
    color: var(--accent);
    line-height: 1;
    margin-bottom: 8px;
    letter-spacing: 0.02em;
}}

.metric-label {{
    font-family: var(--mono);
    font-size: 11px;
    color: var(--muted);
    letter-spacing: 0.1em;
    text-transform: uppercase;
}}

/* ── SENTIMENT ROW ── */
.sentiment-grid {{
    display: grid;
    grid-template-columns: repeat(3, 1fr);
    gap: 2px;
    background: var(--border);
    border: 1px solid var(--border);
    margin-top: 2px;
}}

.sent-card {{
    background: var(--surface);
    padding: 28px 24px;
    display: flex;
    align-items: center;
    gap: 20px;
    transition: background 0.2s;
}}

.sent-card:hover {{ background: var(--surface2); }}

.sent-pct {{
    font-family: var(--display);
    font-size: 56px;
    line-height: 1;
    letter-spacing: 0.02em;
}}

.sent-card.positive .sent-pct {{ color: var(--pos); }}
.sent-card.neutral  .sent-pct {{ color: var(--neu); }}
.sent-card.negative .sent-pct {{ color: var(--neg); }}

.sent-info {{}}
.sent-name {{
    font-family: var(--mono);
    font-size: 12px;
    letter-spacing: 0.12em;
    text-transform: uppercase;
    color: var(--muted);
    margin-bottom: 4px;
}}

.sent-count {{
    font-family: var(--mono);
    font-size: 22px;
    color: var(--text);
    font-weight: 600;
}}

.sent-bar-wrap {{
    flex: 1;
    height: 4px;
    background: var(--border);
    border-radius: 2px;
    overflow: hidden;
    align-self: center;
}}

.sent-bar {{
    height: 100%;
    border-radius: 2px;
    transition: width 1s ease;
}}

.sent-card.positive .sent-bar {{ background: var(--pos); width: {pos_pct}%; }}
.sent-card.neutral  .sent-bar {{ background: var(--neu); width: {neu_pct}%; }}
.sent-card.negative .sent-bar {{ background: var(--neg); width: {neg_pct}%; }}

/* ── EXECUTIVE SUMMARY ── */
.exec-block {{
    background: var(--surface);
    border: 1px solid var(--border);
    border-left: 3px solid var(--accent);
    padding: 40px 48px;
    position: relative;
}}

.exec-block::before {{
    content: '"';
    position: absolute;
    top: 20px;
    left: 20px;
    font-family: var(--display);
    font-size: 80px;
    color: var(--accent);
    opacity: 0.15;
    line-height: 1;
}}

.exec-para {{
    font-size: 15px;
    color: #c8c8d8;
    line-height: 1.9;
    font-weight: 300;
    margin-bottom: 20px;
}}

.exec-para:last-child {{ margin-bottom: 0; }}

/* ── CHARTS ── */
.chart-wrap {{
    background: var(--surface);
    border: 1px solid var(--border);
    padding: 8px;
    transition: border-color 0.2s;
}}

.chart-wrap:hover {{ border-color: var(--accent); }}

.chart-img {{
    width: 100%;
    display: block;
    filter: brightness(1.05) contrast(1.02);
}}

.chart-duo {{
    display: grid;
    grid-template-columns: 1fr 1fr;
    gap: 2px;
    background: var(--border);
}}

/* ── CATEGORY TABLE ── */
.cat-table {{
    width: 100%;
    border-collapse: collapse;
    font-family: var(--mono);
    font-size: 13px;
}}

.cat-table th {{
    text-align: left;
    padding: 12px 16px;
    font-size: 10px;
    letter-spacing: 0.15em;
    text-transform: uppercase;
    color: var(--muted);
    border-bottom: 1px solid var(--border);
}}

.cat-name {{ color: var(--text); padding: 14px 16px; }}
.cat-count {{ color: var(--accent); font-weight: 600; padding: 14px 16px; width: 60px; }}

.cat-table tr {{ border-bottom: 1px solid var(--border); transition: background 0.15s; }}
.cat-table tr:hover {{ background: var(--surface2); }}

.cat-bar {{
    height: 4px;
    background: var(--border);
    border-radius: 2px;
    width: 120px;
    overflow: hidden;
}}

.cat-fill {{
    height: 100%;
    background: linear-gradient(90deg, var(--accent2), var(--accent));
    border-radius: 2px;
    transition: width 1s ease;
}}

/* ── ARTICLE CARDS ── */
.articles-list {{
    display: flex;
    flex-direction: column;
    gap: 2px;
    background: var(--border);
    border: 1px solid var(--border);
}}

.article-card {{
    background: var(--surface);
    padding: 32px 36px;
    display: grid;
    grid-template-columns: 60px 1fr;
    gap: 28px;
    align-items: start;
    transition: background 0.2s;
    position: relative;
    overflow: hidden;
}}

.article-card::after {{
    content: '';
    position: absolute;
    left: 0; top: 0; bottom: 0;
    width: 3px;
    background: var(--accent);
    transform: scaleY(0);
    transition: transform 0.3s;
    transform-origin: bottom;
}}

.article-card:hover::after {{ transform: scaleY(1); }}
.article-card:hover {{ background: var(--surface2); }}

.card-number {{
    font-family: var(--display);
    font-size: 42px;
    color: var(--border);
    line-height: 1;
    margin-top: 4px;
    transition: color 0.2s;
}}

.article-card:hover .card-number {{ color: var(--accent); opacity: 0.4; }}

.card-top {{
    display: flex;
    align-items: center;
    gap: 12px;
    margin-bottom: 12px;
    flex-wrap: wrap;
}}

.sentiment-tag {{
    font-family: var(--mono);
    font-size: 10px;
    font-weight: 600;
    letter-spacing: 0.12em;
    text-transform: uppercase;
    padding: 4px 10px;
    border-radius: 2px;
}}

.sentiment-positive {{ background: rgba(0,230,118,0.1); color: var(--pos); border: 1px solid rgba(0,230,118,0.3); }}
.sentiment-negative {{ background: rgba(255,23,68,0.1);  color: var(--neg); border: 1px solid rgba(255,23,68,0.3); }}
.sentiment-neutral  {{ background: rgba(255,196,0,0.1);  color: var(--neu); border: 1px solid rgba(255,196,0,0.3); }}

.card-category {{
    font-family: var(--mono);
    font-size: 10px;
    color: var(--muted);
    letter-spacing: 0.1em;
    text-transform: uppercase;
}}

.card-date {{
    font-family: var(--mono);
    font-size: 10px;
    color: var(--muted);
    margin-left: auto;
}}

.card-title {{
    font-family: var(--sans);
    font-size: 17px;
    font-weight: 600;
    color: var(--text);
    line-height: 1.4;
    margin-bottom: 10px;
}}

.card-headline {{
    font-family: var(--sans);
    font-style: italic;
    font-weight: 300;
    font-size: 14px;
    color: var(--accent);
    margin-bottom: 12px;
    opacity: 0.9;
}}

.card-summary {{
    font-size: 14px;
    color: #8888aa;
    line-height: 1.75;
    margin-bottom: 16px;
}}

.card-link {{
    font-family: var(--mono);
    font-size: 11px;
    letter-spacing: 0.15em;
    color: var(--muted);
    text-decoration: none;
    text-transform: uppercase;
    transition: color 0.2s;
    display: inline-flex;
    align-items: center;
    gap: 8px;
}}

.card-link:hover {{ color: var(--accent); }}
.arrow {{ transition: transform 0.2s; }}
.card-link:hover .arrow {{ transform: translateX(4px); }}

/* ── INSIGHTS ── */
.insights-block {{
    background: var(--surface);
    border: 1px solid var(--border);
    border-left: 3px solid var(--accent2);
    padding: 40px 48px;
    font-size: 14px;
    color: #b0b0cc;
    line-height: 1.9;
}}

/* ── NO CHART ── */
.no-chart {{
    padding: 40px;
    text-align: center;
    color: var(--muted);
    font-family: var(--mono);
    font-size: 12px;
}}

/* ── FOOTER ── */
.footer {{
    border-top: 1px solid var(--border);
    padding: 40px 60px;
    display: flex;
    justify-content: space-between;
    align-items: center;
    max-width: 1200px;
    margin: 0 auto;
}}

.footer-brand {{
    font-family: var(--display);
    font-size: 20px;
    letter-spacing: 0.1em;
    color: var(--muted);
}}

.footer-meta {{
    font-family: var(--mono);
    font-size: 11px;
    color: var(--muted);
    text-align: right;
    line-height: 2;
}}

/* ── DIVIDER ── */
.divider {{
    height: 1px;
    background: linear-gradient(90deg, transparent, var(--border), transparent);
    margin: 0;
}}

@media (max-width: 900px) {{
    .container {{ padding: 40px 24px; }}
    .header {{ padding: 50px 24px 40px; }}
    .header-grid {{ grid-template-columns: 1fr; }}
    .header-meta {{ text-align: left; }}
    .metrics-grid {{ grid-template-columns: repeat(2, 1fr); }}
    .sentiment-grid {{ grid-template-columns: 1fr; }}
    .chart-duo {{ grid-template-columns: 1fr; }}
    .article-card {{ grid-template-columns: 1fr; }}
    .card-number {{ display: none; }}
    .footer {{ flex-direction: column; gap: 16px; text-align: center; }}
    .footer-meta {{ text-align: center; }}
}}
</style>
</head>
<body>

<!-- TICKER -->
<div class="ticker">
  <span class="ticker-inner">
    &nbsp;&nbsp;&nbsp;
    TOPIC: {topic.upper()}
    &nbsp;&nbsp;///&nbsp;&nbsp;
    ARTICLES ANALYZED: {total_articles}
    &nbsp;&nbsp;///&nbsp;&nbsp;
    SENTIMENT: {pos_pct}% POSITIVE · {neu_pct}% NEUTRAL · {neg_pct}% NEGATIVE
    &nbsp;&nbsp;///&nbsp;&nbsp;
    GENERATED: {today} · {now_time}
    &nbsp;&nbsp;///&nbsp;&nbsp;
    SOURCE: TECHCRUNCH AI
    &nbsp;&nbsp;///&nbsp;&nbsp;
    POWERED BY GROQ · LLAMA 3.3
    &nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;
    TOPIC: {topic.upper()}
    &nbsp;&nbsp;///&nbsp;&nbsp;
    ARTICLES ANALYZED: {total_articles}
    &nbsp;&nbsp;///&nbsp;&nbsp;
    SENTIMENT: {pos_pct}% POSITIVE · {neu_pct}% NEUTRAL · {neg_pct}% NEGATIVE
    &nbsp;&nbsp;///&nbsp;&nbsp;
    GENERATED: {today} · {now_time}
  </span>
</div>

<!-- HEADER -->
<div class="header">
    <div class="header-grid">
        <div>
            <div class="header-label">// Intelligence Report · {today}</div>
            <h1>AI News<span>Intelligence</span></h1>
            <div class="topic-chip">▸ Topic: {topic}</div>
        </div>
        <div class="header-meta">
            <div><span class="live-dot"></span>LIVE DATA</div>
            <div>SOURCE — TechCrunch</div>
            <div>{total_articles} ARTICLES</div>
            <div>{sources} SOURCE{'' if sources == 1 else 'S'}</div>
            <div>{today}</div>
        </div>
    </div>
</div>

<div class="container">

<!-- 01 KEY METRICS -->
<div class="section">
    <div class="section-header">
        <span class="section-num">// 01</span>
        <span class="section-title">Key Metrics</span>
    </div>

    <div class="metrics-grid">
        <div class="metric-card">
            <div class="metric-value">{total_articles}</div>
            <div class="metric-label">Articles Analyzed</div>
        </div>
        <div class="metric-card">
            <div class="metric-value">{sources}</div>
            <div class="metric-label">Unique Sources</div>
        </div>
        <div class="metric-card">
            <div class="metric-value">{len(categories)}</div>
            <div class="metric-label">Categories Found</div>
        </div>
        <div class="metric-card">
            <div class="metric-value">3</div>
            <div class="metric-label">AI API Calls Made</div>
        </div>
    </div>

    <div class="sentiment-grid">
        <div class="sent-card positive">
            <div class="sent-pct">{pos_pct}%</div>
            <div class="sent-info">
                <div class="sent-name">Positive</div>
                <div class="sent-count">{pos} articles</div>
            </div>
            <div class="sent-bar-wrap"><div class="sent-bar"></div></div>
        </div>
        <div class="sent-card neutral">
            <div class="sent-pct">{neu_pct}%</div>
            <div class="sent-info">
                <div class="sent-name">Neutral</div>
                <div class="sent-count">{neu} articles</div>
            </div>
            <div class="sent-bar-wrap"><div class="sent-bar"></div></div>
        </div>
        <div class="sent-card negative">
            <div class="sent-pct">{neg_pct}%</div>
            <div class="sent-info">
                <div class="sent-name">Negative</div>
                <div class="sent-count">{neg} articles</div>
            </div>
            <div class="sent-bar-wrap"><div class="sent-bar"></div></div>
        </div>
    </div>
</div>

<!-- 02 EXECUTIVE SUMMARY -->
<div class="section">
    <div class="section-header">
        <span class="section-num">// 02</span>
        <span class="section-title">Executive Summary</span>
    </div>
    <div class="exec-block">
        <p class="exec-para">{exec_html}</p>
    </div>
</div>

<!-- 03 SENTIMENT DISTRIBUTION -->
<div class="section">
    <div class="section-header">
        <span class="section-num">// 03</span>
        <span class="section-title">Sentiment Distribution</span>
    </div>
    <div class="chart-wrap">{img_tag("sentiment", "Sentiment Distribution")}</div>
</div>

<!-- 04 KEYWORD FREQUENCY -->
<div class="section">
    <div class="section-header">
        <span class="section-num">// 04</span>
        <span class="section-title">Keyword Frequency</span>
    </div>
    <div class="chart-wrap">{img_tag("keywords", "Keyword Frequency")}</div>
</div>

<!-- 05 PUBLICATION TIMELINE -->
<div class="section">
    <div class="section-header">
        <span class="section-num">// 05</span>
        <span class="section-title">Publication Timeline</span>
    </div>
    <div class="chart-wrap">{img_tag("timeline", "Publication Timeline")}</div>
</div>

<!-- 06 CATEGORY BREAKDOWN -->
<div class="section">
    <div class="section-header">
        <span class="section-num">// 06</span>
        <span class="section-title">Category Breakdown</span>
    </div>
    <div class="chart-duo">
        <div class="chart-wrap">{img_tag("categories", "Category Distribution")}</div>
        <div class="chart-wrap" style="padding: 24px;">
            <table class="cat-table">
                <thead><tr><th>Category</th><th>Count</th><th>Share</th></tr></thead>
                <tbody>{cat_rows}</tbody>
            </table>
        </div>
    </div>
</div>

<!-- 07 TOP 5 AI SUMMARIES -->
<div class="section">
    <div class="section-header">
        <span class="section-num">// 07</span>
        <span class="section-title">Top AI-Summarized Articles</span>
    </div>
    <div class="articles-list">
        {article_cards}
    </div>
</div>

<!-- 08 WORD CLOUD -->
{"<div class='section'><div class='section-header'><span class='section-num'>// 08</span><span class='section-title'>Word Cloud</span></div><div class='chart-wrap'>" + img_tag("wordcloud", "Word Cloud") + "</div></div>" if visual_paths.get("wordcloud") and Path(visual_paths.get("wordcloud","")).exists() else ""}

<!-- 09 INSIGHTS -->
<div class="section">
    <div class="section-header">
        <span class="section-num">// 09</span>
        <span class="section-title">Insights &amp; Recommendations</span>
    </div>
    <div class="insights-block">{insights_html}</div>
</div>

</div><!-- /container -->

<div class="divider"></div>

<!-- FOOTER -->
<div class="footer">
    <div class="footer-brand">AI INTELLIGENCE</div>
    <div class="footer-meta">
        <div>Generated {today} · {now_time}</div>
        <div>Powered by Groq · Llama 3.3 · TechCrunch</div>
        <div>{total_articles} articles · {sources} source</div>
    </div>
</div>

</body>
</html>"""

    return html


def generate_report(
    df, executive_summary, insights, visual_paths, topic="Artificial Intelligence"
):
    """Save the styled HTML report to disk."""
    REPORT_PATH.parent.mkdir(parents=True, exist_ok=True)
    html = build_html_report(df, executive_summary, insights, visual_paths, topic)
    with open(REPORT_PATH, "w", encoding="utf-8") as f:
        f.write(html)
    logger.info(f"Report saved to {REPORT_PATH}")
    print(f"Report saved -> {REPORT_PATH}")
    return str(REPORT_PATH)
