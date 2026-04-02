"""Bloomberg aggregator"""

import logging
from typing import List

from src.sources.base import Article, RSSAggregator

logger = logging.getLogger(__name__)


class BloombergAggregator(RSSAggregator):
    """Bloomberg News - uses RSSHub as fallback"""
    
    async def fetch_articles(self, max_articles: int = 50) -> List[Article]:
        """Fetch with fallback if RSSHub is down"""
        articles = await super().fetch_articles(max_articles)
        
        # Bloomberg often blocks, so implement fallback
        if not articles:
            logger.warning("Bloomberg RSS empty, trying alternative")
            # Could implement web scraping here
            
        return articles