#!/usr/bin/env python3
"""Quick test of the ObjectiveFi Engine"""

import asyncio
import logging

logging.basicConfig(level=logging.INFO)

def test_sources():
    """Test source configuration"""
    from src.config import SOURCE_CONFIGS, get_enabled_sources
    
    print("✓ Source config loaded")
    print(f"  Total sources: {len(SOURCE_CONFIGS)}")
    print(f"  Enabled sources: {len(get_enabled_sources())}")
    

def test_database():
    """Test database initialization"""
    from src.storage.database import init_db
    from sqlalchemy.ext.asyncio import create_async_engine
    from sqlalchemy import text
    
    async def _test():
        await init_db()
        print("✓ Database initialized")
    
    asyncio.run(_test())


def test_nlp():
    """Test NLP components"""
    from src.nlp.entity_extractor import EntityExtractor
    from src.nlp.sentiment_analyzer import SentimentAnalyzer
    
    extractor = EntityExtractor()
    analyzer = SentimentAnalyzer()
    
    # Test extraction
    text = "Apple (AAPL) reported $90 billion in revenue with CEO Tim Cook stating positive outlook"
    tickers = extractor.extract_tickers(text)
    amounts = extractor.extract_amounts(text)
    
    print(f"✓ NLP extraction works")
    print(f"  Tickers: {tickers}")
    print(f"  Amounts: {len(amounts)}")
    
    # Test sentiment
    sentiment = analyzer.analyze_vader("The company beat earnings expectations and raised guidance")
    print(f"  Sentiment: {sentiment}")


def test_analysis():
    """Test analysis components"""
    from src.analysis.step2_asymmetry_detector import AsymmetryDetector
    
    detector = AsymmetryDetector()
    
    # Mock articles for testing
    mock_articles = [
        {"source": "Guardian", "bias_score": -0.7, "sentiment_score": 0.8, "title": "Positive news"},
        {"source": "Fox", "bias_score": 0.5, "sentiment_score": -0.3, "title": "Negative news"},
    ]
    
    result = detector.analyze(mock_articles)
    print(f"✓ Asymmetry detection works")
    print(f"  Divergence detected: {result['sentiment_divergence'].get('divergence_detected')}")


def main():
    print("=" * 60)
    print("ObjectiveFi Engine - Quick Test Suite")
    print("=" * 60)
    
    try:
        test_sources()
        test_database()
        test_nlp()
        test_analysis()
        print("\n✅ All tests passed!")
    except Exception as e:
        print(f"\n❌ Test failed: {e}")
        import traceback
        traceback.print_exc()
        return 1
    
    return 0


if __name__ == "__main__":
    exit(main())
