"""FREE Market Data Client - NO API KEYS REQUIRED

All providers listed here work WITHOUT API keys:
- Yahoo Finance: Stocks, indices, commodities, crypto
- CoinGecko: Cryptocurrency (backup for crypto)
- Frankfurter API: Forex rates (ECB official rates)

100% FREE. No registration. No keys. No limits (within reason).
"""

import asyncio
from datetime import datetime, timedelta
from typing import Optional
from dataclasses import dataclass, field
import logging

logger = logging.getLogger(__name__)


@dataclass
class FreeMarketQuote:
    """Standardized market quote - completely free data"""
    symbol: str
    asset_type: str  # stock|crypto|forex|commodity|index
    price: float
    change_24h: float = 0
    change_percent_24h: float = 0
    volume_24h: Optional[float] = None
    market_cap: Optional[float] = None
    timestamp: datetime = field(default_factory=datetime.now)
    source: str = "unknown"


class FreeMarketDataClient:
    """100% FREE market data - no API keys needed EVER
    
    Data Sources:
    -----------
    1. Yahoo Finance (stocks, indices, commodities, some crypto)
       - yfinance library scrapes Yahoo Finance
       - Completely free, no registration
       - Works for all Yahoo Finance markets
       
    2. CoinGecko (crypto specialist)
       - Public API, no key required
       - Rate limit: ~50 calls/minute
       - Free tier: Very generous
       
    3. Frankfurter API (forex)
       - European Central Bank rates
       - 100% free, no registration
       - Updated daily
       
    Coverage:
    ---------
    ✅ Stocks: All Yahoo Finance tickers (50,000+)
    ✅ Crypto: Top 100 coins
    ✅ Forex: 32 major pairs
    ✅ Commodities: Gold, Silver, Oil, Gas
    ✅ Indices: Global benchmarks
    
    NO API KEYS. NO REGISTRATION. 100% FREE.
    """
    
    def __init__(self):
        from .providers.yahoo import YahooFinanceProvider
        from .providers.coingecko import CoinGeckoProvider
        from .providers.forex import ForexProvider
        
        self.providers = {
            "yahoo": YahooFinanceProvider(),
            "coingecko": CoinGeckoProvider(),
            "forex": ForexProvider(),
        }
        
        logger.info("✅ FreeMarketDataClient initialized - NO API KEYS NEEDED")
    
    # ═════════════════════════════════════════════════════════════════
    # STOCKS - Yahoo Finance (FREE)
    # ═════════════════════════════════════════════════════════════════
    
    async def get_stock(self, symbol: str) -> Optional[FreeMarketQuote]:
        """Get stock price - FREE via Yahoo Finance
        
        Examples: "AAPL", "MSFT", "TSLA", "AMZN"
        """
        try:
            yahoo = self.providers["yahoo"]
            quote = await yahoo.get_stock_quote(symbol)
            if quote:
                return self._convert_to_free_quote(quote)
            return None
        except Exception as e:
            logger.error(f"Failed to fetch {symbol}: {e}")
            return None
    
    async def get_stocks(self, symbols: list[str]) -> dict[str, FreeMarketQuote]:
        """Get multiple stocks at once - FREE"""
        try:
            yahoo = self.providers["yahoo"]
            quotes = await yahoo.get_multiple_quotes(symbols)
            return {k: self._convert_to_free_quote(v) for k, v in quotes.items()}
        except Exception as e:
            logger.error(f"Failed to fetch stocks: {e}")
            return {}
    
    # ═════════════════════════════════════════════════════════════════
    # CRYPTO - CoinGecko (FREE)
    # ═════════════════════════════════════════════════════════════════
    
    async def get_crypto(self, symbol: str) -> Optional[FreeMarketQuote]:
        """Get crypto price - FREE via CoinGecko
        
        Examples: "BTC", "ETH", "SOL", "ADA", "DOT", "AVAX"
        """
        try:
            coingecko = self.providers["coingecko"]
            quote = await coingecko.get_crypto_quote(symbol)
            if quote:
                return self._convert_to_free_quote(quote)
            return None
        except Exception as e:
            logger.error(f"Failed to fetch {symbol}: {e}")
            return None
    
    async def get_cryptos(self, symbols: list[str]) -> dict[str, FreeMarketQuote]:
        """Get multiple cryptos - FREE"""
        try:
            coingecko = self.providers["coingecko"]
            quotes = await coingecko.get_multiple_crypto(symbols)
            return {k: self._convert_to_free_quote(v) for k, v in quotes.items()}
        except Exception as e:
            logger.error(f"Failed to fetch cryptos: {e}")
            return {}
    
    # ═════════════════════════════════════════════════════════════════
    # FOREX - Frankfurter API (FREE)
    # ═════════════════════════════════════════════════════════════════
    
    async def get_forex(self, base: str, quote: str) -> Optional[FreeMarketQuote]:
        """Get forex rate - FREE via Frankfurter API (ECB rates)
        
        Examples: ("EUR", "USD"), ("GBP", "USD"), ("USD", "JPY")
        """
        try:
            forex = self.providers["forex"]
            result = await forex.get_quote(base, quote)
            if result:
                return self._convert_to_free_quote(result)
            return None
        except Exception as e:
            logger.error(f"Failed to fetch {base}/{quote}: {e}")
            return None
    
    async def get_forex_batch(self, base: str, quotes: list[str]) -> dict[str, float]:
        """Get multiple forex rates against base currency - FREE
        
        Example: get_forex_batch("USD", ["EUR", "GBP", "JPY"])
        Returns: {"EUR": 0.85, "GBP": 0.73, "JPY": 110.5}
        """
        try:
            forex = self.providers["forex"]
            return await forex.get_multiple_rates(base, quotes)
        except Exception as e:
            logger.error(f"Failed to fetch forex batch: {e}")
            return {}
    
    # ═════════════════════════════════════════════════════════════════
    # COMMODITIES - Yahoo Finance (FREE)
    # ═════════════════════════════════════════════════════════════════
    
    async def get_commodity(self, symbol: str) -> Optional[FreeMarketQuote]:
        """Get commodity price - FREE via Yahoo Finance
        
        Symbols:
        - Gold: "GC=F"
        - Silver: "SI=F"
        - Platinum: "PL=F"
        - Palladium: "PA=F"
        - WTI Oil: "CL=F"
        - Brent Oil: "BZ=F"
        - Natural Gas: "NG=F"
        """
        try:
            yahoo = self.providers["yahoo"]
            quote = await yahoo.get_commodity_quote(symbol)
            if quote:
                return self._convert_to_free_quote(quote)
            return None
        except Exception as e:
            logger.error(f"Failed to fetch {symbol}: {e}")
            return None
    
    async def get_gold(self) -> Optional[FreeMarketQuote]:
        """Get gold price - FREE"""
        return await self.get_commodity("GC=F")
    
    async def get_silver(self) -> Optional[FreeMarketQuote]:
        """Get silver price - FREE"""
        return await self.get_commodity("SI=F")
    
    async def get_oil(self) -> Optional[FreeMarketQuote]:
        """Get WTI crude oil price - FREE"""
        return await self.get_commodity("CL=F")
    
    async def get_natural_gas(self) -> Optional[FreeMarketQuote]:
        """Get natural gas price - FREE"""
        return await self.get_commodity("NG=F")
    
    # ═════════════════════════════════════════════════════════════════
    # INDICES - Yahoo Finance (FREE)
    # ═════════════════════════════════════════════════════════════════
    
    async def get_index(self, symbol: str) -> Optional[FreeMarketQuote]:
        """Get index price - FREE via Yahoo Finance
        
        Symbols:
        - S&P 500: "^GSPC"
        - NASDAQ: "^IXIC"
        - Dow Jones: "^DJI"
        - Russell 2000: "^RUT"
        - VIX: "^VIX"
        - FTSE 100: "^FTSE"
        - DAX: "^GDAXI"
        - Nikkei 225: "^N225"
        """
        try:
            yahoo = self.providers["yahoo"]
            quote = await yahoo.get_index_quote(symbol)
            if quote:
                return self._convert_to_free_quote(quote)
            return None
        except Exception as e:
            logger.error(f"Failed to fetch {symbol}: {e}")
            return None
    
    async def get_sp500(self) -> Optional[FreeMarketQuote]:
        """Get S&P 500 - FREE"""
        return await self.get_index("^GSPC")
    
    async def get_nasdaq(self) -> Optional[FreeMarketQuote]:
        """Get NASDAQ Composite - FREE"""
        return await self.get_index("^IXIC")
    
    async def get_dow(self) -> Optional[FreeMarketQuote]:
        """Get Dow Jones Industrial - FREE"""
        return await self.get_index("^DJI")
    
    async def get_vix(self) -> Optional[FreeMarketQuote]:
        """Get VIX volatility index - FREE"""
        return await self.get_index("^VIX")
    
    # ═════════════════════════════════════════════════════════════════
    # BULK FETCH - FREE
    # ═════════════════════════════════════════════════════════════════
    
    async def get_market_overview(self) -> dict:
        """Get complete market overview - ALL FREE
        
        Returns major indices, gold, oil, crypto leaders, forex rates
        """
        print("📊 Fetching free market overview...")
        
        results = {
            "indices": {},
            "commodities": {},
            "crypto": {},
            "forex": {},
            "timestamp": datetime.now().isoformat()
        }
        
        # Fetch indices concurrently
        indices_task = asyncio.gather(
            self.get_sp500(),
            self.get_nasdaq(),
            self.get_dow(),
            self.get_vix(),
            return_exceptions=True
        )
        indices = await indices_task
        results["indices"] = {
            "SP500": indices[0] if not isinstance(indices[0], Exception) else None,
            "NASDAQ": indices[1] if not isinstance(indices[1], Exception) else None,
            "DOW": indices[2] if not isinstance(indices[2], Exception) else None,
            "VIX": indices[3] if not isinstance(indices[3], Exception) else None,
        }
        
        # Fetch commodities
        commodities_task = asyncio.gather(
            self.get_gold(),
            self.get_silver(),
            self.get_oil(),
            self.get_natural_gas(),
            return_exceptions=True
        )
        comms = await commodities_task
        results["commodities"] = {
            "GOLD": comms[0] if not isinstance(comms[0], Exception) else None,
            "SILVER": comms[1] if not isinstance(comms[1], Exception) else None,
            "OIL": comms[2] if not isinstance(comms[2], Exception) else None,
            "NATGAS": comms[3] if not isinstance(comms[3], Exception) else None,
        }
        
        # Fetch crypto leaders
        results["crypto"] = await self.get_cryptos(["BTC", "ETH", "SOL"])
        
        # Fetch major forex
        forex_rates = await self.get_forex_batch("USD", ["EUR", "GBP", "JPY", "CHF"])
        results["forex"] = forex_rates
        
        return results
    
    # ═════════════════════════════════════════════════════════════════
    # HELPER METHODS
    # ═════════════════════════════════════════════════════════════════
    
    def _convert_to_free_quote(self, quote) -> FreeMarketQuote:
        """Convert any provider quote to FreeMarketQuote"""
        return FreeMarketQuote(
            symbol=quote.symbol,
            asset_type=quote.asset_type,
            price=quote.price,
            change_24h=quote.change,
            change_percent_24h=quote.change_percent,
            volume_24h=quote.volume,
            market_cap=quote.market_cap,
            timestamp=quote.timestamp,
            source=quote.source
        )
    
    async def __aenter__(self):
        return self
    
    async def __aexit__(self, exc_type, exc_val, exc_tb):
        # Cleanup sessions
        for provider in self.providers.values():
            if hasattr(provider, '__aexit__'):
                await provider.__aexit__(exc_type, exc_val, exc_tb)
