#!/usr/bin/env python3
"""
Pull Full Market Summary - All Asset Classes
Shows how to get comprehensive market overview
"""

import asyncio
import json
from datetime import datetime
from rich.console import Console
from rich.table import Table
from rich.panel import Panel
from rich import box

console = Console()


async def get_full_market_summary():
    """Get comprehensive market summary across all asset classes"""
    from src.market_data.client_free import FreeMarketDataClient
    
    console.print("\n[bold cyan]📊 PULLING FULL MARKET SUMMARY[/bold cyan]")
    console.print("[dim]Free data from Yahoo Finance, CoinGecko, Frankfurter API[/dim]")
    console.print("=" * 70)
    
    async with FreeMarketDataClient() as client:
        console.print("\n[bold]Fetching all market data...[/bold]\n")
        
        # ═══════════════════════════════════════════════════════════════
        # 1. STOCKS - Major US Equities
        # ═══════════════════════════════════════════════════════════════
        console.print("[yellow]📈 Fetching stocks...[/yellow]")
        stocks = await client.get_stocks([
            "AAPL", "MSFT", "GOOGL", "AMZN", "META", "TSLA", "NVDA", "JPM",
            "V", "JNJ", "UNH", "WMT", "PG", "HD", "BAC", "XOM"
        ])
        
        # ═══════════════════════════════════════════════════════════════
        # 2. CRYPTO - Major Coins
        # ═══════════════════════════════════════════════════════════════
        console.print("[yellow]₿ Fetching crypto...[/yellow]")
        crypto = await client.get_cryptos(["BTC", "ETH", "SOL", "ADA", "DOT", "AVAX"])
        
        # ═══════════════════════════════════════════════════════════════
        # 3. INDICES - Global Benchmarks
        # ═══════════════════════════════════════════════════════════════
        console.print("[yellow]🌍 Fetching indices...[/yellow]")
        sp500 = await client.get_sp500()
        nasdaq = await client.get_nasdaq()
        dow = await client.get_dow()
        vix = await client.get_vix()
        
        # ═══════════════════════════════════════════════════════════════
        # 4. COMMODITIES - Metals & Energy
        # ═══════════════════════════════════════════════════════════════
        console.print("[yellow]🥇 Fetching commodities...[/yellow]")
        gold = await client.get_gold()
        silver = await client.get_silver()
        oil = await client.get_oil()
        gas = await client.get_natural_gas()
        
        # ═══════════════════════════════════════════════════════════════
        # 5. FOREX - Major Pairs
        # ═══════════════════════════════════════════════════════════════
        console.print("[yellow]💱 Fetching forex...[/yellow]")
        forex = await client.get_forex_batch("USD", ["EUR", "GBP", "JPY", "CHF", "CAD", "AUD"])
    
    # Build summary
    summary = {
        "timestamp": datetime.now().isoformat(),
        "indices": {
            "SP500": {
                "price": sp500.price if sp500 else None,
                "change_pct": sp500.change_percent_24h if sp500 else None
            },
            "NASDAQ": {
                "price": nasdaq.price if nasdaq else None,
                "change_pct": nasdaq.change_percent_24h if nasdaq else None
            },
            "DOW": {
                "price": dow.price if dow else None,
                "change_pct": dow.change_percent_24h if dow else None
            },
            "VIX": {
                "price": vix.price if vix else None
            }
        },
        "stocks": {
            symbol: {
                "price": quote.price,
                "change_pct": quote.change_percent_24h,
                "volume": quote.volume_24h
            }
            for symbol, quote in stocks.items()
        },
        "crypto": {
            symbol: {
                "price": quote.price,
                "change_pct": quote.change_percent_24h,
                "market_cap": quote.market_cap
            }
            for symbol, quote in crypto.items()
        },
        "commodities": {
            "gold": {"price": gold.price, "change_pct": gold.change_percent_24h} if gold else None,
            "silver": {"price": silver.price, "change_pct": silver.change_percent_24h} if silver else None,
            "oil": {"price": oil.price, "change_pct": oil.change_percent_24h} if oil else None,
            "natural_gas": {"price": gas.price, "change_pct": gas.change_percent_24h} if gas else None
        },
        "forex": forex
    }
    
    return summary


def display_summary(summary: dict):
    """Display formatted market summary"""
    
    console.print(f"\n[bold green]✓ Market Summary Retrieved[/bold green]")
    console.print(f"[dim]Timestamp: {summary['timestamp']}\n[/dim]")
    
    # ═══════════════════════════════════════════════════════════════════
    # INDICES
    # ═══════════════════════════════════════════════════════════════════
    indices = summary["indices"]
    
    table = Table(title="🌍 Global Indices", box=box.ROUNDED, show_header=True, header_style="bold cyan")
    table.add_column("Index", style="dim", width=12)
    table.add_column("Price", justify="right")
    table.add_column("Change %", justify="right")
    
    idx_data = [
        ("S&P 500", indices["SP500"]),
        ("NASDAQ", indices["NASDAQ"]),
        ("DOW", indices["DOW"]),
        ("VIX", indices["VIX"])
    ]
    
    for name, data in idx_data:
        if data and data.get("price"):
            price = f"{data['price']:,.2f}"
            if name == "VIX" or data.get("change_pct") is None:
                change = "-"
            else:
                color = "green" if data["change_pct"] >= 0 else "red"
                sign = "+" if data["change_pct"] >= 0 else ""
                change = f"[{color}]{sign}{data['change_pct']:.2f}%[/{color}]"
            table.add_row(name, price, change)
    
    console.print(table)
    
    # ═══════════════════════════════════════════════════════════════════
    # TOP STOCKS
    # ═══════════════════════════════════════════════════════════════════
    stocks = summary["stocks"]
    
    table = Table(title="📈 Top Stocks", box=box.ROUNDED, show_header=True, header_style="bold green")
    table.add_column("Symbol", style="bold")
    table.add_column("Price", justify="right")
    table.add_column("Change %", justify="right")
    table.add_column("Volume", justify="right")
    
    # Sort by change % to show biggest movers
    sorted_stocks = sorted(stocks.items(), key=lambda x: abs(x[1].get("change_pct", 0)), reverse=True)
    
    for symbol, data in sorted_stocks[:10]:
        price = f"${data['price']:,.2f}"
        change = data.get("change_pct", 0)
        color = "green" if change >= 0 else "red"
        sign = "+" if change >= 0 else ""
        vol = data.get("volume")
        vol_str = f"{vol/1e6:.1f}M" if vol else "N/A"
        
        table.add_row(
            symbol,
            price,
            f"[{color}]{sign}{change:.2f}%[/{color}]",
            vol_str
        )
    
    console.print(table)
    
    # ═══════════════════════════════════════════════════════════════════
    # CRYPTO
    # ═══════════════════════════════════════════════════════════════════
    crypto = summary["crypto"]
    
    table = Table(title="₿ Cryptocurrency", box=box.ROUNDED, show_header=True, header_style="bold yellow")
    table.add_column("Coin", style="bold")
    table.add_column("Price", justify="right")
    table.add_column("Change %", justify="right")
    table.add_column("Market Cap", justify="right")
    
    for symbol, data in crypto.items():
        price = data['price']
        price_str = f"${price:,.0f}" if price > 100 else f"${price:,.4f}"
        change = data.get("change_pct", 0)
        color = "green" if change >= 0 else "red"
        sign = "+" if change >= 0 else ""
        
        mc = data.get("market_cap")
        mc_str = f"${mc/1e9:.1f}B" if mc else "N/A"
        
        table.add_row(
            symbol,
            price_str,
            f"[{color}]{sign}{change:.2f}%[/{color}]",
            mc_str
        )
    
    console.print(table)
    
    # ═══════════════════════════════════════════════════════════════════
    # COMMODITIES
    # ═══════════════════════════════════════════════════════════════════
    comms = summary["commodities"]
    
    table = Table(title="🥇 Commodities", box=box.ROUNDED, show_header=True, header_style="bold gold3")
    table.add_column("Commodity", style="dim")
    table.add_column("Price", justify="right")
    table.add_column("Change %", justify="right")
    table.add_column("Unit", justify="right")
    
    comm_map = {
        "gold": ("Gold", "oz"),
        "silver": ("Silver", "oz"),
        "oil": ("WTI Oil", "barrel"),
        "natural_gas": ("Nat Gas", "mmBtu")
    }
    
    for key, (name, unit) in comm_map.items():
        data = comms.get(key)
        if data and data.get("price"):
            price = f"${data['price']:,.2f}"
            change = data.get("change_pct", 0)
            color = "green" if change >= 0 else "red"
            sign = "+" if change >= 0 else ""
            change_str = f"[{color}]{sign}{change:.2f}%[/{color}]" if change != 0 else "-"
            
            table.add_row(name, price, change_str, unit)
    
    console.print(table)
    
    # ═══════════════════════════════════════════════════════════════════
    # FOREX
    # ═══════════════════════════════════════════════════════════════════
    forex = summary["forex"]
    
    table = Table(title="💱 Forex (USD Base)", box=box.ROUNDED, show_header=True, header_style="bold blue")
    table.add_column("Pair", style="dim")
    table.add_column("Rate", justify="right")
    table.add_column("Strength", justify="right")
    
    for currency, rate in forex.items():
        if rate:
            # Determine relative strength
            if rate > 1.5:
                strength = "[green]Strong[/green]"
            elif rate < 0.7:
                strength = "[red]Weak[/red]"
            else:
                strength = "[yellow]Neutral[/yellow]"
            
            table.add_row(f"USD/{currency}", f"{rate:.4f}", strength)
    
    console.print(table)


def save_summary(summary: dict, filename: str = None):
    """Save summary to JSON file"""
    if not filename:
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"market_summary_{timestamp}.json"
    
    with open(filename, "w") as f:
        json.dump(summary, f, indent=2)
    
    console.print(f"\n[bold green]✓ Saved to:[/bold green] {filename}")


async def main():
    try:
        # Get full market summary
        summary = await get_full_market_summary()
        
        # Display it
        display_summary(summary)
        
        # Save to file
        save_summary(summary)
        
        # Also save as latest
        save_summary(summary, "market_summary_LATEST.json")
        
        console.print("\n" + "=" * 70)
        console.print("[bold green]✅ FULL MARKET SUMMARY COMPLETE[/bold green]")
        console.print(f"\nData includes:")
        console.print(f"  • {len(summary['stocks'])} stocks")
        console.print(f"  • {len(summary['crypto'])} cryptocurrencies")
        console.print(f"  • {len(summary['indices'])} major indices")
        console.print(f"  • {len(summary['commodities'])} commodities")
        console.print(f"  • {len(summary['forex'])} forex pairs")
        console.print(f"\nAll data: [bold]100% FREE[/bold] - No API keys needed!")
        
    except Exception as e:
        console.print(f"\n[bold red]✗ Error: {e}[/bold red]")
        raise


if __name__ == "__main__":
    asyncio.run(main())
