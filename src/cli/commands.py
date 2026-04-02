"""CLI for ObjectiveFi Engine"""

import asyncio
import logging
from datetime import datetime
from pathlib import Path

import click
import uvicorn
from rich.console import Console
from rich.panel import Panel
from rich.progress import Progress, SpinnerColumn, TextColumn
from rich.table import Table
from rich.text import Text

from src.config import settings
from src.core.engine import ObjectiveFiEngine
from src.core.report_generator import ReportGenerator
from src.storage.database import init_db

console = Console()


@click.group()
@click.version_option(version="1.0.0", prog_name="objectivefi")
def cli():
    """ObjectiveFi Engine - Financial News Intelligence"""
    logging.basicConfig(
        level=getattr(logging, settings.OBJECTIVEFI_LOG_LEVEL),
        format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    )


@cli.command()
def init():
    """Initialize database"""
    console.print("[bold green]Initializing ObjectiveFi Engine...[/bold green]")
    
    with console.status("[bold green]Creating database tables...[/bold green]"):
        asyncio.run(init_db())
    
    console.print("[bold green]✓[/bold green] Database initialized successfully!")


@cli.command()
def run():
    """Run full analysis pipeline"""
    console.print(Panel.fit(
        "[bold blue]ObjectiveFi Engine[/bold blue]\nFinancial Intelligence Pipeline",
        border_style="blue",
    ))
    
    engine = ObjectiveFiEngine()
    start_time = datetime.utcnow()
    
    with Progress(
        SpinnerColumn(),
        TextColumn("[progress.description]{task.description}"),
        console=console,
    ) as progress:
        
        task = progress.add_task("[cyan]Running analysis pipeline...", total=None)
        
        results = asyncio.run(engine.run_full_pipeline())
        
        progress.update(task, completed=True)
    
    if results.get("status") == "failed":
        console.print(f"[bold red]✗ Pipeline failed:[/bold red] {results.get('error')}")
        return
    
    duration = results.get("duration_seconds", 0)
    articles = results.get("articles_processed", 0)
    
    # Generate report
    console.print("[cyan]Generating report...[/cyan]")
    report_gen = ReportGenerator()
    report = report_gen.generate(results, start_time, duration)
    
    # Display results
    table = Table(title="Pipeline Results", show_header=False, box=None)
    table.add_column("Metric", style="cyan")
    table.add_column("Value", style="green")
    
    table.add_row("Status", "[green]✓ Success[/green]")
    table.add_row("Articles Processed", str(articles))
    table.add_row("Duration", f"{duration:.1f}s")
    table.add_row("Report ID", report.get("id"))
    table.add_row("Report Path", str(report.get("paths", {}).get("markdown", "N/A")))
    
    console.print(table)
    
    # Show summary
    synthesis = results.get("synthesis", {})
    consensus = synthesis.get("consensus_reality", {})
    
    sentiment = consensus.get("consensus_label", "neutral")
    sentiment_color = {
        "strong": "green",
        "moderate": "yellow",
        "weak": "red",
    }.get(sentiment, "white")
    
    console.print(Panel(
        f"[bold]Consensus Level:[/bold] [{sentiment_color}]{sentiment}[/{sentiment_color}]\n"
        f"[bold]Top Themes:[/bold] {', '.join([t[0] for t in consensus.get('dominant_themes', [])[:3]])}",
        title="Objective Truth Summary",
        border_style="blue",
    ))


@cli.command()
def status():
    """Show engine status"""
    console.print("[bold blue]ObjectiveFi Engine Status[/bold blue]")
    
    table = Table(title="Configuration")
    table.add_column("Setting", style="cyan")
    table.add_column("Value", style="green")
    
    table.add_row("Environment", settings.OBJECTIVEFI_ENV)
    table.add_row("Scheduler Enabled", str(settings.SCHEDULER_ENABLED))
    table.add_row("API Host", settings.API_HOST)
    table.add_row("API Port", str(settings.API_PORT))
    table.add_row("Max Articles/Batch", str(settings.MAX_ARTICLES_PER_BATCH))
    table.add_row("Article Max Age (hrs)", str(settings.ARTICLE_MAX_AGE_HOURS))
    
    console.print(table)


@cli.command()
@click.argument("report_id", required=False)
def report(report_id):
    """Show report (latest if no ID specified)"""
    
    if report_id:
        report_path = Path(settings.REPORTS_DIR) / f"{report_id}.md"
    else:
        # Get latest
        reports_dir = Path(settings.REPORTS_DIR)
        reports = sorted(reports_dir.glob("*.md"), key=lambda x: x.stat().st_mtime, reverse=True)
        if reports:
            report_path = reports[0]
        else:
            console.print("[red]No reports found[/red]")
            return
    
    if not report_path.exists():
        console.print(f"[red]Report not found: {report_path}[/red]")
        return
    
    with open(report_path) as f:
        content = f.read()
    
    console.print(Panel(content, title=f"Report: {report_path.name}", border_style="green"))


@cli.command()
def serve():
    """Start API server"""
    console.print(f"[bold green]Starting API server on {settings.API_HOST}:{settings.API_PORT}[/bold green]")
    
    uvicorn.run(
        "src.api.server:app",
        host=settings.API_HOST,
        port=settings.API_PORT,
        reload=settings.OBJECTIVEFI_ENV == "development",
    )


@cli.command()
def sources():
    """List configured sources"""
    from src.config import SOURCE_CONFIGS, get_enabled_sources
    
    table = Table(title="News Sources")
    table.add_column("Source", style="cyan")
    table.add_column("Category", style="magenta")
    table.add_column("Bias", style="yellow")
    table.add_column("Reliability", style="green")
    table.add_column("Status", style="blue")
    
    for key, config in SOURCE_CONFIGS.items():
        bias = config.get("bias_score", 0)
        bias_str = f"{bias:+.1f}"
        if bias < -0.4:
            bias_str = f"[blue]{bias_str}[/blue]"
        elif bias > 0.4:
            bias_str = f"[red]{bias_str}[/red]"
        else:
            bias_str = f"[green]{bias_str}[/green]"
        
        status = "[green]✓ Enabled[/green]" if config.get("enabled", True) else "[red]✗ Disabled[/red]"
        
        table.add_row(
            config.get("name", key),
            config.get("category", "unknown"),
            bias_str,
            str(config.get("reliability", 3)),
            status,
        )
    
    console.print(table)
    
    enabled = get_enabled_sources()
    console.print(f"\n[bold]{len(enabled)} sources enabled[/bold]")


def main():
    """Entry point"""
    cli()


if __name__ == "__main__":
    main()
