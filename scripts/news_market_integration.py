#!/usr/bin/env python3
"""
Query News + Get Related Market Data
Shows how to find articles and check related ticker performance
"""

import asyncio
from datetime import datetime
from rich.console import Console
from rich.table import Table
from rich.panel import Panel
from rich import box

console = Console()


async def find_news_and_market_relationship():
    """Query specific news and get related market data"""
    from query_news import NewsQuerier
    from src.market_data.client_free import FreeMarketDataClient
    
    console.print("\n[bold cyan]🔍 NEWS + MARKET DATA INTEGRATION[/bold cyan]")
    console.print("Query news and see how related assets are performing")
    console.print("=" * 70)
    
    # Initialize clients
    news_querier = NewsQuerier()
    market_client = FreeMarketDataClient()
    
    async with market_client:
        # ═══════════════════════════════════════════════════════════════
        # EXAMPLE 1: Query by Keywords + Get Related Market Data
        # ═══════════════════════════════════════════════════════════════
        console.print("\n[bold yellow]Example 1: Keyword Query + Market Data[/bold yellow]")
        console.print("Searching for articles about Iran conflict...\n")
        
        articles = await news_querier.query_by_keywords(["Iran", "Israel", "war", "conflict"])
        
        if articles:
            console.print(f"[green]✓ Found {len(articles)} articles[/green]")
            
            # Display top 5 articles
            table = Table(box=box.ROUNDED, show_header=True, header_style="bold")
            table.add_column("Source", width=20)
            table.add_column("Sentiment", width=10)
            table.add_column("Bias", width=6)
            table.add_column("Title", width=40)
            
            for art in articles[:5]:
                table.add_row(
                    art["source"][:18],
                    art["sentiment_label"],
                    f"{art['article_bias_score']:+.1f}",
                    art["title"][:37]
                )
            console.print(table)
            
            # Get oil price (often moves on Middle East news)
            oil = await market_client.get_oil()
            gold = await market_client.get_gold()
            
            if oil or gold:
                console.print("\n[bold]Related Market Prices:[/bold]")
                if oil:
                    change_str = f"[{ 'green' if oil.change_percent_24h >= 0 else 'red' }]{oil.change_percent_24h:+.2f}%"
                    console.print(f"  🛢️ WTI Oil: ${oil.price:.2f} ({change_str})")
                if gold:
                    change_str = f"[{ 'green' if gold.change_percent_24h >= 0 else 'red' }]{gold.change_percent_24h:+.2f}%"
                    console.print(f"  🥇 Gold: ${gold.price:.2f} ({change_str})")
                console.print("\n  [dim]Gold and oil often move on Middle East geopolitical news[/dim]")
        
        # ═══════════════════════════════════════════════════════════════
        # EXAMPLE 2: Query by Ticker + Get Price Performance
        # ═══════════════════════════════════════════════════════════════
        console.print("\n" + "=" * 70)
        console.print("\n[bold yellow]Example 2: Ticker Query + Price Check[/bold yellow]")
        console.print("Searching for Tesla (TSLA) news...\n")
        
        tsla_articles = await news_querier.query_by_ticker("TSLA")
        
        # Get current Tesla price
        tsla = await market_client.get_stock("TSLA")
        
        if tsla:
            console.print(f"[bold]TSLA Current Price:[/bold] ${tsla.price:.2f}")
            change_color = "green" if tsla.change_percent_24h >= 0 else "red"
            console.print(f"[bold]24h Change:[/bold] [{change_color}]{tsla.change_percent_24h:+.2f}%[/{change_color}]")
            
            if tsla_articles:
                console.print(f"\n[green]✓ Found {len(tsla_articles)} TSLA articles[/green]")
                
                table = Table(box=box.ROUNDED, show_header=True)
                table.add_column("Source", width=18)
                table.add_column("Sentiment", width=10)
                table.add_column("Title", width=45)
                
                for art in tsla_articles[:5]:
                    table.add_row(
                        art["source"][:16],
                        art["sentiment_label"],
                        art["title"][:42]
                    )
                console.print(table)
                
                # Show correlation
                avg_sentiment = sum(a["sentiment_score"] for a in tsla_articles[:5]) / min(5, len(tsla_articles))
                console.print(f"\n[bold]Average Sentiment:[/bold] {avg_sentiment:+.2f}")
                console.print(f"[bold]Price Change:[/bold] {tsla.change_percent_24h:+.2f}%")
                
                # Check if sentiment matches price action
                if (avg_sentiment > 0 and tsla.change_percent_24h > 0) or (avg_sentiment < 0 and tsla.change_percent_24h < 0):
                    console.print("[green]✓ Sentiment matches price action![/green]")
                else:
                    console.print("[yellow]⚠ Sentiment diverges from price action[/yellow]")
        
        # ═══════════════════════════════════════════════════════════════
        # EXAMPLE 3: Query by Theme + Get Related Assets
        # ═══════════════════════════════════════════════════════════════
        console.print("\n" + "=" * 70)
        console.print("\n[bold yellow]Example 3: Theme Query + Related Assets[/bold yellow]")
        console.print("Searching for AI technology articles...\n")
        
        ai_articles = await news_querier.query_by_theme("ai")
        
        if ai_articles:
            console.print(f"[green]✓ Found {len(ai_articles)} AI articles[/green]")
            
            # Get AI/tech stocks
            ai_stocks = await market_client.get_stocks(["NVDA", "MSFT", "GOOGL", "META", "AMD"])
            
            table = Table(box=box.ROUNDED, show_header=True, title="AI Sector Performance")
            table.add_column("Ticker", style="bold")
            table.add_column("Price", justify="right")
            table.add_column("Change %", justify="right")
            
            for ticker, quote in sorted(ai_stocks.items(), 
                                        key=lambda x: x[1].change_percent_24h, reverse=True):
                change_color = "green" if quote.change_percent_24h >= 0 else "red"
                table.add_row(
                    ticker,
                    f"${quote.price:.2f}",
                    f"[{change_color}]{quote.change_percent_24h:+.2f}%[/{change_color}]"
                )
            
            console.print(table)
        
        # ═══════════════════════════════════════════════════════════════
        # EXAMPLE 4: Query Gold/Oil + Get Prices
        # ═══════════════════════════════════════════════════════════════
        console.print("\n" + "=" * 70)
        console.print("\n[bold yellow]Example 4: Commodity News + Prices[/bold yellow]")
        console.print("Searching for gold and oil news...\n")
        
        gold_articles = await news_querier.query_by_keywords(["gold", "precious metals"])
        oil_articles = await news_querier.query_by_keywords(["oil", "petroleum", "OPEC"])
        
        # Get commodity prices
        gold = await market_client.get_gold()
        silver = await market_client.get_silver()
        oil = await market_client.get_oil()
        
        # Create summary
        table = Table(box=box.ROUNDED, show_header=True, title="Commodities Overview")
        table.add_column("Commodity")
        table.add_column("Articles", justify="right")
        table.add_column("Price", justify="right")
        table.add_column("24h Change", justify="right")
        
        if gold:
            change_str = f"[{ 'green' if gold.change_percent_24h >= 0 else 'red' }]{gold.change_percent_24h:+.2f}%"
            table.add_row("🥇 Gold", str(len(gold_articles)), f"${gold.price:.2f}", change_str)
        
        if silver:
            change_str = f"[{ 'green' if silver.change_percent_24h >= 0 else 'red' }]{silver.change_percent_24h:+.2f}%"
            table.add_row("🥈 Silver", "-", f"${silver.price:.2f}", change_str)
        
        if oil:
            change_str = f"[{ 'green' if oil.change_percent_24h >= 0 else 'red' }]{oil.change_percent_24h:+.2f}%"
            table.add_row("🛢️ WTI Oil", str(len(oil_articles)), f"${oil.price:.2f}", change_str)
        
        console.print(table)


async def quick_ticker_lookup():
    """Quick command-line style ticker lookup"""
    from query_news import NewsQuerier
    from src.market_data.client_free import FreeMarketDataClient
    
    console.print("\n[bold cyan]⚡ QUICK TICKER LOOKUP[/bold cyan]")
    console.print("=" * 70)
    
    # Get ticker from user
    ticker = console.input("\nEnter ticker (e.g., AAPL, TSLA, BTC) or 'quit': ").strip().upper()
    
    if ticker == "QUIT":
        return
    
    querier = NewsQuerier()
    
    async with FreeMarketDataClient() as client:
        # Fetch in parallel
        news_task = querier.query_by_ticker(ticker)
        price_task = client.get_quote(ticker)
        
        articles = await news_task
        quote = await price_task
        
        # Display results
        console.print(f"\n[bold]📊 {ticker} Summary[/bold]")
        console.print("=" * 50)
        
        if quote:
            console.print(f"\n[bold]Price:[/bold] ${quote.price:,.2f}")
            change_color = "green" if quote.change_percent_24h >= 0 else "red"
            console.print(f"[bold]24h Change:[/bold] [{change_color}]{quote.change_percent_24h:+.2f}%[/{change_color}]")
            console.print(f"[bold]Data Source:[/bold] {quote.source}")
        else:
            console.print("[yellow]⚠ Price data unavailable[/yellow]")
        
        if articles:
            console.print(f"\n[bold]📰 Latest News ({len(articles)} articles):[/bold]")
            
            table = Table(box=box.SIMPLE)
            table.add_column("Source", width=18)
            table.add_column("Sent")
            table.add_column("Title")
            
            for art in articles[:8]:
                sentiment_color = "green" if art["sentiment_score"] > 0 else "red" if art["sentiment_score"] < 0 else "white"
                table.add_row(
                    art["source"][:16],
                    f"[{sentiment_color}]{art['sentiment_label'][:4]}[/{sentiment_color}]",
                    art["title"][:40]
                )
            
            console.print(table)
        else:
            console.print("[yellow]⚠ No recent news found[/yellow]")


async def main_menu():
    """Main menu"""
    console.print("\n[bold cyan]🎯 NEWS + MARKET DATA SYSTEM[/bold cyan]")
    console.print("=" * 70)
    
    console.print("\nWhat would you like to do?")
    console.print("  1. Full Market Summary (all assets)")
    console.print("  2. Query News (keywords, ticker, theme)")
    console.print("  3. News + Market Relationship Examples")
    console.print("  4. Quick Ticker Lookup")
    
    choice = console.input("\n[bold]Enter choice (1-4): [/bold]").strip()
    
    if choice == "1":
        # Import and run market summary
        import subprocess
        import sys
        subprocess.run([sys.executable, "pull_market_summary.py"])
        
    elif choice == "2":
        # Import and run news query
        import subprocess
        import sys
        subprocess.run([sys.executable, "query_news.py"])
        
    elif choice == "3":
        await find_news_and_market_relationship()
        
    elif choice == "4":
        await quick_ticker_lookup()
        
    else:
        console.print("[bold red]Invalid choice[/bold red]")


if __name__ == "__main__":
    # Check if running as main or imported
    import sys
    if len(sys.argv) > 1 and sys.argv[1] == "--quick":
        asyncio.run(quick_ticker_lookup())
    else:
        asyncio.run(main_menu())
