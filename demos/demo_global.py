#!/usr/bin/env python3
"""Demo of ObjectiveFi Global News Engine"""

import asyncio
from datetime import datetime
from rich.console import Console
from rich.table import Table
from rich.panel import Panel

console = Console()


async def main():
    from src.sources.base import fetch_all_sources
    from src.config import get_global_coverage_stats, get_sources_by_region
    
    console.print(Panel.fit(
        "[bold green]🌍 ObjectiveFi Global News Engine[/bold green]\n"
        "Financial Intelligence from 17+ Countries",
        border_style="green"
    ))
    
    # Show coverage
    stats = get_global_coverage_stats()
    console.print(f"\n[bold]📊 Total Active Sources:[/bold] {stats['total_sources']}")
    
    console.print("\n[bold]📍 Global Coverage:[/bold]")
    region_table = Table(show_header=True, header_style="bold cyan")
    region_table.add_column("Region", style="cyan")
    region_table.add_column("Sources", justify="right")
    region_table.add_column("Status", style="magenta")
    
    regions = {
        "us": "🇺🇸 United States",
        "uk": "🇬🇧 United Kingdom", 
        "eu": "🇪🇺 European Union",
        "de": "🇩🇪 Germany",
        "fr": "🇫🇷 France",
        "jp": "🇯🇵 Japan",
        "cn": "🇨🇳 China/HK",
        "in": "🇮🇳 India",
        "au": "🇦🇺 Australia",
        "sg": "🇸🇬 Singapore",
        "th": "🇹🇭 Thailand",
        "latam": "🌎 Latin America"
    }
    
    for region, count in sorted(stats['by_region'].items()):
        region_table.add_row(
            regions.get(region, region.upper()),
            str(count),
            "✓ Active"
        )
    
    console.print(region_table)
    
    # Fetch news
    console.print("\n[bold cyan]📡 Fetching Global News...[/bold cyan]")
    
    results = await fetch_all_sources(max_per_source=3)
    
    total = sum(len(v) for v in results.values())
    successful = len([k for k,v in results.items() if v])
    
    console.print(f"[green]✓[/green] Fetched [bold]{total}[/bold] articles from [bold]{successful}[/bold] sources")
    
    # Display samples
    console.print("\n[bold]📰 Latest Headlines by Region:[/bold]")
    
    shown = 0
    for source, articles in results.items():
        if articles and shown < 8:
            art = articles[0]
            console.print(f"\n[cyan]{art.source}[/cyan]: {art.title[:55]}...")
            shown += 1
    
    console.print(Panel(
        "[bold green]✓ Global news fetch complete![/bold green]\n"
        f"Sources: {successful} | Articles: {total} | Time: {datetime.now().strftime('%H:%M')}",
        border_style="green"
    ))


if __name__ == "__main__":
    asyncio.run(main())
