"""Hacker News aggregator"""

from src.sources.base import RSSAggregator


class HackerNewsAggregator(RSSAggregator):
    """Hacker News - tech/business focus"""
    
    async def fetch_articles(self, max_articles: int = 50):
        """Fetch with tech/business filtering"""
        articles = await super().fetch_articles(max_articles)
        
        # Filter for business/finance related content
        business_keywords = [
            "startup", "funding", "investment", "revenue", "profit", "ipo",
            "acquisition", "layoffs", "hiring", "market", "business", "economy"
        ]
        
        filtered = []
        for article in articles:
            content_lower = article.content.lower() + article.title.lower()
            if any(kw in content_lower for kw in business_keywords):
                filtered.append(article)
        
        return filtered