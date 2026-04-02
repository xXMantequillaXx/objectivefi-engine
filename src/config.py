"""Configuration management for ObjectiveFi Engine"""

import os
from pathlib import Path
from typing import List, Optional

from pydantic_settings import BaseSettings

# Base paths
BASE_DIR = Path(__file__).parent.parent
DATA_DIR = BASE_DIR / "data"
REPORTS_DIR = BASE_DIR / "reports"
CONFIG_DIR = BASE_DIR / "config"

# Ensure directories exist
DATA_DIR.mkdir(exist_ok=True)
REPORTS_DIR.mkdir(exist_ok=True)


class Settings(BaseSettings):
    """Application settings loaded from environment variables"""
    
    # Environment
    OBJECTIVEFI_ENV: str = "development"
    OBJECTIVEFI_LOG_LEVEL: str = "INFO"
    
    # Database
    DATABASE_URL: str = f"sqlite+aiosqlite:///{DATA_DIR}/objectivefi.db"
    
    # API Keys (optional for free tier operation)
    AP_API_KEY: Optional[str] = None
    ALPHAVANTAGE_API_KEY: Optional[str] = None
    CRYPTOCOMPARE_API_KEY: Optional[str] = None
    OPENAI_API_KEY: Optional[str] = None
    
    # Scheduling
    SCHEDULER_ENABLED: bool = True
    SCHEDULER_INTERVAL_HOURS: int = 1
    
    # API Server
    API_HOST: str = "0.0.0.0"
    API_PORT: int = 8080
    
    # Dashboard
    DASHBOARD_ENABLED: bool = True
    DASHBOARD_PORT: int = 8501
    
    # News Processing
    MAX_ARTICLES_PER_BATCH: int = 500
    ARTICLE_MAX_AGE_HOURS: int = 24
    DEFAULT_MAX_ARTICLES_PER_SOURCE: int = 50
    
    # NLP Configuration
    USE_LOCAL_MODELS: bool = True
    SPACY_MODEL: str = "en_core_web_sm"
    
    # Backtesting
    BACKTEST_INITIAL_CAPITAL: float = 100000.0
    BACKTEST_COMMISSION: float = 0.001  # 0.1%
    
    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"
        case_sensitive = True


# Global settings instance
settings = Settings()


# Source definitions with bias scores
# Bias: -2 (Far Left) to +2 (Far Right)
# Reliability: 1 (Low) to 5 (High)
# Priority: Free sources first, blocked/paid ones disabled

SOURCE_CONFIGS = {
    # ═══════════════════════════════════════════════════════════════
    # NORTH AMERICA - UNITED STATES
    # ═══════════════════════════════════════════════════════════════
    
    # Center/Mainstream US
    "marketwatch": {
        "name": "MarketWatch",
        "type": "financial",
        "base_url": "https://www.marketwatch.com",
        "rss_url": "https://feeds.content.dowjones.io/public/rss/RSS_MW_Markets",
        "bias_score": 0.0,
        "reliability": 4,
        "category": "mainstream",
        "region": "us",
        "enabled": True,
    },
    "cnbc": {
        "name": "CNBC",
        "type": "financial",
        "base_url": "https://www.cnbc.com/finance/",
        "rss_url": "https://www.cnbc.com/id/100003114/device/rss/rss.html",
        "bias_score": 0.0,
        "reliability": 4,
        "category": "mainstream",
        "region": "us",
        "enabled": True,
    },
    "barrons": {
        "name": "Barrons",
        "type": "financial",
        "base_url": "https://www.barrons.com",
        "rss_url": "https://feeds.barrons.com/barrons/investing",
        "bias_score": 0.0,
        "reliability": 4,
        "category": "mainstream",
        "region": "us",
        "enabled": True,
    },
    
    # Left-leaning US
    "cnn": {
        "name": "CNN Business",
        "type": "general",
        "base_url": "https://www.cnn.com/business",
        "rss_url": "http://rss.cnn.com/rss/money.rss",
        "bias_score": -0.4,
        "reliability": 3,
        "category": "mainstream",
        "region": "us",
        "enabled": True,
        "notes": "May have rate limiting",
    },
    "politico": {
        "name": "Politico",
        "type": "political",
        "base_url": "https://www.politico.com",
        "rss_url": "https://www.politico.com/rss/economy.xml",
        "bias_score": -0.3,
        "reliability": 4,
        "category": "mainstream",
        "region": "us",
        "enabled": True,
    },
    
    # Right-leaning US
    "fox": {
        "name": "Fox Business",
        "type": "general",
        "base_url": "https://www.foxbusiness.com",
        "rss_url": "https://moxie.foxbusiness.com/google-publisher/latest.xml",
        "bias_score": 0.5,
        "reliability": 3,
        "category": "mainstream",
        "region": "us",
        "enabled": True,
    },
    "breitbart": {
        "name": "Breitbart",
        "type": "alternative",
        "base_url": "https://www.breitbart.com",
        "rss_url": "https://feeds.feedburner.com/breitbart",
        "bias_score": 1.5,
        "reliability": 2,
        "category": "alternative",
        "region": "us",
        "enabled": True,
        "notes": "High bias, verify claims",
    },
    
    # Independent US
    "propublica": {
        "name": "ProPublica",
        "type": "investigative",
        "base_url": "https://www.propublica.org",
        "rss_url": "https://feeds.propublica.org/propublica/main",
        "bias_score": -0.8,
        "reliability": 4,
        "category": "independent",
        "region": "us",
        "enabled": True,
    },
    "intercept": {
        "name": "The Intercept",
        "type": "investigative",
        "base_url": "https://theintercept.com",
        "rss_url": "https://theintercept.com/feed/?lang=en",
        "bias_score": -1.2,
        "reliability": 3,
        "category": "independent",
        "region": "us",
        "enabled": True,
    },
    "axios": {
        "name": "Axios",
        "type": "general",
        "base_url": "https://www.axios.com",
        "rss_url": "https://api.axios.com/feed/news",
        "bias_score": -0.2,
        "reliability": 4,
        "category": "independent",
        "region": "us",
        "enabled": True,
    },
    
    # Alternative/Underground US
    "zerohedge": {
        "name": "ZeroHedge",
        "type": "alternative",
        "base_url": "https://www.zerohedge.com",
        "rss_url": "https://feeds.feedburner.com/zerohedge/feed",
        "bias_score": 1.2,
        "reliability": 2,
        "category": "alternative",
        "region": "us",
        "enabled": True,
        "notes": "High noise, occasional signal",
    },
    "substack_tech": {
        "name": "Substack (Tech/Biz)",
        "type": "alternative",
        "base_url": "https://substack.com",
        "rss_url": "https://rss.substack.com/feed/all?topic=technology",
        "bias_score": 0.0,
        "reliability": 3,
        "category": "alternative",
        "region": "us",
        "enabled": True,
    },
    "hackernews": {
        "name": "Hacker News",
        "type": "tech",
        "base_url": "https://news.ycombinator.com",
        "rss_url": "https://news.ycombinator.com/rss",
        "bias_score": 0.0,
        "reliability": 4,
        "category": "alternative",
        "region": "us",
        "enabled": True,
    },
    
    # ═══════════════════════════════════════════════════════════════
    # EUROPE - UNITED KINGDOM
    # ═══════════════════════════════════════════════════════════════
    
    # Center UK
    "bbc": {
        "name": "BBC Business",
        "type": "general",
        "base_url": "https://www.bbc.co.uk/news/business",
        "rss_url": "http://feeds.bbci.co.uk/news/business/rss.xml",
        "bias_score": -0.2,
        "reliability": 4,
        "category": "mainstream",
        "region": "uk",
        "enabled": True,
    },
    "telegraph": {
        "name": "Daily Telegraph",
        "type": "general",
        "base_url": "https://www.telegraph.co.uk",
        "rss_url": "https://www.telegraph.co.uk/money/rss.xml",
        "bias_score": 0.4,
        "reliability": 4,
        "category": "mainstream",
        "region": "uk",
        "enabled": True,
    },
    
    # Left UK
    "guardian": {
        "name": "The Guardian",
        "type": "general",
        "base_url": "https://www.theguardian.com/business",
        "rss_url": "https://www.theguardian.com/business/rss",
        "bias_score": -0.7,
        "reliability": 4,
        "category": "mainstream",
        "region": "uk",
        "enabled": True,
    },
    "independent": {
        "name": "The Independent",
        "type": "general",
        "base_url": "https://www.independent.co.uk",
        "rss_url": "http://www.independent.co.uk/news/business/rss",
        "bias_score": -0.5,
        "reliability": 4,
        "category": "mainstream",
        "region": "uk",
        "enabled": True,
    },
    
    # ═══════════════════════════════════════════════════════════════
    # EUROPE - CONTINENTAL
    # ═══════════════════════════════════════════════════════════════
    
    # EU Sources
    "ecb": {
        "name": "European Central Bank",
        "type": "official",
        "base_url": "https://www.ecb.europa.eu",
        "rss_url": "https://www.ecb.europa.eu/rss/press.html",
        "bias_score": 0.0,
        "reliability": 5,
        "category": "official",
        "region": "eu",
        "enabled": True,
    },
    "eurointelligence": {
        "name": "Euro Intelligence",
        "type": "financial",
        "base_url": "https://www.eurointelligence.com",
        "rss_url": "https://www.eurointelligence.com/feed",
        "bias_score": 0.0,
        "reliability": 4,
        "category": "mainstream",
        "region": "eu",
        "enabled": True,
    },
    "investing_europe": {
        "name": "Investing.com Europe",
        "type": "financial",
        "base_url": "https://www.investing.com/news/european-news",
        "rss_url": "https://www.investing.com/rss/news_301.rss",
        "bias_score": 0.0,
        "reliability": 4,
        "category": "mainstream",
        "region": "eu",
        "enabled": True,
    },
    
    # Germany
    "handelsblatt": {
        "name": "Handelsblatt",
        "type": "financial",
        "base_url": "https://www.handelsblatt.com",
        "rss_url": "https://www.handelsblatt.com/content/feed/2573434/2573438.xml",
        "bias_score": 0.1,
        "reliability": 4,
        "category": "mainstream",
        "region": "de",
        "enabled": True,
    },
    
    # France
    "lesechos": {
        "name": "Les Echos",
        "type": "financial",
        "base_url": "https://www.lesechos.fr",
        "rss_url": "https://www.lesechos.fr/rss/finance-marche.xml",
        "bias_score": 0.1,
        "reliability": 4,
        "category": "mainstream",
        "region": "fr",
        "enabled": True,
    },
    "lagarde": {
        "name": "La Tribune",
        "type": "financial",
        "base_url": "https://www.latribune.fr",
        "rss_url": "https://www.latribune.fr/rss/finance.rss",
        "bias_score": 0.2,
        "reliability": 4,
        "category": "mainstream",
        "region": "fr",
        "enabled": True,
    },
    
    # ═══════════════════════════════════════════════════════════════
    # ASIA PACIFIC
    # ═══════════════════════════════════════════════════════════════
    
    # Japan
    "nikkei_asia": {
        "name": "Nikkei Asia",
        "type": "financial",
        "base_url": "https://asia.nikkei.com",
        "rss_url": "https://asia.nikkei.com/rss",
        "bias_score": 0.0,
        "reliability": 4,
        "category": "mainstream",
        "region": "jp",
        "enabled": True,
    },
    "japantimes": {
        "name": "Japan Times",
        "type": "general",
        "base_url": "https://www.japantimes.co.jp",
        "rss_url": "https://www.japantimes.co.jp/feed/",
        "bias_score": -0.1,
        "reliability": 4,
        "category": "mainstream",
        "region": "jp",
        "enabled": True,
    },
    
    # China/Hong Kong
    "scmp": {
        "name": "South China Morning Post",
        "type": "general",
        "base_url": "https://www.scmp.com",
        "rss_url": "https://www.scmp.com/rss/business",
        "bias_score": 0.2,
        "reliability": 4,
        "category": "mainstream",
        "region": "cn",
        "enabled": True,
    },
    "caixin": {
        "name": "Caixin Global",
        "type": "financial",
        "base_url": "https://www.caixinglobal.com",
        "rss_url": "https://www.caixinglobal.com/feed/",
        "bias_score": 0.0,
        "reliability": 4,
        "category": "mainstream",
        "region": "cn",
        "enabled": True,
    },
    
    # India
    "economic_times": {
        "name": "Economic Times India",
        "type": "financial",
        "base_url": "https://economictimes.indiatimes.com",
        "rss_url": "https://economictimes.indiatimes.com/rssfeedsdefault.cms",
        "bias_score": 0.0,
        "reliability": 4,
        "category": "mainstream",
        "region": "in",
        "enabled": True,
    },
    "business_standard": {
        "name": "Business Standard",
        "type": "financial",
        "base_url": "https://www.business-standard.com",
        "rss_url": "https://www.business-standard.com/rss/business.xml",
        "bias_score": 0.0,
        "reliability": 4,
        "category": "mainstream",
        "region": "in",
        "enabled": True,
    },
    
    # Australia
    "afr": {
        "name": "Australian Financial Review",
        "type": "financial",
        "base_url": "https://www.afr.com",
        "rss_url": "https://www.afr.com/rss/markets.xml",
        "bias_score": 0.1,
        "reliability": 4,
        "category": "mainstream",
        "region": "au",
        "enabled": True,
    },
    
    # Southeast Asia
    "cna": {
        "name": "Channel News Asia",
        "type": "general",
        "base_url": "https://www.channelnewsasia.com",
        "rss_url": "https://www.channelnewsasia.com/rss/business",
        "bias_score": 0.0,
        "reliability": 4,
        "category": "mainstream",
        "region": "sg",
        "enabled": True,
    },
    "bangkok_post": {
        "name": "Bangkok Post",
        "type": "general",
        "base_url": "https://www.bangkokpost.com",
        "rss_url": "https://www.bangkokpost.com/rss/data/business.xml",
        "bias_score": 0.0,
        "reliability": 3,
        "category": "mainstream",
        "region": "th",
        "enabled": True,
    },
    
    # ═══════════════════════════════════════════════════════════════
    # LATIN AMERICA
    # ═══════════════════════════════════════════════════════════════
    
    "mercopress": {
        "name": "MercoPress",
        "type": "general",
        "base_url": "https://en.mercopress.com",
        "rss_url": "https://en.mercopress.com/rss/",
        "bias_score": -0.2,
        "reliability": 3,
        "category": "independent",
        "region": "latam",
        "enabled": True,
    },
    "latinvex": {
        "name": "Latinvex",
        "type": "financial",
        "base_url": "https://latinvex.com",
        "rss_url": "https://latinvex.com/latinvex-rss/",
        "bias_score": 0.0,
        "reliability": 3,
        "category": "mainstream",
        "region": "latam",
        "enabled": True,
    },
    
    # ═══════════════════════════════════════════════════════════════
    # ADDITIONAL SOURCES - EXPANDED COVERAGE (40+ New Sources)
    # ═══════════════════════════════════════════════════════════════
    
    "benzinga": {
        "name": "Benzinga",
        "type": "financial",
        "base_url": "https://www.benzinga.com",
        "rss_url": "http://feeds2.benzinga.com/",
        "bias_score": 0.0,
        "reliability": 3,
        "category": "mainstream",
        "region": "us",
        "enabled": True,
    },
    "seeking_alpha": {
        "name": "Seeking Alpha",
        "type": "financial",
        "base_url": "https://seekingalpha.com",
        "rss_url": "https://seekingalpha.com/feed/",
        "bias_score": 0.1,
        "reliability": 3,
        "category": "mainstream",
        "region": "us",
        "enabled": True,
    },
    "markets_insider": {
        "name": "Markets Insider",
        "type": "financial",
        "base_url": "https://markets.businessinsider.com",
        "rss_url": "https://markets.businessinsider.com/rss/news",
        "bias_score": 0.0,
        "reliability": 3,
        "category": "mainstream",
        "region": "us",
        "enabled": True,
    },
    "rttnews": {
        "name": "RTTNews",
        "type": "financial",
        "base_url": "https://www.rttnews.com",
        "rss_url": "https://www.rttnews.com/rss/RSSArticleList.aspx",
        "bias_score": 0.0,
        "reliability": 4,
        "category": "mainstream",
        "region": "us",
        "enabled": True,
    },
    "investopedia": {
        "name": "Investopedia",
        "type": "financial_education",
        "base_url": "https://www.investopedia.com",
        "rss_url": "https://www.investopedia.com/feed/",
        "bias_score": 0.0,
        "reliability": 4,
        "category": "mainstream",
        "region": "us",
        "enabled": True,
    },
    "daily_kos": {
        "name": "Daily Kos",
        "type": "political",
        "base_url": "https://www.dailykos.com",
        "rss_url": "https://www.dailykos.com/rss/",
        "bias_score": -1.5,
        "reliability": 2,
        "category": "alternative",
        "region": "us",
        "enabled": True,
    },
    "mother_jones": {
        "name": "Mother Jones",
        "type": "investigative",
        "base_url": "https://www.motherjones.com",
        "rss_url": "https://www.motherjones.com/feed/",
        "bias_score": -1.3,
        "reliability": 3,
        "category": "independent",
        "region": "us",
        "enabled": True,
    },
    "national_review": {
        "name": "National Review",
        "type": "political",
        "base_url": "https://www.nationalreview.com",
        "rss_url": "https://www.nationalreview.com/feed/",
        "bias_score": 1.0,
        "reliability": 3,
        "category": "mainstream",
        "region": "us",
        "enabled": True,
    },
    "newsmax": {
        "name": "Newsmax",
        "type": "general",
        "base_url": "https://www.newsmax.com",
        "rss_url": "https://www.newsmax.com/rss/",
        "bias_score": 1.1,
        "reliability": 2,
        "category": "mainstream",
        "region": "us",
        "enabled": True,
    },
    "euronews": {
        "name": "Euronews",
        "type": "general",
        "base_url": "https://www.euronews.com",
        "rss_url": "https://www.euronews.com/rss",
        "bias_score": 0.0,
        "reliability": 4,
        "category": "mainstream",
        "region": "eu",
        "enabled": True,
    },
    "politico_eu": {
        "name": "Politico Europe",
        "type": "political",
        "base_url": "https://www.politico.eu",
        "rss_url": "https://www.politico.eu/feed/",
        "bias_score": -0.2,
        "reliability": 4,
        "category": "mainstream",
        "region": "eu",
        "enabled": True,
    },
    "cityam": {
        "name": "City AM",
        "type": "financial",
        "base_url": "https://www.cityam.com",
        "rss_url": "https://www.cityam.com/feed/",
        "bias_score": 0.2,
        "reliability": 3,
        "category": "mainstream",
        "region": "uk",
        "enabled": True,
    },
    "straits_times": {
        "name": "Straits Times",
        "type": "general",
        "base_url": "https://www.straitstimes.com",
        "rss_url": "https://www.straitstimes.com/feed/",
        "bias_score": 0.1,
        "reliability": 4,
        "category": "mainstream",
        "region": "sg",
        "enabled": True,
    },
    "korea_herald": {
        "name": "Korea Herald",
        "type": "general",
        "base_url": "http://www.koreaherald.com",
        "rss_url": "http://www.koreaherald.com/rss/",
        "bias_score": 0.0,
        "reliability": 3,
        "category": "mainstream",
        "region": "kr",
        "enabled": True,
    },
    "livemint": {
        "name": "Livemint India",
        "type": "financial",
        "base_url": "https://www.livemint.com",
        "rss_url": "https://www.livemint.com/rss/",
        "bias_score": 0.0,
        "reliability": 4,
        "category": "mainstream",
        "region": "in",
        "enabled": True,
    },
    "global_times": {
        "name": "Global Times (China)",
        "type": "general",
        "base_url": "https://www.globaltimes.cn",
        "rss_url": "https://www.globaltimes.cn/rss/",
        "bias_score": 0.5,
        "reliability": 2,
        "category": "mainstream",
        "region": "cn",
        "enabled": True,
    },
    "daily_maverick": {
        "name": "Daily Maverick",
        "type": "general",
        "base_url": "https://www.dailymaverick.co.za",
        "rss_url": "https://www.dailymaverick.co.za/rss/",
        "bias_score": -0.3,
        "reliability": 3,
        "category": "independent",
        "region": "za",
        "enabled": True,
    },
    "al_monitor": {
        "name": "Al-Monitor",
        "type": "general",
        "base_url": "https://www.al-monitor.com",
        "rss_url": "https://www.al-monitor.com/rss",
        "bias_score": -0.3,
        "reliability": 3,
        "category": "independent",
        "region": "me",
        "enabled": True,
    },
    "coindesk": {
        "name": "CoinDesk",
        "type": "crypto",
        "base_url": "https://www.coindesk.com",
        "rss_url": "https://www.coindesk.com/feed/",
        "bias_score": 0.0,
        "reliability": 3,
        "category": "mainstream",
        "region": "us",
        "enabled": True,
    },
    "cointelegraph": {
        "name": "Cointelegraph",
        "type": "crypto",
        "base_url": "https://cointelegraph.com",
        "rss_url": "https://cointelegraph.com/rss",
        "bias_score": 0.0,
        "reliability": 3,
        "category": "mainstream",
        "region": "us",
        "enabled": True,
    },
    "techcrunch": {
        "name": "TechCrunch",
        "type": "tech",
        "base_url": "https://techcrunch.com",
        "rss_url": "https://techcrunch.com/feed/",
        "bias_score": -0.2,
        "reliability": 4,
        "category": "mainstream",
        "region": "us",
        "enabled": True,
    },
    "wired": {
        "name": "Wired",
        "type": "tech",
        "base_url": "https://www.wired.com",
        "rss_url": "https://www.wired.com/feed/",
        "bias_score": -0.3,
        "reliability": 4,
        "category": "mainstream",
        "region": "us",
        "enabled": True,
    },
    "globe_and_mail": {
        "name": "Globe and Mail",
        "type": "general",
        "base_url": "https://www.theglobeandmail.com",
        "rss_url": "https://www.theglobeandmail.com/feed/",
        "bias_score": -0.1,
        "reliability": 4,
        "category": "mainstream",
        "region": "ca",
        "enabled": True,
    },
    
    # ═══════════════════════════════════════════════════════════════
    # BLOCKED/PAYWALL - DISABLED
    # ═══════════════════════════════════════════════════════════════
    
    "reuters_disabled": {
        "name": "Reuters (Blocked)",
        "type": "wire",
        "base_url": "https://www.reuters.com",
        "rss_url": "https://www.reutersagency.com/feed/",
        "bias_score": 0.0,
        "reliability": 5,
        "category": "mainstream",
        "region": "us",
        "enabled": False,
        "notes": "RSS blocked - requires alternative access",
    },
    "bloomberg_disabled": {
        "name": "Bloomberg (Paywall)",
        "type": "financial",
        "base_url": "https://www.bloomberg.com",
        "rss_url": "https://www.bloomberg.com/feeds/markets",
        "bias_score": 0.0,
        "reliability": 5,
        "category": "mainstream",
        "region": "us",
        "enabled": False,
        "notes": "Paywall - limited free articles",
    },
    "wsj_disabled": {
        "name": "Wall Street Journal (Paywall)",
        "type": "financial",
        "base_url": "https://www.wsj.com",
        "rss_url": "https://feeds.a.dj.com/rss/WSJcomUSBusiness.xml",
        "bias_score": 0.4,
        "reliability": 5,
        "category": "mainstream",
        "region": "us",
        "enabled": False,
        "notes": "Paywall - pay for quality",
    },
    "ft_disabled": {
        "name": "Financial Times (Paywall)",
        "type": "financial",
        "base_url": "https://www.ft.com",
        "rss_url": "https://www.ft.com/rss",
        "bias_score": -0.1,
        "reliability": 5,
        "category": "mainstream",
        "region": "uk",
        "enabled": False,
        "notes": "Paywall - premium content",
    },
}


def get_enabled_sources() -> dict:
    """Return only enabled sources"""
    return {k: v for k, v in SOURCE_CONFIGS.items() if v.get("enabled", True)}


def get_sources_by_region() -> dict:
    """Group sources by region"""
    regions = {}
    for key, config in get_enabled_sources().items():
        region = config.get("region", "unknown")
        if region not in regions:
            regions[region] = []
        regions[region].append(key)
    return regions


def get_sources_by_bias() -> dict:
    """Group sources by political bias"""
    sources = get_enabled_sources()
    return {
        "far_left": [k for k, v in sources.items() if v["bias_score"] <= -1.0],
        "left": [k for k, v in sources.items() if -1.0 < v["bias_score"] <= -0.4],
        "center_left": [k for k, v in sources.items() if -0.4 < v["bias_score"] < 0],
        "center": [k for k, v in sources.items() if v["bias_score"] == 0.0],
        "center_right": [k for k, v in sources.items() if 0 < v["bias_score"] < 0.4],
        "right": [k for k, v in sources.items() if 0.4 <= v["bias_score"] < 1.0],
        "far_right": [k for k, v in sources.items() if v["bias_score"] >= 1.0],
    }


def get_global_coverage_stats() -> dict:
    """Get statistics on global coverage"""
    enabled = get_enabled_sources()
    regions = get_sources_by_region()
    bias = get_sources_by_bias()
    
    return {
        "total_sources": len(enabled),
        "by_region": {r: len(s) for r, s in regions.items()},
        "by_bias": {b: len(s) for b, s in bias.items()},
        "regions_covered": list(regions.keys()),
        "political_spectrum": "full",  # -1.2 to +1.5
    }


# Asset class configurations
ASSET_CLASSES = {
    "stocks": {
        "indicators": ["close", "volume", "change_percent"],
        "data_sources": ["yfinance", "alphavantage"],
        "volatility_metric": "atr",
    },
    "crypto": {
        "indicators": ["close", "volume", "market_cap"],
        "data_sources": ["cryptocompare", "yfinance"],
        "volatility_metric": "daily_range",
    },
    "forex": {
        "indicators": ["rate", "change_percent"],
        "data_sources": ["alphavantage"],
        "volatility_metric": "daily_range",
    },
    "commodities": {
        "indicators": ["close", "volume"],
        "data_sources": ["yfinance"],
        "volatility_metric": "atr",
    },
}


# Thematic keywords for classification
THEMES = {
    "earnings": ["earnings", "quarterly", "revenue", "profit", "eps", "beats", "misses"],
    "merger_acquisition": ["merger", "acquisition", "merging", "acquires", "buys", "takeover", "deal", "mergers"],
    "ipo": ["ipo", "initial public offering", "going public", "public debut"],
    "funding": ["funding", "raises", "investment", "venture capital", "series", "valuation"],
    "layoffs": ["layoffs", "cuts jobs", "job cuts", "redundancies", "workforce reduction"],
    "crypto": ["bitcoin", "ethereum", "crypto", "blockchain", "cryptocurrency", "btc", "eth"],
    "ai": ["artificial intelligence", "ai", "machine learning", "openai", "chatgpt", "llm"],
    "macro": ["fed", "federal reserve", "interest rates", "inflation", "gdp", "employment", "unemployment"],
    "regulation": ["sec", "regulation", "compliance", "lawsuit", "investigation", "fine", "settlement"],
    "trade_war": ["tariff", "trade war", "sanctions", "embargo", "trade deal"],
    "geopolitics": ["war", "conflict", "election", "brexit", "nato", "eu", "political"],
    "energy": ["oil", "gas", "energy", "opec", "renewable", "solar", "wind", "petroleum"],
}

# Specialized themes for STEM, War, Vatican, Middle East, Commodities
SPECIALIZED_THEMES = {
    "iran_war": ["iran", "israel", "gaza", "hormuz", "missile", "strike", "attack", "war", "middle east conflict"],
    "vatican": ["vatican", "pope", "catholic", "holy see", "church", "cardinal", "bishops"],
    "oil_gas": ["oil", "gas", "petroleum", "opec", "barrel", "crude", "brent", "wti", "natural gas"],
    "gold_metals": ["gold", "silver", "platinum", "palladium", "precious metals", "bullion", "treasury"],
    "nuclear": ["nuclear", "uranium", "reactor", "enrichment", "iran nuclear", "atomic"],
    "stem_science": ["science", "research", "study", "experiment", "laboratory", "engineer", "technology", "ai", "quantum"],
}

# Merge specialized themes
THEMES.update(SPECIALIZED_THEMES)


# ═══════════════════════════════════════════════════════════════
# SPECIALIZED SOURCES IMPORT (STEM, War, Vatican, Middle East, Commodities, Press Releases)
# ═══════════════════════════════════════════════════════════════


# ═══════════════════════════════════════════════════════════════
# SPECIALIZED SOURCES ADDED DIRECTLY (STEM, War, Vatican, Middle East, Commodities, Press Releases)
# ═══════════════════════════════════════════════════════════════

# STEM Sources
SOURCE_CONFIGS["nature"] = {"name": "Nature", "type": "stem", "base_url": "https://www.nature.com", "rss_url": "https://feeds.nature.com/nature/rss/current", "bias_score": 0.0, "reliability": 5, "category": "stem", "region": "us", "enabled": True}
SOURCE_CONFIGS["science_daily"] = {"name": "Science Daily", "type": "stem", "base_url": "https://www.sciencedaily.com", "rss_url": "https://www.sciencedaily.com/rss/all.xml", "bias_score": 0.0, "reliability": 4, "category": "stem", "region": "us", "enabled": True}
SOURCE_CONFIGS["phys_org"] = {"name": "Phys.org", "type": "stem", "base_url": "https://phys.org", "rss_url": "https://phys.org/rss-feed/", "bias_score": 0.0, "reliability": 4, "category": "stem", "region": "us", "enabled": True}
SOURCE_CONFIGS["mit_tech_review"] = {"name": "MIT Technology Review", "type": "stem", "base_url": "https://www.technologyreview.com", "rss_url": "https://www.technologyreview.com/feed/", "bias_score": -0.2, "reliability": 5, "category": "stem", "region": "us", "enabled": True}
SOURCE_CONFIGS["ieee_spectrum"] = {"name": "IEEE Spectrum", "type": "stem", "base_url": "https://spectrum.ieee.org", "rss_url": "https://spectrum.ieee.org/rss/", "bias_score": 0.0, "reliability": 5, "category": "stem", "region": "us", "enabled": True}

# Politics & International Relations
SOURCE_CONFIGS["foreign_policy"] = {"name": "Foreign Policy", "type": "politics", "base_url": "https://foreignpolicy.com", "rss_url": "https://foreignpolicy.com/feed/", "bias_score": -0.3, "reliability": 4, "category": "politics", "region": "us", "enabled": True}
SOURCE_CONFIGS["cfr"] = {"name": "Council on Foreign Relations", "type": "politics", "base_url": "https://www.cfr.org", "rss_url": "https://www.cfr.org/rss", "bias_score": 0.0, "reliability": 5, "category": "politics", "region": "us", "enabled": True}
SOURCE_CONFIGS["carnegie_endowment"] = {"name": "Carnegie Endowment", "type": "politics", "base_url": "https://carnegieendowment.org", "rss_url": "https://carnegieendowment.org/rss", "bias_score": -0.2, "reliability": 5, "category": "politics", "region": "us", "enabled": True}
SOURCE_CONFIGS["brookings"] = {"name": "Brookings Institution", "type": "politics", "base_url": "https://www.brookings.edu", "rss_url": "https://www.brookings.edu/feed/", "bias_score": -0.3, "reliability": 5, "category": "politics", "region": "us", "enabled": True}
SOURCE_CONFIGS["the_diplomat"] = {"name": "The Diplomat", "type": "politics", "base_url": "https://thediplomat.com", "rss_url": "https://thediplomat.com/feed/", "bias_score": -0.2, "reliability": 4, "category": "politics", "region": "us", "enabled": True}
SOURCE_CONFIGS["national_interest"] = {"name": "National Interest", "type": "politics", "base_url": "https://nationalinterest.org", "rss_url": "https://nationalinterest.org/rss", "bias_score": 0.4, "reliability": 3, "category": "politics", "region": "us", "enabled": True}

# War Coverage
SOURCE_CONFIGS["isw"] = {"name": "Institute for Study of War", "type": "war", "base_url": "https://www.understandingwar.org", "rss_url": "https://www.understandingwar.org/rss.xml", "bias_score": 0.0, "reliability": 4, "category": "war", "region": "us", "enabled": True}
SOURCE_CONFIGS["defense_news"] = {"name": "Defense News", "type": "war", "base_url": "https://www.defensenews.com", "rss_url": "https://www.defensenews.com/arc/outboundfeeds/rss/", "bias_score": 0.0, "reliability": 4, "category": "war", "region": "us", "enabled": True}
SOURCE_CONFIGS["war_on_the_rocks"] = {"name": "War on the Rocks", "type": "war", "base_url": "https://warontherocks.com", "rss_url": "https://warontherocks.com/feed/", "bias_score": 0.0, "reliability": 4, "category": "war", "region": "us", "enabled": True}
SOURCE_CONFIGS["military_com"] = {"name": "Military.com", "type": "war", "base_url": "https://www.military.com", "rss_url": "https://www.military.com/rss", "bias_score": 0.0, "reliability": 4, "category": "war", "region": "us", "enabled": True}
SOURCE_CONFIGS["task_purpose"] = {"name": "Task & Purpose", "type": "war", "base_url": "https://taskandpurpose.com", "rss_url": "https://taskandpurpose.com/feed/", "bias_score": -0.2, "reliability": 3, "category": "war", "region": "us", "enabled": True}

# Vatican & Religious
SOURCE_CONFIGS["vatican_news"] = {"name": "Vatican News", "type": "religion", "base_url": "https://www.vaticannews.va", "rss_url": "https://www.vaticannews.va/en/rss.xml", "bias_score": 0.0, "reliability": 5, "category": "religion", "region": "va", "enabled": True}
SOURCE_CONFIGS["cna_catholic"] = {"name": "Catholic News Agency", "type": "religion", "base_url": "https://www.catholicnewsagency.com", "rss_url": "https://www.catholicnewsagency.com/rss", "bias_score": 0.3, "reliability": 4, "category": "religion", "region": "us", "enabled": True}
SOURCE_CONFIGS["crux"] = {"name": "Crux", "type": "religion", "base_url": "https://cruxnow.com", "rss_url": "https://cruxnow.com/feed/", "bias_score": 0.0, "reliability": 4, "category": "religion", "region": "us", "enabled": True}

# Middle East
SOURCE_CONFIGS["al_jazeera"] = {"name": "Al Jazeera", "type": "middle_east", "base_url": "https://www.aljazeera.com", "rss_url": "https://www.aljazeera.com/rss", "bias_score": -0.4, "reliability": 3, "category": "middle_east", "region": "qa", "enabled": True}
SOURCE_CONFIGS["al_arabiya"] = {"name": "Al Arabiya", "type": "middle_east", "base_url": "https://www.alarabiya.net", "rss_url": "https://www.alarabiya.net/rss", "bias_score": 0.3, "reliability": 3, "category": "middle_east", "region": "ae", "enabled": True}
SOURCE_CONFIGS["middle_east_eye"] = {"name": "Middle East Eye", "type": "middle_east", "base_url": "https://www.middleeasteye.net", "rss_url": "https://www.middleeasteye.net/rss", "bias_score": -0.5, "reliability": 3, "category": "middle_east", "region": "uk", "enabled": True}
SOURCE_CONFIGS["times_of_israel"] = {"name": "Times of Israel", "type": "middle_east", "base_url": "https://www.timesofisrael.com", "rss_url": "https://www.timesofisrael.com/feed/", "bias_score": 0.2, "reliability": 4, "category": "middle_east", "region": "il", "enabled": True}
SOURCE_CONFIGS["jerusalem_post"] = {"name": "Jerusalem Post", "type": "middle_east", "base_url": "https://www.jpost.com", "rss_url": "https://www.jpost.com/rss", "bias_score": 0.4, "reliability": 4, "category": "middle_east", "region": "il", "enabled": True}
SOURCE_CONFIGS["memri"] = {"name": "MEMRI", "type": "middle_east", "base_url": "https://www.memri.org", "rss_url": "https://www.memri.org/rss", "bias_score": 0.5, "reliability": 3, "category": "middle_east", "region": "us", "enabled": True}
SOURCE_CONFIGS["haaretz"] = {"name": "Haaretz", "type": "middle_east", "base_url": "https://www.haaretz.com", "rss_url": "https://www.haaretz.com/rss", "bias_score": -0.5, "reliability": 4, "category": "middle_east", "region": "il", "enabled": True}

# Oil, Gas, Energy, Commodities
SOURCE_CONFIGS["oilprice"] = {"name": "OilPrice.com", "type": "commodities", "base_url": "https://oilprice.com", "rss_url": "https://oilprice.com/rss/", "bias_score": 0.0, "reliability": 3, "category": "commodities", "region": "us", "enabled": True}
SOURCE_CONFIGS["world_oil"] = {"name": "World Oil", "type": "commodities", "base_url": "https://www.worldoil.com", "rss_url": "https://www.worldoil.com/rss", "bias_score": 0.0, "reliability": 4, "category": "commodities", "region": "us", "enabled": True}
SOURCE_CONFIGS["rigzone"] = {"name": "Rigzone", "type": "commodities", "base_url": "https://www.rigzone.com", "rss_url": "https://www.rigzone.com/rss", "bias_score": 0.0, "reliability": 3, "category": "commodities", "region": "us", "enabled": True}
SOURCE_CONFIGS["natural_gas_intel"] = {"name": "Natural Gas Intelligence", "type": "commodities", "base_url": "https://www.naturalgasintel.com", "rss_url": "https://www.naturalgasintel.com/feed/", "bias_score": 0.0, "reliability": 4, "category": "commodities", "region": "us", "enabled": True}

# Gold & Metals
SOURCE_CONFIGS["kitco"] = {"name": "Kitco", "type": "metals", "base_url": "https://www.kitco.com", "rss_url": "https://www.kitco.com/rss/", "bias_score": 0.0, "reliability": 4, "category": "metals", "region": "us", "enabled": True}
SOURCE_CONFIGS["gold_org"] = {"name": "World Gold Council", "type": "metals", "base_url": "https://www.gold.org", "rss_url": "https://www.gold.org/rss", "bias_score": 0.0, "reliability": 5, "category": "metals", "region": "us", "enabled": True}
SOURCE_CONFIGS["mining_com"] = {"name": "Mining.com", "type": "metals", "base_url": "https://www.mining.com", "rss_url": "https://www.mining.com/feed/", "bias_score": 0.0, "reliability": 3, "category": "metals", "region": "us", "enabled": True}

# Press Releases
SOURCE_CONFIGS["pr_newswire"] = {"name": "PR Newswire", "type": "press_release", "base_url": "https://www.prnewswire.com", "rss_url": "https://www.prnewswire.com/rss/", "bias_score": 0.0, "reliability": 3, "category": "press_release", "region": "us", "enabled": True}
SOURCE_CONFIGS["business_wire"] = {"name": "Business Wire", "type": "press_release", "base_url": "https://www.businesswire.com", "rss_url": "https://www.businesswire.com/rss/", "bias_score": 0.0, "reliability": 3, "category": "press_release", "region": "us", "enabled": True}
SOURCE_CONFIGS["globe_newswire"] = {"name": "Globe Newswire", "type": "press_release", "base_url": "https://www.globenewswire.com", "rss_url": "https://www.globenewswire.com/rss/", "bias_score": 0.0, "reliability": 3, "category": "press_release", "region": "us", "enabled": True}
