#!/usr/bin/env python3
"""
Query Specific News Topics
Search and retrieve articles on particular subjects
"""

import asyncio
import json
import re
from datetime import datetime, timedelta
from typing import List, Dict, Optional
from rich.console import Console
from rich.table import Table
from rich.panel import Panel
from rich import box
from dataclasses import dataclass

console = Console()


@dataclass
class NewsQuery:
    """News query parameters"""
    keywords: List[str]
    sources: Optional[List[str]] = None
    date_range: str = "24h"  # 1h, 24h, 7d, 30d
    bias_range: Optional[tuple] = None  # (-2.0, 2.0)
    sentiment: Optional[str] = None  # "positive", "negative", "neutral"
    min_relevance: float = 0.3


class NewsQuerier:
    """Query news articles by topic, ticker, or theme"""
    
    def __init__(self):
        self.articles_cache = []
        self.last_fetch = None
        
    async def fetch_from_sources(self, max_per_source: int = 10):
        """Fetch fresh articles from all enabled sources"""
        from src.sources.base import fetch_all_sources
        from src.nlp.sentiment_analyzer import SentimentAnalyzer
        from src.nlp.theme_classifier import ThemeClassifier
        from src.nlp.entity_extractor import EntityExtractor
        from src.nlp.biasometer import ArticleBiasometer
        from src.config import SOURCE_CONFIGS
        
        console.print("[dim]Fetching fresh articles...[/dim]")
        
        # Fetch from all sources
        results = await fetch_all_sources(max_per_source=max_per_source)
        
        # Process articles with NLP
        nlp = {
            "sentiment": SentimentAnalyzer(),
            "themes": ThemeClassifier(),
            "entities": EntityExtractor(),
            "biasometer": ArticleBiasometer()
        }
        
        processed = []
        for source_key, articles in results.items():
            source_config = SOURCE_CONFIGS.get(source_key, {})
            source_bias = source_config.get("bias_score", 0)
            source_category = source_config.get("category", "unknown")
            
            for article in articles:
                text = f"{article.title} {getattr(article, 'content', '')}"
                
                # NLP analysis
                sentiment = nlp["sentiment"].combined_sentiment(text)
                themes = nlp["themes"].classify(text)
                entities = nlp["entities"].analyze_article({
                    "title": article.title,
                    "content": getattr(article, 'content', '')
                })
                bias_analysis = nlp["biasometer"].analyze(text, source_bias)
                
                processed.append({
                    "title": article.title,
                    "source": article.source,
                    "source_key": source_key,
                    "source_category": source_category,
                    "published": getattr(article, 'published', None),
                    "url": getattr(article, 'url', None),
                    "sentiment_score": sentiment["score"],
                    "sentiment_label": sentiment["label"],
                    "primary_theme": themes["primary_theme"],
                    "themes": themes["all_themes"],
                    "tickers": entities.get("tickers", []),
                    "companies": entities.get("companies", []),
                    "people": entities.get("people", []),
                    "article_bias_score": bias_analysis["article_bias_score"],
                    "bias_label": bias_analysis["bias_label"],
                    "relevance_score": 0.5,  # Will be calculated per query
                    "text": text
                })
        
        self.articles_cache = processed
        self.last_fetch = datetime.now()
        
        console.print(f"[dim]✓ Fetched and processed {len(processed)} articles[/dim]")
        return processed
    
    def get_cache_age(self) -> int:
        """Get cache age in minutes"""
        if not self.last_fetch:
            return 999
        return int((datetime.now() - self.last_fetch).total_seconds() / 60)
    
    async def query_by_keywords(self, keywords: List[str], use_cache: bool = True) -> List[Dict]:
        """
        Query articles by keywords
        
        Args:
            keywords: List of keywords to search for
            use_cache: If True, use cached articles if available
        
        Returns:
            List of matching articles ranked by relevance
        """
        # Use cache or fetch fresh
        if not use_cache or not self.articles_cache or self.get_cache_age() > 30:
            await self.fetch_from_sources()
        
        # Search for matches
        matching = []
        keyword_patterns = [re.compile(r'\b' + re.escape(kw.lower()) + r'\b') for kw in keywords]
        
        for article in self.articles_cache:
            text = article.get("text", "")
            title = article.get("title", "")
            
            # Calculate relevance score
            relevance = 0
            match_count = 0
            
            for pattern in keyword_patterns:
                title_matches = len(pattern.findall(title.lower()))
                text_matches = len(pattern.findall(text.lower()))
                
                # Title matches worth more
                relevance += title_matches * 3 + text_matches
                if title_matches > 0 or text_matches > 0:
                    match_count += 1
            
            # Normalize relevance
            if match_count > 0:
                relevance = relevance / (len(keywords) * 10)  # Normalize to ~0-1
                relevance = min(relevance, 1.0)
                
                article["relevance_score"] = relevance
                article["matched_keywords"] = sum(1 for p in keyword_patterns 
                                                   if p.search(text.lower()) or p.search(title.lower()))
                
                matching.append(article)
        
        # Sort by relevance (descending)
        matching.sort(key=lambda x: x["relevance_score"], reverse=True)
        
        return matching
    
    async def query_by_ticker(self, ticker: str, use_cache: bool = True) -> List[Dict]:
        """
        Query articles mentioning a specific stock ticker
        
        Example: "AAPL", "TSLA", "BTC"
        """
        if not use_cache or not self.articles_cache or self.get_cache_age() > 30:
            await self.fetch_from_sources()
        
        matching = []
        
        for article in self.articles_cache:
            tickers = article.get("tickers", [])
            if ticker.upper() in [t.upper() for t in tickers]:
                article["relevance_score"] = 0.9  # High relevance for exact ticker match
                matching.append(article)
            else:
                # Check if ticker mentioned in text
                pattern = re.compile(r'\$?' + re.escape(ticker.upper()) + r'\b')
                if pattern.search(article.get("text", "")):
                    article["relevance_score"] = 0.7
                    matching.append(article)
        
        matching.sort(key=lambda x: x["relevance_score"], reverse=True)
        return matching
    
    async def query_by_theme(self, theme: str, use_cache: bool = True) -> List[Dict]:
        """
        Query articles by theme
        
        Themes: earnings, merger_acquisition, crypto, ai, macro, regulation,
                trade_war, geopolitics, energy, iran_war, vatican, oil_gas, etc.
        """
        if not use_cache or not self.articles_cache or self.get_cache_age() > 30:
            await self.fetch_from_sources()
        
        matching = []
        
        for article in self.articles_cache:
            primary = article.get("primary_theme", "")
            all_themes = article.get("themes", [])
            
            if primary == theme or theme in all_themes:
                article["relevance_score"] = 0.85
                matching.append(article)
        
        matching.sort(key=lambda x: x["relevance_score"], reverse=True)
        return matching
    
    async def query_by_bias_range(self, min_bias: float, max_bias: float, use_cache: bool = True) -> List[Dict]:
        """
        Query articles within a specific bias range
        
        Bias range: -2.0 (Far Left) to +2.0 (Far Right)
        
        Examples:
            Center: (-0.3, +0.3)
            Right-leaning: (+0.5, +1.5)
            Left-leaning: (-1.5, -0.5)
        """
        if not use_cache or not self.articles_cache or self.get_cache_age() > 30:
            await self.fetch_from_sources()
        
        matching = []
        
        for article in self.articles_cache:
            bias = article.get("article_bias_score", 0)
            if min_bias <= bias <= max_bias:
                # Center articles get higher relevance
                relevance = 1.0 - abs(bias) * 0.3  # Center = higher relevance
                article["relevance_score"] = relevance
                matching.append(article)
        
        matching.sort(key=lambda x: x["relevance_score"], reverse=True)
        return matching
    
    async def query_by_category(self, category: str, use_cache: bool = True) -> List[Dict]:
        """
        Query articles by source category
        
        Categories: stem, politics, war, religion, middle_east, 
                    commodities, metals, press_release, mainstream
        """
        if not use_cache or not self.articles_cache or self.get_cache_age() > 30:
            await self.fetch_from_sources()
        
        matching = [
            article for article in self.articles_cache
            if article.get("source_category") == category
        ]
        
        return matching
    
    async def advanced_query(self, query: NewsQuery) -> List[Dict]:
        """
        Advanced query with multiple filters
        """
        # Start with keyword search
        results = await self.query_by_keywords(query.keywords, use_cache=False)
        
        # Filter by source
        if query.sources:
            results = [r for r in results if r.get("source") in query.sources]
        
        # Filter by bias
        if query.bias_range:
            min_b, max_b = query.bias_range
            results = [
                r for r in results 
                if min_b <= r.get("article_bias_score", 0) <= max_b
            ]
        
        # Filter by sentiment
        if query.sentiment:
            results = [
                r for r in results 
                if r.get("sentiment_label") == query.sentiment
            ]
        
        # Filter by relevance
        results = [r for r in results if r.get("relevance_score", 0) >= query.min_relevance]
        
        # Sort
        results.sort(key=lambda x: x.get("relevance_score", 0), reverse=True)
        
        return results


def display_results(results: List[Dict], title: str = "Search Results", max_results: int = 20):
    """Display search results in a formatted table"""
    
    if not results:
        console.print(f"\n[bold yellow]⚠ No results found for:[/bold yellow] {title}")
        return
    
    console.print(f"\n[bold]📰 {title}[/bold]")
    console.print(f"[dim]Found {len(results)} articles\n")
    
    table = Table(box=box.ROUNDED, show_header=True, header_style="bold cyan")
    table.add_column("#", style="dim", width=3)
    table.add_column("Relevance", justify="center", width=8)
    table.add_column("Source", width=20)
    table.add_column("Bias", justify="center", width=6)
    table.add_column("Sent", width=6)
    table.add_column("Title", width=50)
    
    for i, article in enumerate(results[:max_results], 1):
        relevance = article.get("relevance_score", 0)
        source = article.get("source", "Unknown")[:18]
        bias = article.get("article_bias_score", 0)
        sentiment = article.get("sentiment_label", "-")[:4]
        title_text = article.get("title", "")[:47]
        
        # Color code relevance
        if relevance > 0.7:
            rel_color = "green"
        elif relevance > 0.4:
            rel_color = "yellow"
        else:
            rel_color = "dim"
        
        # Color code bias
        if bias > 0.5:
            bias_color = "red"
            bias_symbol = "R"
        elif bias < -0.5:
            bias_color = "blue"
            bias_symbol = "L"
        else:
            bias_color = "white"
            bias_symbol = "C"
        
        table.add_row(
            str(i),
            f"[{rel_color}]{relevance:.2f}[/{rel_color}]",
            source,
            f"[{bias_color}]{bias_symbol}[/{bias_color}]",
            sentiment,
            title_text
        )
    
    console.print(table)


def save_results(results: List[Dict], filename: str = None):
    """Save results to JSON file"""
    if not filename:
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"news_query_{timestamp}.json"
    
    # Remove text content to save space
    results_clean = [
        {k: v for k, v in r.items() if k != "text"}
        for r in results
    ]
    
    with open(filename, "w") as f:
        json.dump({
            "timestamp": datetime.now().isoformat(),
            "count": len(results),
            "results": results_clean
        }, f, indent=2)
    
    console.print(f"\n[bold green]✓ Saved to:[/bold green] {filename}")


async def main():
    querier = NewsQuerier()
    
    console.print("\n[bold cyan]🔍 NEWS QUERY SYSTEM[/bold cyan]")
    console.print("=" * 70)
    console.print("\nChoose query type:")
    console.print("  1. Keywords (e.g., 'Iran war', 'AI technology')")
    console.print("  2. Ticker (e.g., 'AAPL', 'TSLA', 'BTC')")
    console.print("  3. Theme (e.g., 'earnings', 'crypto', 'geopolitics')")
    console.print("  4. Bias range (e.g., center, left, right)")
    console.print("  5. Category (e.g., 'middle_east', 'stem', 'war')")
    console.print("  6. Advanced (keywords + filters)")
    
    choice = console.input("\n[bold]Enter choice (1-6): [/bold]").strip()
    
    if choice == "1":
        query_str = console.input("Enter keywords (comma-separated): ").strip()
        keywords = [k.strip() for k in query_str.split(",")]
        results = await querier.query_by_keywords(keywords)
        display_results(results, f"Keyword Search: {', '.join(keywords)}")
        save_results(results, "query_keywords.json")
        
    elif choice == "2":
        ticker = console.input("Enter stock/crypto ticker: ").strip().upper()
        results = await querier.query_by_ticker(ticker)
        display_results(results, f"Ticker: {ticker}")
        save_results(results, f"query_{ticker}.json")
        
    elif choice == "3":
        console.print("\nAvailable themes:")
        console.print("  earnings, merger_acquisition, crypto, ai, macro, regulation,")
        console.print("  trade_war, geopolitics, energy, iran_war, oil_gas, gold_metals,")
        console.print("  stem_science, politics")
        theme = console.input("Enter theme: ").strip()
        results = await querier.query_by_theme(theme)
        display_results(results, f"Theme: {theme}")
        save_results(results, f"query_theme_{theme}.json")
        
    elif choice == "4":
        console.print("\nBias range examples:")
        console.print("  • Center:    -0.3 to +0.3")
        console.print("  • Left:      -1.5 to -0.5")
        console.print("  • Right:     +0.5 to +1.5")
        console.print("  • Far Left:  -1.8 to -1.2")
        console.print("  • Far Right: +1.2 to +1.8")
        min_bias = float(console.input("Min bias: "))
        max_bias = float(console.input("Max bias: "))
        results = await querier.query_by_bias_range(min_bias, max_bias)
        display_results(results, f"Bias Range: {min_bias} to {max_bias}")
        save_results(results, f"query_bias_{min_bias}_{max_bias}.json")
        
    elif choice == "5":
        console.print("\nAvailable categories:")
        console.print("  stem, politics, war, middle_east, religion,")
        console.print("  commodities, metals, press_release, mainstream")
        category = console.input("Enter category: ").strip()
        results = await querier.query_by_category(category)
        display_results(results, f"Category: {category}")
        save_results(results, f"query_category_{category}.json")
        
    elif choice == "6":
        query_str = console.input("Enter keywords (comma-separated): ").strip()
        keywords = [k.strip() for k in query_str.split(",")]
        
        console.print("\n[dim]Leave blank to skip filter:[/dim]")
        min_bias = console.input("Min bias (e.g., -1.0, Enter to skip): ")
        max_bias = console.input("Max bias (e.g., 1.0, Enter to skip): ")
        sentiment = console.input("Sentiment filter (positive/negative/neutral, Enter to skip): ").strip()
        
        query = NewsQuery(
            keywords=keywords,
            bias_range=(float(min_bias), float(max_bias)) if min_bias and max_bias else None,
            sentiment=sentiment if sentiment else None,
            min_relevance=0.3
        )
        
        results = await querier.advanced_query(query)
        display_results(results, f"Advanced Search: {', '.join(keywords)}")
        save_results(results, "query_advanced.json")
    
    else:
        console.print("[bold red]Invalid choice[/bold red]")
        return
    
    console.print("\n" + "=" * 70)
    console.print("[bold green]✅ QUERY COMPLETE[/bold green]")


if __name__ == "__main__":
    asyncio.run(main())
