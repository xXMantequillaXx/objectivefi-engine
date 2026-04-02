#!/usr/bin/env python3
"""
FREE Market Data Demo - NO API KEYS REQUIRED

This demo uses only free providers that require NO API KEYS:
- Yahoo Finance (stocks, commodities, indices)
- CoinGecko (crypto)
- Frankfurter API (forex)

100% FREE. NO registration. NO limits (within reason).
"""

import asyncio
from rich.console import Console
from rich.table import Table
from rich.panel import Panel

console = Console()


async def demo():
    console.print("\n[bold green]💰 FREE MARKET DATA DEMO[/bold green]")
    console.print("[dim]No API keys. No registration. 100% free.[/dim]")
    console.print("=" * 70)
    
    from src.market_data.client_free import FreeMarketDataClient
    
    async with FreeMarketDataClient() as client:
        console.print("\n[bold cyan]Fetching live prices...\n[/bold cyan]")
        
        # ════════════════════════════════════════════════════════════
        # 1. STOCKS (Yahoo Finance - FREE)
        # ════════════════════════════════════════════════════════════
        console.print("[yellow]1. STOCKS (Yahoo Finance - FREE)[/yellow]")
        stocks = await client.get_stocks(["AAPL", "MSFT", "GOOGL", "TSLA"])
        
        table = Table(show_header=True, header_style="bold green")
        table.add_column("Symbol")
        table.add_column("Price", justify="right")
        table.add_column("Change %", justify="right")
        
        for symbol, quote in stocks.items():
            color = "green" if quote.change_percent_24h >= 0 else "red"
            sign = "+" if quote.change_percent_24h >= 0 else ""
            table.add_row(
                symbol,
                f"${quote.price:,.2f}",
                f"[{color}]{sign}{quote.change_percent_24h:.2f}%[/{color}]"
            )
        console.print(table)
        
        # ════════════════════════════════════════════════════════════
        # 2. CRYPTO (CoinGecko - FREE)
        # ════════════════════════════════════════════════════════════
        console.print("\n[yellow]2. CRYPTO (CoinGecko - FREE)[/yellow]")
        crypto = await client.get_cryptos(["BTC", "ETH", "SOL"])
        
        table = Table(show_header=True, header_style="bold yellow")
        table.add_column("Coin")
        table.add_column("Price", justify="right")
        table.add_column("24h Change", justify="right")
        
        for symbol, quote in crypto.items():
            color = "green" if quote.change_percent_24h >= 0 else "red"
            sign = "+" if quote.change_percent_24h >= 0 else ""
            price_str = f"${quote.price:,.0f}" if quote.price > 100 else f"${quote.price:,.2f}"
            table.add_row(
                symbol,
                price_str,
                f"[{color}]{sign}{quote.change_percent_24h:.2f}%[/{color}]"
            )
        console.print(table)
        
        # ════════════════════════════════════════════════════════════
        # 3. COMMODITIES (Yahoo Finance - FREE)
        # ════════════════════════════════════════════════════════════
        console.print("\n[yellow]3. COMMODITIES (Yahoo Finance - FREE)[/yellow]")
        
        gold = await client.get_gold()
        silver = await client.get_silver()
        oil = await client.get_oil()
        
        table = Table(show_header=True, header_style="bold gold3")
        table.add_column("Commodity")
        table.add_column("Price", justify="right")
        table.add_column("Unit")
        
        if gold:
            table.add_row("Gold", f"${gold.price:,.2f}", "oz")
        if silver:
            table.add_row("Silver", f"${silver.price:,.2f}", "oz")
        if oil:
            table.add_row("WTI Oil", f"${oil.price:,.2f}", "barrel")
        
        console.print(table)
        
        # ════════════════════════════════════════════════════════════
        # 4. FOREX (Frankfurter API - FREE)
        # ════════════════════════════════════════════════════════════
        console.print("\n[yellow]4. FOREX (Frankfurter API - FREE, ECB official)[/yellow]")
        
        forex = await client.get_forex_batch("USD", ["EUR", "GBP", "JPY", "CHF"])
        
        table = Table(show_header=True, header_style="bold blue")
        table.add_column("Pair", style="dim")
        table.add_column("Rate", justify="right")
        
        for currency, rate in forex.items():
            table.add_row(f"USD/{currency}", f"{rate:.4f}")
        console.print(table)
        
        # ════════════════════════════════════════════════════════════
        # 5. INDICES (Yahoo Finance - FREE)
        # ════════════════════════════════════════════════════════════
        console.print("\n[yellow]5. INDICES (Yahoo Finance - FREE)[/yellow]")
        
        sp500 = await client.get_sp500()
        nasdaq = await client.get_nasdaq()
        vix = await client.get_vix()
        
        table = Table(show_header=True, header_style="bold cyan")
        table.add_column("Index")
        table.add_column("Price", justify="right")
        table.add_column("Change %", justify="right")
        
        if sp500:
            color = "green" if sp500.change_percent_24h >= 0 else "red"
            sign = "+" if sp500.change_percent_24h >= 0 else ""
            table.add_row(
                "S&P 500",
                f"{sp500.price:,.2f}",
                f"[{color}]{sign}{sp500.change_percent_24h:.2f}%[/{color}]"
            )
        if nasdaq:
            color = "green" if nasdaq.change_percent_24h >= 0 else "red"
            sign = "+" if nasdaq.change_percent_24h >= 0 else ""
            table.add_row(
                "NASDAQ",
                f"{nasdaq.price:,.2f}",
                f"[{color}]{sign}{nasdaq.change_percent_24h:.2f}%[/{color}]"
            )
        if vix:
            table.add_row("VIX", f"{vix.price:.2f}", "-")
        
        console.print(table)
    
    # Summary
    console.print("\n" + "=" * 70)
    console.print("[bold green]✅ ALL DATA FETCHED FOR FREE![/bold green]")
    console.print("\n[dim]Providers used:[/dim]")
    console.print("  • Yahoo Finance  - Stocks, Commodities, Indices")
    console.print("  • CoinGecko      - Cryptocurrency")
    console.print("  • Frankfurter    - Forex (ECB rates)")
    console.print("\n[bold]No API keys. No registration. 100% free.[/bold]")


if __name__ == "__main__":
    asyncio.run(demo())
