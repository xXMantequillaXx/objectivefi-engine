"""ZeroHedge aggregator"""

from src.sources.base import RSSAggregator


class ZeroHedgeAggregator(RSSAggregator):
    """ZeroHedge via RSS (high noise, occasional signal)"""
    
    async def fetch_articles(self, max_articles: int = 50):
        """Fetch with content filtering for relevant financial content"""
        articles = await super().fetch_articles(max_articles)
        
        # Filter to only financial content
        financial_keywords = [
            "fed", "federal reserve", "inflation", "market", "stock", "bond",
            "yield", "gold", "silver", "crypto", "bitcoin", "dollar", "euro",
            "recession", "depression", "bailout", "central bank"
        ]
        
        filtered = []
        for article in articles:
            content_lower = article.content.lower() + article.title.lower()
            if any(kw in content_lower for kw in financial_keywords):
                filtered.append(article)
        
        return filtered