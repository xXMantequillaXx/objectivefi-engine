#!/usr/bin/env python3
"""Quick demo of ObjectiveFi Engine pipeline"""

import asyncio
import logging
from datetime import datetime
from rich.console import Console
from rich.table import Table
from rich.panel import Panel

logging.basicConfig(level=logging.INFO, format='%(message)s')
logger = logging.getLogger("demo")

console = Console()


async def demo_pipeline():
    """Run a demo of the full pipeline"""
    from src.sources.base import fetch_all_sources, deduplicate_articles
    from src.nlp.entity_extractor import EntityExtractor
    from src.nlp.sentiment_analyzer import SentimentAnalyzer
    from src.nlp.theme_classifier import ThemeClassifier
    from src.analysis.step1_money_tracker import MoneyTracker
    from src.analysis.step2_asymmetry_detector import AsymmetryDetector
    from src.analysis.step4_position_sizer import PositionSizer
    from src.analysis.step5_thesis_builder import ThesisBuilder
    from src.analysis.synthesis import ObjectiveTruthSynthesizer
    
    console.print(Panel.fit(
        "[bold blue]ObjectiveFi Engine[/bold blue]\nFinancial Intelligence Demo",
        border_style="blue"
    ))
    
    # Step 1: Fetch
    console.print("\n[bold cyan]Step 1: Fetching News...[/bold cyan]")
    results = await fetch_all_sources(max_per_source=5)
    
    all_articles = []
    for source_articles in results.values():
        all_articles.extend(source_articles)
    
    unique_articles = deduplicate_articles(all_articles)
    
    table = Table(title="Fetched Articles", show_header=True)
    table.add_column("Source", style="cyan")
    table.add_column("Count", style="green")
    table.add_column("Sample", style="white")
    
    for source, arts in results.items():
        if arts:
            table.add_row(
                source,
                str(len(arts)),
                arts[0].title[:40] + "..." if len(arts[0].title) > 40 else arts[0].title
            )
    
    console.print(table)
    console.print(f"[green]✓[/green] Total unique articles: {len(unique_articles)}")
    
    # Convert to dicts for processing
    articles_dict = []
    for art in unique_articles:
        articles_dict.append({
            "id": art._id_hash if hasattr(art, '_id_hash') else str(hash(art.url)),
            "url": art.url,
            "title": art.title,
            "content": art.content,
            "source": art.source,
            "source_category": art.source_category,
            "bias_score": art.bias_score,
            "reliability": art.reliability,
            "published_at": art.published_at.isoformat() if hasattr(art.published_at, 'isoformat') else str(art.published_at),
        })
    
    # Step 2: NLP Analysis
    console.print("\n[bold cyan]Step 2: NLP Analysis...[/bold cyan]")
    
    extractor = EntityExtractor()
    analyzer = SentimentAnalyzer()
    classifier = ThemeClassifier()
    
    analyzed = []
    for art in articles_dict:
        entities = extractor.analyze_article(art)
        sentiment = analyzer.analyze_article(art)
        themes = classifier.classify(art.get("title", "") + " " + art.get("content", ""))
        signals = classifier.has_financial_signals(art.get("title", "") + " " + art.get("content", ""))
        
        analyzed.append({**art, **entities, **sentiment, **themes, **signals})
    
    console.print(f"[green]✓[/green] Analyzed {len(analyzed)} articles")
    
    # Show sample analysis
    if analyzed:
        sample = analyzed[0]
        table = Table(title="Sample Analysis", show_header=False)
        table.add_column("Field", style="cyan")
        table.add_column("Value", style="white")
        table.add_row("Title", sample["title"][:60] + "...")
        table.add_row("Source", sample["source"])
        table.add_row("Sentiment", f"{sample.get('sentiment_score', 0):.2f}")
        table.add_row("Theme", sample.get("primary_theme", "unknown"))
        table.add_row("Tickers", ", ".join(sample.get("tickers", [])[:5]) or "None")
        console.print(table)
    
    # Step 3: The 5 Steps
    console.print("\n[bold cyan]Step 3: The 5 Steps...[/bold cyan]")
    
    # Step 1: Money Tracker
    money_tracker = MoneyTracker()
    step1 = money_tracker.process_articles(analyzed)
    console.print(f"[green]✓[/green] Step 1: Found {len(step1['hot_entities'])} hot entities")
    
    # Step 2: Asymmetry
    asymmetry_detector = AsymmetryDetector()
    step2 = asymmetry_detector.analyze(analyzed)
    asymmetries = step2.get("asymmetries_detected", [])
    console.print(f"[green]✓[/green] Step 2: Detected {len(asymmetries)} asymmetries")
    
    if asymmetries:
        for asym in asymmetries[:3]:
            console.print(f"  • {asym.get('entity', 'Unknown')}: divergence={asym.get('divergence', 0):.2f}")
    
    # Step 4: Position Sizer
    position_sizer = PositionSizer()
    step4 = position_sizer.calculate_positions(asymmetries, [])
    console.print(f"[green]✓[/green] Step 4: {len(step4.get('recommendations', []))} position recommendations")
    
    # Step 5: Thesis Builder
    thesis_builder = ThesisBuilder()
    step5 = thesis_builder.build_theses(step1, asymmetries, step4.get("recommendations", []))
    theses = step5.get("theses", [])
    console.print(f"[green]✓[/green] Step 5: Generated {len(theses)} investment theses")
    
    # Step 4: Synthesis
    console.print("\n[bold cyan]Step 4: Objective Truth Synthesis...[/bold cyan]")
    
    synthesizer = ObjectiveTruthSynthesizer()
    synthesis = synthesizer.synthesize(
        analyzed, step1, step2, 
        {"validations": []}, step4, step5
    )
    
    # Display results
    console.print("\n[bold green]🎯 RESULTS[/bold green]")
    
    # Summary panel
    consensus = synthesis.get("consensus_reality", {})
    sentiment_label = synthesis.get("reliability_weighted_sentiment", "neutral")
    
    console.print(Panel(
        f"[bold]Articles Processed:[/bold] {len(analyzed)}\n"
        f"[bold]Sources Covered:[/bold] {len(set(a['source'] for a in analyzed))}\n"
        f"[bold]Consensus Level:[/bold] {consensus.get('consensus_label', 'unknown')}\n"
        f"[bold]Overall Sentiment:[/bold] {sentiment_label}\n"
        f"[bold]Narrative Distance:[/bold] {synthesis.get('narrative_distance', {}).get('normalized_score', 0):.2f}",
        title="Objective Truth Summary",
        border_style="green"
    ))
    
    # Top themes
    console.print("\n[bold]Top Themes:[/bold]")
    for theme, count in consensus.get("dominant_themes", [])[:5]:
        console.print(f"  • {theme.replace('_', ' ').title()}: {count} articles")
    
    # High confidence insights
    insights = synthesis.get("high_confidence_insights", [])
    if insights:
        console.print("\n[bold]High-Confidence Insights:[/bold]")
        for i, insight in enumerate(insights[:5], 1):
            console.print(f"{i}. {insight['summary'][:80]}... ({insight['confidence']*100:.0f}% confidence)")
    
    # Generated theses
    if theses:
        console.print("\n[bold]Investment Theses:[/bold]")
        for thesis in theses[:3]:
            direction = thesis.get("direction", "unknown").upper()
            conf = thesis.get("confidence_score", 0) * 100
            console.print(f"  • [bold]{thesis.get('entity', 'Unknown')}[/bold] ({direction}, {conf:.0f}% confidence)")
            console.print(f"    {thesis.get('hypothesis', '')[:100]}...")
    
    console.print("\n[bold green]✓ Demo complete![/bold green]")
    console.print("\nAccess full reports with: python -m src.cli.commands report")
    console.print("Start dashboard with: streamlit run src/dashboard/app.py")


if __name__ == "__main__":
    asyncio.run(demo_pipeline())
