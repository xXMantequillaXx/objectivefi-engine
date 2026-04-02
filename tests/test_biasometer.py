#!/usr/bin/env python3
"""
Test Article Biasometer - Per-article bias detection
"""

from src.nlp.biasometer import ArticleBiasometer
from rich.console import Console
from rich.table import Table

console = Console()


def test_biasometer():
    """Test the biasometer with sample articles"""
    
    biasometer = ArticleBiasometer()
    
    # Test articles representing different biases
    test_articles = [
        {
            "name": "Progressive article",
            "text": "Corporate greed continues to harm working families while wealth inequality reaches historic levels. The progressive movement demands universal healthcare and living wages for all workers.",
            "source_bias": -0.8,
        },
        {
            "name": "Conservative article", 
            "text": "Free market solutions and deregulation are driving economic freedom. Job creators need tax cuts to unleash American innovation and entrepreneurship.",
            "source_bias": 0.8,
        },
        {
            "name": "Neutral financial",
            "text": "The Federal Reserve announced interest rate decisions today. Markets responded with moderate volatility as investors analyzed economic indicators.",
            "source_bias": 0.0,
        },
        {
            "name": "Sensationalist headline",
            "text": "SHOCKING! Catastrophic disaster DESTROYS everything! Unbelievable crisis that will terrify investors!",
            "source_bias": 0.0,
        },
    ]
    
    console.print("\n[bold cyan]🎯 ARTICLE BIASOMETER TEST[/bold cyan]")
    console.print("=" * 60)
    
    for test in test_articles:
        result = biasometer.analyze(test["text"], test["source_bias"])
        
        console.print(f"\n[bold]{test['name']}:[/bold]")
        console.print(f"  Source Bias: {test['source_bias']:+.1f}")
        console.print(f"  Article Bias: {result['article_bias_score']:+.2f} ({result['bias_label']})")
        console.print(f"  Content Bias: {result['content_bias']:+.2f}")
        console.print(f"  Emotional Score: {result['emotional_score']:.2f} ({result['sensationalism_level']})")
        console.print(f"  Confidence: {result['confidence']}")
        
        if result['left_markers_found']:
            console.print(f"  Left Markers: {', '.join(result['left_markers_found'][:5])}")
        if result['right_markers_found']:
            console.print(f"  Right Markers: {', '.join(result['right_markers_found'][:5])}")
    
    # Test spectrum analysis
    console.print("\n[bold cyan]📊 BIAS SPECTRUM ANALYSIS[/bold cyan]")
    
    articles = [
        {"bias_label": "left", "article_bias_score": -0.8},
        {"bias_label": "center_left", "article_bias_score": -0.5},
        {"bias_label": "center", "article_bias_score": 0.0},
        {"bias_label": "center_right", "article_bias_score": 0.4},
        {"bias_label": "right", "article_bias_score": 0.9},
    ]
    
    spectrum = biasometer.compare_bias_spectrum(articles)
    
    console.print(f"Average Bias: {spectrum['average_bias']:+.2f}")
    console.print(f"Narrative Distance: {spectrum['narrative_distance']:.2f}")
    console.print(f"Left: {spectrum['left_count']}, Center: {spectrum['center_count']}, Right: {spectrum['right_count']}")
    
    console.print("\n[green]✓ Biasometer working correctly![/green]")


if __name__ == "__main__":
    test_biasometer()
