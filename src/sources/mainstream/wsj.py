"""WSJ aggregator"""

import logging
from typing import List

from src.sources.base import Article, RSSAggregator

logger = logging.getLogger(__name__)


class WSJAggregator(RSSAggregator):
    """Wall Street Journal - Paid tier, RSS may be limited"""
    
    async def fetch_articles(self, max_articles: int = 50) -> List[Article]:
        """Fetch WSJ articles"""
        articles = await super().fetch_articles(max_articles)
        
        if len(articles) < 5:
            logger.warning("WSJ RSS returned few articles (paywall likely)")
            
        return articles