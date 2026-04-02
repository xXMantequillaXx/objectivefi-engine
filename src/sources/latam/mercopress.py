"""MercoPress aggregator"""

from src.sources.base import RSSAggregator


class MercoPressAggregator(RSSAggregator):
    """MercoPress - News from Latin America and Mercosur"""
    
    async def fetch_articles(self, max_articles: int = 50):
        """Fetch with economy focus"""
        articles = await super().fetch_articles(max_articles)
        
        # Filter for economy/finance
        filtered = []
        for article in articles:
            title_lower = article.title.lower()
            if any(kw in title_lower for kw in [
                "economy", "trade", "investment", "bank", "finance",
                "soy", "beef", "oil", "gas", "mining", "agriculture"
            ]):
                filtered.append(article)
        
        return filtered if filtered else articles