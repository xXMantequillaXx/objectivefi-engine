#!/usr/bin/env python3
"""
Live Market Data Demo - ObjectiveFi Engine
Fetches real-time prices for all major asset classes
"""

import asyncio
from rich.console import Console
from rich.table import Table
from rich.progress import Progress, SpinnerColumn, TextColumn

console = Console()


async def fetch_all_market_data():
    """Fetch comprehensive market data"""
    from src.market_data import MarketDataClient
    
    console.print("\n[bold cyan]📊 OBJECTIVEFI - LIVE MARKET DATA DEMO[/bold cyan]")
    console.print("=" * 70)
    console.print("Fetching real-time prices from Yahoo Finance, CoinGecko, and more...")
    console.print()
    
    async with MarketDataClient() as client:
        with Progress(
            SpinnerColumn(),
            TextColumn("[progress.description]{task.description}"),
            console=console,
        ) as progress:
            
            task = progress.add_task("[cyan]Fetching market data...", total=6)
            
            # 1. Major Indices
            progress.update(task, description="[cyan]Fetching indices...")
            indices = {
                "S\u0026P 500": await client.get_index_quote("^GSPC"),
                "NASDAQ": await client.get_index_quote("^IXIC"),
                "Dow Jones": await client.get_index_quote("^DJI"),
                "Russell 2000": await client.get_index_quote("^RUT"),
                "VIX": await client.get_index_quote("^VIX"),
                "FTSE 100": await client.get_index_quote("^FTSE"),
                "DAX": await client.get_index_quote("^GDAXI"),
                "Nikkei 225": await client.get_index_quote("^N225"),
            }
            progress.advance(task)
            
            # 2. Major Stocks
            progress.update(task, description="[cyan]Fetching stocks...")
            stocks = await client.get_multiple_stocks([
                "AAPL", "MSFT", "GOOGL", "AMZN", "META", "TSLA", "NVDA", "JPM"
            ])
            progress.advance(task)
            
            # 3. Crypto
            progress.update(task, description="[cyan]Fetching crypto...")
            crypto = await client.get_multiple_crypto(["BTC", "ETH", "SOL", "ADA"])
            progress.advance(task)
            
            # 4. Forex
            progress.update(task, description="[cyan]Fetching forex...")
            forex = await client.get_multiple_forex(["EURUSD", "GBPUSD", "USDJPY", "USDCHF"])
            progress.advance(task)
            
            # 5. Commodities
            progress.update(task, description="[cyan]Fetching commodities...")
            commodities = {
                "Gold": await client.get_commodity_quote("GC=F"),
                "Silver": await client.get_commodity_quote("SI=F"),
                "WTI Oil": await client.get_commodity_quote("CL=F"),
                "Brent Oil": await client.get_commodity_quote("BZ=F"),
                "Natural Gas": await client.get_commodity_quote("NG=F"),
            }
            progress.advance(task)
            
            # 6. Crypto Global Metrics
            try:
                progress.update(task, description="[cyan]Fetching crypto metrics...")
                crypto_global = await client.providers["coingecko"].get_global_metrics()
            except:
                crypto_global = {}
            progress.advance(task)
    
    return {
        "indices": indices,
        "stocks": stocks,
        "crypto": crypto,
        "forex": forex,
        "commodities": commodities,
        "crypto_global": crypto_global
    }


def display_market_data(data: dict):
    """Display formatted market data"""
    
    console.print("\n[bold green]✓[/bold green] Data fetched successfully!\n")
    
    # Indices Table
    indices_table = Table(title="🌍 Global Indices", show_header=True, header_style="bold cyan")
    indices_table.add_column("Index", style="dim", width=20)
    indices_table.add_column("Price", justify="right")
    indices_table.add_column("Change", justify="right")
    indices_table.add_column("Change %", justify="right")
    
    for name, quote in data["indices"].items():
        if quote:
            change_color = "green" if quote.change_percent >= 0 else "red"
            sign = "+" if quote.change_percent >= 0 else ""
            indices_table.add_row(
                name,
                f"{quote.price:,.2f}",
                f"[{change_color}]{sign}{quote.change:,.2f}[/{change_color}]",
                f"[{change_color}]{sign}{quote.change_percent:.2f}%[/{change_color}]"
            )
    
    # Stocks Table
    stocks_table = Table(title="📈 Top Stocks", show_header=True, header_style="bold green")
    stocks_table.add_column("Symbol", style="dim")
    stocks_table.add_column("Price", justify="right")
    stocks_table.add_column("Change %", justify="right")
    stocks_table.add_column("Volume", justify="right")
    
    for symbol, quote in data["stocks"].items():
        change_color = "green" if quote.change_percent >= 0 else "red"
        sign = "+" if quote.change_percent >= 0 else ""
        vol_str = f"{quote.volume/1e6:.1f}M" if quote.volume else "N/A"
        stocks_table.add_row(
            symbol,
            f"{quote.price:,.2f}",
            f"[{change_color}]{sign}{quote.change_percent:.2f}%[/{change_color}]",
            vol_str
        )
    
    # Crypto Table
    crypto_table = Table(title="₿ Cryptocurrency", show_header=True, header_style="bold yellow")
    crypto_table.add_column("Coin", style="dim")
    crypto_table.add_column("Price", justify="right")
    crypto_table.add_column("Change %", justify="right")
    crypto_table.add_column("Volume", justify="right")
    
    for symbol, quote in data["crypto"].items():
        change_color = "green" if quote.change_percent >= 0 else "red"
        sign = "+" if quote.change_percent >= 0 else ""
        vol_str = f"{quote.volume/1e9:.1f}B" if quote.volume else "N/A"
        crypto_table.add_row(
            symbol,
            f"${quote.price:,.2f}" if quote.price > 1 else f"${quote.price:,.8f}",
            f"[{change_color}]{sign}{quote.change_percent:.2f}%[/{change_color}]",
            vol_str
        )
    
    # Forex Table
    forex_table = Table(title="💱 Forex Rates", show_header=True, header_style="bold blue")
    forex_table.add_column("Pair", style="dim")
    forex_table.add_column("Rate", justify="right")
    
    for pair, quote in data["forex"].items():
        forex_table.add_row(pair, f"{quote.price:.5f}")
    
    # Commodities Table
    comm_table = Table(title="🥇 Commodities", show_header=True, header_style="bold gold3")
    comm_table.add_column("Commodity", style="dim")
    comm_table.add_column("Price", justify="right")
    comm_table.add_column("Change %", justify="right")
    
    for name, quote in data["commodities"].items():
        if quote:
            change_color = "green" if quote.change_percent >= 0 else "red"
            sign = "+" if quote.change_percent >= 0 else ""
            comm_table.add_row(
                name,
                f"{quote.price:,.2f}",
                f"[{change_color}]{sign}{quote.change_percent:.2f}%[/{change_color}]"
            )
    
    # Print tables
    console.print(indices_table)
    console.print()
    console.print(stocks_table)
    console.print()
    console.print(crypto_table)
    console.print()
    console.print(forex_table)
    console.print()
    console.print(comm_table)
    
    # Summary
    console.print("\n[bold]📊 Coverage Summary:[/bold]")
    console.print(f"  • Indices: {len([q for q in data['indices'].values() if q])} fetched")
    console.print(f"  • Stocks: {len(data['stocks'])} fetched")
    console.print(f"  • Crypto: {len(data['crypto'])} fetched")
    console.print(f"  • Forex: {len(data['forex'])} fetched")
    console.print(f"  • Commodities: {len([q for q in data['commodities'].values() if q])} fetched")
    
    # Crypto Global
    if data.get("crypto_global"):
        cg = data["crypto_global"]
        console.print("\n[bold]₿ Crypto Market Global:[/bold]")
        if cg.get("total_market_cap_usd"):
            console.print(f"  • Total Market Cap: ${cg['total_market_cap_usd']/1e12:.2f}T")
        if cg.get("btc_dominance"):
            console.print(f"  • BTC Dominance: {cg['btc_dominance']:.1f}%")
        if cg.get("market_cap_change_24h"):
            change_24h = cg["market_cap_change_24h"]
            color = "green" if change_24h >= 0 else "red"
            sign = "+" if change_24h >= 0 else ""
            console.print(f"  • 24h Change: [{color}]{sign}{change_24h:.2f}%[/{color}]")


async def main():
    try:
        data = await fetch_all_market_data()
        display_market_data(data)
        
        console.print("\n" + "=" * 70)
        console.print("[bold green]✓ LIVE MARKET DATA DEMO COMPLETE[/bold green]")
        console.print("\nThe ObjectiveFi Engine now has real-time market data for:")
        console.print("  • Stocks (US, EU, Asia)")
        console.print("  • Crypto (100+ coins)")
        console.print("  • Forex (Major pairs)")
        console.print("  • Commodities (Gold, Oil, Gas)")
        console.print("  • Global Indices (S&P500, NASDAQ, VIX, etc.)")
        console.print("\nData sources: Yahoo Finance, CoinGecko, Frankfurter API")
        
    except Exception as e:
        console.print(f"\n[bold red]✗ Error: {e}[/bold red]")
        raise


if __name__ == "__main__":
    asyncio.run(main())
