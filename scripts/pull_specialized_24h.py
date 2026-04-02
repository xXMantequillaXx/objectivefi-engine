#!/usr/bin/env python3
"""
24-Hour Specialized News Pull
Focused on: STEM, Politics, War, Vatican, Middle East, Commodities, Press Releases
"""

import asyncio
import logging
from datetime import datetime, timedelta
from collections import defaultdict
from pathlib import Path

from rich.console import Console
from rich.progress import Progress, SpinnerColumn, TextColumn
from rich.table import Table

logging.basicConfig(level=logging.WARNING)
logger = logging.getLogger(__name__)

console = Console()


async def fetch_specialized_news():
    """Fetch news from specialized categories"""
    from src.sources.base import fetch_all_sources, get_enabled_sources
    from src.nlp.sentiment_analyzer import SentimentAnalyzer
    from src.nlp.theme_classifier import ThemeClassifier
    from src.nlp.entity_extractor import EntityExtractor
    from src.nlp.biasometer import ArticleBiasometer
    
    console.print("\n[bold cyan]🔬 OBJECTIVEFI - SPECIALIZED 24H NEWS PULL[/bold cyan]")
    console.print("=" * 70)
    console.print("Categories: STEM | Politics | War | Vatican | Middle East | Commodities | Metals | Press Releases")
    console.print(f"Started: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
    
    enabled_sources = get_enabled_sources()
    
    # Count by specialized category
    categories = defaultdict(list)
    for key, config in enabled_sources.items():
        cat = config.get("category", "unknown")
        categories[cat].append(key)
    
    console.print("[bold]📊 Source Configuration:[/bold]")
    for cat in ["stem", "politics", "war", "religion", "middle_east", "commodities", "metals", "press_release"]:
        if categories[cat]:
            console.print(f"  {cat.upper():20} {len(categories[cat]):3d} sources")
    
    # Fetch
    with Progress(
        SpinnerColumn(),
        TextColumn("[progress.description]{task.description}"),
        console=console,
    ) as progress:
        task = progress.add_task("[cyan]Fetching specialized news...", total=None)
        results = await fetch_all_sources(max_per_source=5)
        progress.update(task, completed=True)
    
    # Process
    all_articles = []
    for source, articles in results.items():
        all_articles.extend(articles)
    
    console.print(f"\n[green]✓[/green] Fetched [bold]{len(all_articles)}[/bold] articles from [bold]{len([s for s in results.values() if s])}[/bold] sources")
    
    # Analyze with NLP including biasometer
    console.print("\n[bold cyan]🔍 Analyzing with NLP + Biasometer...[/bold cyan]")
    
    nlp = {
        "sentiment": SentimentAnalyzer(),
        "themes": ThemeClassifier(),
        "entities": EntityExtractor(),
        "biasometer": ArticleBiasometer(),
    }
    
    analyzed = []
    with Progress(console=console) as progress:
        task = progress.add_task("[cyan]Processing...", total=len(all_articles))
        
        for article in all_articles:
            text = f"{article.title} {getattr(article, 'content', '')}"
            source_bias = getattr(article, 'bias_score', 0)
            
            sentiment = nlp["sentiment"].combined_sentiment(text)
            themes = nlp["themes"].classify(text)
            entities = nlp["entities"].analyze_article({"title": article.title, "content": getattr(article, 'content', '')})
            bias_analysis = nlp["biasometer"].analyze(text, source_bias)
            
            analyzed.append({
                "article": article,
                "sentiment_score": sentiment["score"],
                "sentiment_label": sentiment["label"],
                "primary_theme": themes["primary_theme"],
                "themes": themes["all_themes"],
                "tickers": entities.get("tickers", []),
                "companies": entities.get("companies", []),
                "article_bias_score": bias_analysis["article_bias_score"],
                "bias_label": bias_analysis["bias_label"],
                "content_bias": bias_analysis["content_bias"],
                "emotional_score": bias_analysis["emotional_score"],
                "left_markers": bias_analysis["left_markers_found"],
                "right_markers": bias_analysis["right_markers_found"],
            })
            progress.advance(task)
    
    console.print(f"[green]✓[/green] Analyzed [bold]{len(analyzed)}[/bold] articles")
    
    return analyzed, categories


def group_by_specialized_category(articles):
    """Group by specialized category"""
    by_category = defaultdict(list)
    
    for item in articles:
        art = item["article"]
        # Get category from source config
        from src.config import SOURCE_CONFIGS
        source_key = None
        for key, config in SOURCE_CONFIGS.items():
            if config.get("name") == art.source:
                source_key = key
                break
        
        if source_key and source_key in SOURCE_CONFIGS:
            cat = SOURCE_CONFIGS[source_key].get("category", "unknown")
        else:
            cat = "general"
        
        by_category[cat].append(item)
    
    return dict(by_category)


def generate_specialized_report(articles_by_category, total_articles):
    """Generate markdown report"""
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    report_date = datetime.now().strftime("%Y-%m-%d %H:%M UTC")
    
    lines = [
        "# 🔬 24-Hour Specialized News Report",
        "",
        f"**Generated:** {report_date}",
        f"**Period:** Last 24 Hours",
        f"**Total Articles:** {total_articles}",
        f"**Focus:** STEM | Politics | War | Vatican | Middle East | Commodities | Metals | Press Releases",
        "",
        "---",
        "",
    ]
    
    # Summary by specialized category
    lines.extend([
        "## 📊 Coverage by Category",
        "",
    ])
    
    priority_cats = ["stem", "politics", "war", "religion", "middle_east", "commodities", "metals", "press_release", "mainstream"]
    
    for cat in priority_cats:
        if cat in articles_by_category and articles_by_category[cat]:
            count = len(articles_by_category[cat])
            emoji = {
                "stem": "🔬", "politics": "🏛️", "war": "⚔️", "religion": "⛪",
                "middle_east": "🕌", "commodities": "🛢️", "metals": "🥇",
                "press_release": "📰", "mainstream": "📊"
            }.get(cat, "📄")
            lines.append(f"- {emoji} **{cat.upper()}:** {count} articles")
    
    lines.append("")
    lines.append("---")
    lines.append("")
    
    # Bias analysis across specialized coverage
    all_bias_scores = [art["article_bias_score"] for arts in articles_by_category.values() for art in arts]
    if all_bias_scores:
        avg_bias = sum(all_bias_scores) / len(all_bias_scores)
        lines.extend([
            "## ⚖️ Political Spectrum Analysis",
            "",
            f"**Average Article Bias:** {avg_bias:+.2f}",
            "",
        ])
    
    # Detailed sections by category
    for cat in priority_cats:
        if cat not in articles_by_category or not articles_by_category[cat]:
            continue
        
        articles = articles_by_category[cat]
        emoji = {"stem": "🔬", "politics": "🏛️", "war": "⚔️", "religion": "⛪",
                 "middle_east": "🕌", "commodities": "🛢️", "metals": "🥇",
                 "press_release": "📰", "mainstream": "📊"}.get(cat, "📄")
        
        lines.extend([
            f"## {emoji} {cat.upper()}",
            "",
            f"*{len(articles)} articles*",
            "",
        ])
        
        # Top headlines
        lines.append("### Latest Headlines")
        lines.append("")
        
        for i, item in enumerate(articles[:8], 1):
            art = item["article"]
            bias_emoji = "🔴" if item["article_bias_score"] > 0.5 else "🔵" if item["article_bias_score"] < -0.5 else "⚪"
            lines.extend([
                f"{i}. **{art.source}** {bias_emoji}",
                f"   {art.title}",
                f"   - Theme: {item['primary_theme']} | Sentiment: {item['sentiment_score']:+.2f}",
            ])
            if item.get("tickers"):
                lines.append(f"   - Tickers: {', '.join(item['tickers'][:3])}")
            lines.append("")
        
        lines.append("---")
        lines.append("")
    
    lines.extend([
        "---",
        "",
        "*Report generated by ObjectiveFi Specialized Engine*",
        f"*Timestamp: {timestamp}*",
    ])
    
    return "\n".join(lines)


async def main():
    try:
        articles, categories = await fetch_specialized_news()
        
        if not articles:
            console.print("[bold red]✗ No articles fetched[/bold red]")
            return
        
        # Group by category
        articles_by_category = group_by_specialized_category(articles)
        
        # Generate report
        report_content = generate_specialized_report(articles_by_category, len(articles))
        
        # Save
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        report_path = Path("reports") / f"specialized_24h_{timestamp}.md"
        report_path.parent.mkdir(exist_ok=True)
        
        with open(report_path, "w", encoding="utf-8") as f:
            f.write(report_content)
        
        latest_path = Path("reports") / "specialized_24h_LATEST.md"
        with open(latest_path, "w", encoding="utf-8") as f:
            f.write(report_content)
        
        console.print(f"\n[bold green]✓ Report saved:[/bold green] {report_path}")
        console.print(f"[bold green]✓ Also saved as:[/bold green] {latest_path}")
        
        # Summary
        console.print("\n[bold]📊 Specialized Coverage Summary:[/bold]")
        for cat in ["stem", "politics", "war", "religion", "middle_east", "commodities", "metals", "press_release"]:
            if cat in articles_by_category:
                console.print(f"  {cat.upper():20} {len(articles_by_category[cat]):3d} articles")
        
        console.print("\n[green]✅ Specialized pull complete![/green]")
        
    except Exception as e:
        console.print(f"[bold red]✗ Error: {e}[/bold red]")
        logger.exception("Failed to run specialized pull")


if __name__ == "__main__":
    asyncio.run(main())
