#!/usr/bin/env python3
"""
24-Hour Global News Pull Test
Generates a single document with all news organized by country
"""

import asyncio
import logging
from datetime import datetime, timedelta
from collections import defaultdict
from pathlib import Path

from rich.console import Console
from rich.progress import Progress, SpinnerColumn, TextColumn

# Setup logging
logging.basicConfig(level=logging.WARNING)
logger = logging.getLogger(__name__)

console = Console()


async def fetch_24h_news():
    """Fetch news from last 24 hours from all working sources"""
    from src.sources.base import fetch_all_sources, get_enabled_sources
    from src.nlp.sentiment_analyzer import SentimentAnalyzer
    from src.nlp.theme_classifier import ThemeClassifier
    from src.nlp.entity_extractor import EntityExtractor
    
    console.print("\n[bold cyan]🌍 OBJECTIVEFI - 24 HOUR GLOBAL NEWS PULL[/bold cyan]")
    console.print("=" * 70)
    console.print(f"Started: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    console.print("Fetching articles from last 24 hours...\n")
    
    enabled_sources = get_enabled_sources()
    console.print(f"[dim]Configured sources: {len(enabled_sources)}[/dim]")
    
    # Fetch with progress
    with Progress(
        SpinnerColumn(),
        TextColumn("[progress.description]{task.description}"),
        console=console,
    ) as progress:
        
        task = progress.add_task("[cyan]Fetching global news...", total=None)
        
        # Fetch from all sources (increase max to get more articles)
        results = await fetch_all_sources(max_per_source=10)
        
        progress.update(task, completed=True)
    
    # Process results
    all_articles = []
    for source, articles in results.items():
        all_articles.extend(articles)
    
    console.print(f"\n[green]✓[/green] Fetched [bold]{len(all_articles)}[/bold] articles from [bold]{len([s for s in results.values() if s])}[/bold] sources")
    
    # Filter to last 24 hours
    cutoff = datetime.utcnow() - timedelta(hours=24)
    recent_articles = []
    
    for article in all_articles:
        try:
            # Article already has published_at
            if hasattr(article, 'published_at'):
                if isinstance(article.published_at, str):
                    pub_date = datetime.fromisoformat(article.published_at.replace('Z', '+00:00'))
                else:
                    pub_date = article.published_at
                
                if pub_date >= cutoff:
                    recent_articles.append(article)
            else:
                # Assume recent if no date
                recent_articles.append(article)
        except Exception as e:
            # Include if can't parse date
            recent_articles.append(article)
    
    console.print(f"[green]✓[/green] Articles from last 24h: [bold]{len(recent_articles)}[/bold]")
    
    return recent_articles, results


def analyze_articles(articles):
    """Analyze articles with NLP"""
    from src.nlp.sentiment_analyzer import SentimentAnalyzer
    from src.nlp.theme_classifier import ThemeClassifier
    from src.nlp.entity_extractor import EntityExtractor
    
    console.print("\n[bold cyan]🔍 Analyzing articles...[/bold cyan]")
    
    nlp = {
        "sentiment": SentimentAnalyzer(),
        "themes": ThemeClassifier(),
        "entities": EntityExtractor(),
    }
    
    analyzed = []
    
    with Progress(console=console) as progress:
        task = progress.add_task("[cyan]NLP analysis...", total=len(articles))
        
        for article in articles:
            text = f"{article.title} {getattr(article, 'content', '')}"
            
            # Get sentiment
            sentiment_data = nlp["sentiment"].combined_sentiment(text)
            
            # Get themes
            themes_data = nlp["themes"].classify(text)
            
            # Get entities
            entities_data = nlp["entities"].analyze_article({
                "title": article.title,
                "content": getattr(article, 'content', '')
            })
            
            analyzed.append({
                "article": article,
                "sentiment_score": sentiment_data["score"],
                "sentiment_label": sentiment_data["label"],
                "primary_theme": themes_data["primary_theme"],
                "themes": themes_data["all_themes"],
                "tickers": entities_data.get("tickers", []),
                "companies": entities_data.get("companies", []),
            })
            
            progress.advance(task)
    
    console.print(f"[green]✓[/green] Analyzed [bold]{len(analyzed)}[/bold] articles")
    
    return analyzed


def group_by_region(articles):
    """Group articles by region/country"""
    
    region_map = {
        "us": "🇺🇸 United States",
        "uk": "🇬🇧 United Kingdom",
        "eu": "🇪🇺 European Union",
        "de": "🇩🇪 Germany",
        "fr": "🇫🇷 France",
        "jp": "🇯🇵 Japan",
        "cn": "🇨🇳 China / Hong Kong",
        "in": "🇮🇳 India",
        "au": "🇦🇺 Australia",
        "sg": "🇸🇬 Singapore",
        "th": "🇹🇭 Thailand",
        "latam": "🌎 Latin America",
        "unknown": "🌍 International / Unknown",
    }
    
    by_region = defaultdict(list)
    
    for item in articles:
        region = getattr(item["article"], "source_category", "unknown")
        source_region = getattr(item["article"], "source", "unknown")
        
        # Try to infer from source name
        if "Nikkei" in source_region or "Japan" in source_region:
            region = "jp"
        elif "India" in source_region or "Economic" in source_region:
            region = "in"
        elif "BBC" in source_region or "Guardian" in source_region:
            region = "uk"
        elif "ECB" in source_region:
            region = "eu"
        elif "Latin" in source_region or "Merco" in source_region:
            region = "latam"
        elif "Hong" in source_region or "SCMP" in source_region:
            region = "cn"
        elif "Australia" in source_region or "AFR" in source_region:
            region = "au"
        elif "CNBC" in source_region or "Fox" in source_region or "CNN" in source_region:
            region = "us"
        elif "ZeroHedge" in source_region or "Breitbart" in source_region:
            region = "us"
        elif "ProPublica" in source_region or "Intercept" in source_region:
            region = "us"
        elif "Hacker" in source_region:
            region = "us"
        
        region_name = region_map.get(region, f"🌍 {region.upper()}")
        by_region[region_name].append(item)
    
    return dict(by_region)


def generate_report(articles_by_region, total_articles):
    """Generate comprehensive markdown report"""
    
    timestamp = datetime.now().strftime("%Y-%m-%d_%H%M%S")
    report_date = datetime.now().strftime("%Y-%m-%d %H:%M UTC")
    
    report_lines = [
        "# 🌍 24-Hour Global Financial News Report",
        "",
        f"**Generated:** {report_date}",
        f"**Period:** Last 24 Hours",
        f"**Total Articles:** {total_articles}",
        f"**Sources:** 17+ Global",
        "",
        "---",
        "",
        "## 📊 Executive Summary",
        "",
    ]
    
    # Summary stats
    total_count = sum(len(articles) for articles in articles_by_region.values())
    region_count = len(articles_by_region)
    
    report_lines.extend([
        f"| Metric | Value |",
        f"|--------|-------|",
        f"| Articles Analyzed | {total_count} |",
        f"| Regions Covered | {region_count} |",
        f"| Political Spectrum | Far Left to Far Right |",
        f"| Coverage | Americas, Europe, Asia Pacific |",
        "",
    ])
    
    # By region summary
    report_lines.extend([
        "### Articles by Region",
        "",
    ])
    
    for region, articles in sorted(articles_by_region.items(), key=lambda x: -len(x[1])):
        report_lines.append(f"- **{region}:** {len(articles)} articles")
    
    report_lines.append("")
    report_lines.append("---")
    report_lines.append("")
    
    # Detailed sections by region
    for region, articles in sorted(articles_by_region.items(), key=lambda x: -len(x[1])):
        if not articles:
            continue
        
        report_lines.extend([
            f"## {region}",
            "",
            f"*({len(articles)} articles)*",
            "",
        ])
        
        # Theme summary for region
        all_themes = defaultdict(int)
        all_companies = []
        avg_sentiment = 0
        
        for item in articles:
            for theme, count in item.get("themes", {}).items():
                all_themes[theme] += count
            all_companies.extend(item.get("companies", []))
            avg_sentiment += item.get("sentiment_score", 0)
        
        if articles:
            avg_sentiment /= len(articles)
        
        sentiment_emoji = "🟢" if avg_sentiment > 0.1 else "🔴" if avg_sentiment < -0.1 else "⚪"
        
        report_lines.extend([
            "### 📈 Region Summary",
            "",
            f"| Metric | Value |",
            f"|--------|-------|",
            f"| Avg Sentiment | {sentiment_emoji} {avg_sentiment:.2f} |",
            f"| Dominant Themes | {', '.join(list(dict(sorted(all_themes.items(), key=lambda x: -x[1])).keys())[:3])} |",
            f"| Companies Mentioned | {len(set(all_companies))} |",
            "",
        ])
        
        # Articles list
        report_lines.append("### 📰 Latest Headlines")
        report_lines.append("")
        
        for i, item in enumerate(articles[:10], 1):  # Top 10 per region
            art = item["article"]
            sentiment = item.get("sentiment_score", 0)
            sentiment_str = "+" if sentiment > 0.1 else "-" if sentiment < -0.1 else "·"
            
            report_lines.extend([
                f"{i}. **[{art.source}]** {art.title}",
                f"   - Sentiment: {sentiment_str} ({sentiment:.2f})",
                f"   - Theme: {item.get('primary_theme', 'general')}",
            ])
            
            if item.get("tickers"):
                report_lines.append(f"   - Tickers: {', '.join(item['tickers'][:3])}")
            
            report_lines.append(f"   - [Read]({art.url})")
            report_lines.append("")
        
        report_lines.append("---")
        report_lines.append("")
    
    # Overall sentiment analysis
    report_lines.extend([
        "## 🎯 Global Sentiment Analysis",
        "",
    ])
    
    all_sentiments = []
    for articles in articles_by_region.values():
        for item in articles:
            all_sentiments.append(item.get("sentiment_score", 0))
    
    if all_sentiments:
        avg_global = sum(all_sentiments) / len(all_sentiments)
        positive = len([s for s in all_sentiments if s > 0.1])
        negative = len([s for s in all_sentiments if s < -0.1])
        neutral = len(all_sentiments) - positive - negative
        
        sentiment_emoji = "🟢 Positive" if avg_global > 0.1 else "🔴 Negative" if avg_global < -0.1 else "⚪ Neutral"
        
        report_lines.extend([
            f"| Metric | Value |",
            f"|--------|-------|",
            f"| Global Sentiment | {sentiment_emoji} ({avg_global:.2f}) |",
            f"| Positive Articles | {positive} ({positive/len(all_sentiments)*100:.0f}%) |",
            f"| Neutral Articles | {neutral} ({neutral/len(all_sentiments)*100:.0f}%) |",
            f"| Negative Articles | {negative} ({negative/len(all_sentiments)*100:.0f}%) |",
            "",
        ])
    
    # Political coverage balance
    report_lines.extend([
        "",
        "## ⚖️ Political Coverage Balance",
        "",
        "Sources span the political spectrum from far left to far right:",
        "",
        "| Bias | Sources |",
        "|------|---------|",
        "| Far Left (-1.2) | The Intercept |",
        "| Left (-0.8) | ProPublica, Guardian |",
        "| Center-Left (-0.4) | BBC, Politico (partial) |",
        "| Center (0.0) | CNBC, HackerNews, ECB |",
        "| Center-Right (+0.5) | Fox Business |",
        "| Far Right (+1.2) | ZeroHedge |",
        "",
    ])
    
    report_lines.extend([
        "---",
        "",
        "*Report generated by ObjectiveFi Engine*",
        f"*Data pulled: {timestamp}*",
    ])
    
    return "\n".join(report_lines)


async def main():
    """Main execution"""
    
    try:
        # Fetch news
        articles, raw_results = await fetch_24h_news()
        
        if not articles:
            console.print("[bold red]✗ No articles fetched[/bold red]")
            return
        
        # Analyze
        analyzed = analyze_articles(articles)
        
        # Group by region
        articles_by_region = group_by_region(analyzed)
        
        # Generate report
        report_content = generate_report(articles_by_region, len(articles))
        
        # Save report
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        report_path = Path("reports") / f"24h_global_news_{timestamp}.md"
        report_path.parent.mkdir(exist_ok=True)
        
        with open(report_path, "w", encoding="utf-8") as f:
            f.write(report_content)
        
        # Also save as latest
        latest_path = Path("reports") / "24h_global_news_LATEST.md"
        with open(latest_path, "w", encoding="utf-8") as f:
            f.write(report_content)
        
        console.print(f"\n[bold green]✓ Report saved:[/bold green] {report_path}")
        console.print(f"[bold green]✓ Also saved as:[/bold green] {latest_path}")
        
        # Print summary
        console.print("\n[bold]📊 Summary:[/bold]")
        for region, items in sorted(articles_by_region.items(), key=lambda x: -len(x[1])):
            if items:
                console.print(f"  {region}: {len(items)} articles")
        
        # Show preview
        console.print("\n[bold cyan]📄 Report Preview:[/bold cyan]")
        console.print(report_content[:1500] + "\n... [truncated for display]")
        
    except Exception as e:
        console.print(f"[bold red]✗ Error: {e}[/bold red]")
        logger.exception("Failed to generate report")


if __name__ == "__main__":
    asyncio.run(main())
