"""Base aggregator class and utilities"""

import asyncio
import hashlib
import logging
from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Set
from urllib.parse import urljoin

import feedparser
import httpx
from bs4 import BeautifulSoup
from tenacity import retry, stop_after_attempt, wait_exponential

from src.config import SOURCE_CONFIGS, get_enabled_sources, settings

logger = logging.getLogger(__name__)


@dataclass
class Article:
    """Normalized article data"""
    url: str
    title: str
    content: str = ""
    summary: str = ""
    published_at: datetime = field(default_factory=datetime.utcnow)
    source: str = ""
    source_category: str = ""
    bias_score: float = 0.0
    reliability: int = 3
    
    # Dedup
    _id_hash: str = field(default="", repr=False)
    
    def __post_init__(self):
        if not self._id_hash:
            self._id_hash = hashlib.md5(self.url.encode()).hexdigest()
    
    def to_dict(self) -> dict:
        """Convert to dictionary for database storage"""
        return {
            "id": self._id_hash,
            "url": self.url,
            "title": self.title,
            "content": self.content[:10000] if self.content else "",  # Limit content
            "summary": self.summary[:2000] if self.summary else "",
            "published_at": self.published_at,
            "source": self.source,
            "source_category": self.source_category,
            "bias_score": self.bias_score,
            "reliability": self.reliability,
            "word_count": len(self.content.split()) if self.content else 0,
        }


class BaseAggregator(ABC):
    """Base class for news source aggregators"""
    
    def __init__(self, source_key: str):
        self.source_key = source_key
        self.config = SOURCE_CONFIGS.get(source_key, {})
        self.name = self.config.get("name", source_key)
        self.source_type = self.config.get("type", "unknown")
        self.base_url = self.config.get("base_url", "")
        self.rss_url = self.config.get("rss_url", "")
        self.bias_score = self.config.get("bias_score", 0.0)
        self.reliability = self.config.get("reliability", 3)
        self.category = self.config.get("category", "unknown")
        self.enabled = self.config.get("enabled", True)
    
    @abstractmethod
    async def fetch_articles(self, max_articles: int = 50) -> List[Article]:
        """Fetch articles from this source"""
        pass
    
    async def is_recent(self, published: datetime, hours: int = None) -> bool:
        """Check if article is recent enough"""
        if hours is None:
            hours = settings.ARTICLE_MAX_AGE_HOURS
        return datetime.utcnow() - published < timedelta(hours=hours)
    
    @retry(stop=stop_after_attempt(3), wait=wait_exponential(multiplier=1, min=4, max=10))
    async def fetch_with_retry(self, url: str, headers: dict = None) -> httpx.Response:
        """Fetch URL with retry logic"""
        default_headers = {
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"
        }
        if headers:
            default_headers.update(headers)
        
        async with httpx.AsyncClient(timeout=30.0) as client:
            response = await client.get(url, headers=default_headers)
            response.raise_for_status()
            return response
    
    def _normalize_datetime(self, date_str: str, parsed_time=None) -> datetime:
        """Normalize various datetime formats"""
        if parsed_time:
            return datetime(*parsed_time[:6])
        
        # Try to parse common formats
        formats = [
            "%a, %d %b %Y %H:%M:%S %z",
            "%Y-%m-%dT%H:%M:%S%z",
            "%Y-%m-%dT%H:%M:%SZ",
            "%Y-%m-%d %H:%M:%S",
            "%d %b %Y %H:%M:%S",
        ]
        
        for fmt in formats:
            try:
                return datetime.strptime(date_str, fmt)
            except ValueError:
                continue
        
        return datetime.utcnow()


class RSSAggregator(BaseAggregator):
    """Generic RSS feed aggregator"""
    
    async def fetch_articles(self, max_articles: int = 50) -> List[Article]:
        """Fetch articles from RSS feed"""
        if not self.rss_url:
            logger.warning(f"No RSS URL for {self.name}")
            return []
        
        articles = []
        
        try:
            # Use requests for feedparser (synchronous)
            import requests
            response = requests.get(
                self.rss_url,
                headers={"User-Agent": "ObjectiveFi News Aggregator"},
                timeout=30
            )
            response.raise_for_status()
            
            feed = feedparser.parse(response.content)
            
            for entry in feed.entries[:max_articles]:
                try:
                    # Get publish date
                    published = self._normalize_datetime(
                        entry.get("published", ""),
                        entry.get("published_parsed")
                    )
                    
                    # Skip if too old
                    if not await self.is_recent(published):
                        continue
                    
                    # Get content
                    content = entry.get("content", [{}])[0].get("value", "") if entry.get("content") else ""
                    if not content:
                        content = entry.get("summary", "")
                    
                    # Clean content
                    soup = BeautifulSoup(content, "html.parser")
                    clean_content = soup.get_text(separator=" ", strip=True)
                    
                    article = Article(
                        url=entry.get("link", ""),
                        title=entry.get("title", "").strip(),
                        content=clean_content[:5000],
                        summary=entry.get("summary", "")[:500],
                        published_at=published,
                        source=self.name,
                        source_category=self.category,
                        bias_score=self.bias_score,
                        reliability=self.reliability,
                    )
                    
                    if article.url and article.title:
                        articles.append(article)
                
                except Exception as e:
                    logger.error(f"Error parsing entry from {self.name}: {e}")
                    continue
            
            logger.info(f"Fetched {len(articles)} articles from {self.name}")
            
        except Exception as e:
            logger.error(f"Error fetching {self.name}: {e}")
        
        return articles


class WebScraperAggregator(BaseAggregator):
    """Generic web scraper using requests + BeautifulSoup"""
    
    async def fetch_articles(self, max_articles: int = 50) -> List[Article]:
        """Implement in subclasses for specific sites"""
        return []


# Import specific aggregators
from src.sources.mainstream import (
    BloombergAggregator,
    CNBCAggregator,
    MarketWatchAggregator,
    ReutersAggregator,
    WSJAggregator,
    BBCAggregator,
    GuardianAggregator,
    CNNAggregator,
    FoxAggregator,
)
from src.sources.mainstream.extra_us import (
    BarronsAggregator,
    AxiosAggregator,
    BreitbartAggregator,
    PoliticoAggregator,
)
from src.sources.independent import (
    ProPublicaAggregator,
    InterceptAggregator,
)
from src.sources.alternative import (
    ZeroHedgeAggregator,
    HackerNewsAggregator,
)
from src.sources.europe import (
    ECBAggregator,
    HandelsblattAggregator,
    LesEchosAggregator,
    TelegraphAggregator,
    IndependentAggregator,
)
from src.sources.asia import (
    NikkeiAggregator,
    JapanTimesAggregator,
    SCMPAggregator,
    EconomicTimesAggregator,
    CNAAggregator,
    AFRAggregator,
)
from src.sources.latam import (
    MercoPressAggregator,
    LatinvexAggregator,
)


# Map source keys to aggregator classes
AGGREGATOR_MAP = {
    # US Sources
    "reuters": RSSAggregator,
    "ap": RSSAggregator,
    "bloomberg": BloombergAggregator,
    "wsj": WSJAggregator,
    "cnbc": CNBCAggregator,
    "marketwatch": MarketWatchAggregator,
    "barrons": BarronsAggregator,
    "axios": AxiosAggregator,
    "breitbart": BreitbartAggregator,
    "politico": PoliticoAggregator,
    "bbc": BBCAggregator,
    "guardian": GuardianAggregator,
    "cnn": CNNAggregator,
    "fox": FoxAggregator,
    "propublica": ProPublicaAggregator,
    "intercept": InterceptAggregator,
    "zerohedge": ZeroHedgeAggregator,
    "hackernews": HackerNewsAggregator,
    
    # UK/Europe Sources
    "telegraph": TelegraphAggregator,
    "independent": IndependentAggregator,
    "ecb": ECBAggregator,
    "handelsblatt": HandelsblattAggregator,
    "lesechos": LesEchosAggregator,
    
    # Asia Sources
    "nikkei_asia": NikkeiAggregator,
    "japantimes": JapanTimesAggregator,
    "scmp": SCMPAggregator,
    "economic_times": EconomicTimesAggregator,
    "cna": CNAAggregator,
    "afr": AFRAggregator,
    
    # Latin America Sources
    "mercopress": MercoPressAggregator,
    "latinvex": LatinvexAggregator,
    
    # Additional Sources (40+)
    "benzinga": RSSAggregator,
    "seeking_alpha": RSSAggregator,
    "markets_insider": RSSAggregator,
    "rttnews": RSSAggregator,
    "investopedia": RSSAggregator,
    "daily_kos": RSSAggregator,
    "mother_jones": RSSAggregator,
    "national_review": RSSAggregator,
    "newsmax": RSSAggregator,
    "euronews": RSSAggregator,
    "politico_eu": RSSAggregator,
    "cityam": RSSAggregator,
    "straits_times": RSSAggregator,
    "korea_herald": RSSAggregator,
    "livemint": RSSAggregator,
    "global_times": RSSAggregator,
    "daily_maverick": RSSAggregator,
    "al_monitor": RSSAggregator,
    "coindesk": RSSAggregator,
    "cointelegraph": RSSAggregator,
    "techcrunch": RSSAggregator,
    "wired": RSSAggregator,
    "globe_and_mail": RSSAggregator,
}


async def fetch_all_sources(max_per_source: int = None) -> Dict[str, List[Article]]:
    """Fetch articles from all enabled sources"""
    if max_per_source is None:
        max_per_source = settings.DEFAULT_MAX_ARTICLES_PER_SOURCE
    
    enabled_sources = get_enabled_sources()
    results = {}
    
    async def fetch_source(source_key: str):
        """Fetch from a single source"""
        config = enabled_sources[source_key]
        
        # Get appropriate aggregator class
        aggregator_class = AGGREGATOR_MAP.get(source_key, RSSAggregator)
        aggregator = aggregator_class(source_key)
        
        try:
            articles = await aggregator.fetch_articles(max_per_source)
            return source_key, articles
        except Exception as e:
            logger.error(f"Error fetching {source_key}: {e}")
            return source_key, []
    
    # Fetch all sources concurrently
    tasks = [fetch_source(key) for key in enabled_sources.keys()]
    
    for task in asyncio.as_completed(tasks):
        try:
            source_key, articles = await task
            results[source_key] = articles
        except Exception as e:
            logger.error(f"Task failed: {e}")
    
    # Log summary
    total = sum(len(v) for v in results.values())
    logger.info(f"Fetched {total} articles from {len(results)} sources")
    
    return results


def deduplicate_articles(articles: List[Article]) -> List[Article]:
    """Remove duplicate articles by URL"""
    seen_urls: Set[str] = set()
    unique = []
    
    for article in articles:
        # Normalize URL
        url = article.url.split("?")[0].rstrip("/").lower()
        if url not in seen_urls:
            seen_urls.add(url)
            unique.append(article)
    
    return unique