"""Breitbart aggregator"""

from src.sources.base import RSSAggregator


class BreitbartAggregator(RSSAggregator):
    """Breitbart financial news"""
    
    async def fetch_articles(self, max_articles: int = 50):
        """Fetch with financial filtering"""
        articles = await super().fetch_articles(max_articles)
        
        # Filter to financial/economic content
        financial_keywords = [
            "economy", "market", "stock", "trade", "tariff", "inflation",
            "fed", "federal reserve", "jobs", "employment", "business"
        ]
        
        filtered = []
        for article in articles:
            content_lower = (article.title + " " + article.content).lower()
            if any(kw in content_lower for kw in financial_keywords):
                filtered.append(article)
        
        return filtered if filtered else articles