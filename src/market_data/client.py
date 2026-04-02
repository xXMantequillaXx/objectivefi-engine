"""Main Market Data Client - Unified interface for all providers"""

import asyncio
from datetime import datetime, timedelta
from typing import Optional, Literal, Any
from dataclasses import dataclass, field
from collections import defaultdict
import logging

logger = logging.getLogger(__name__)


@dataclass
class MarketQuote:
    """Standardized market quote across all asset classes"""
    symbol: str
    asset_type: Literal["stock", "crypto", "forex", "commodity", "index", "etf"]
    price: float
    change: float
    change_percent: float
    volume: Optional[int] = None
    high_24h: Optional[float] = None
    low_24h: Optional[float] = None
    market_cap: Optional[float] = None
    bid: Optional[float] = None
    ask: Optional[float] = None
    spread: Optional[float] = None
    timestamp: datetime = field(default_factory=datetime.now)
    source: str = "unknown"
    # Extended data
    pe_ratio: Optional[float] = None
    dividend_yield: Optional[float] = None
    week_high_52: Optional[float] = None
    week_low_52: Optional[float] = None
    avg_volume: Optional[int] = None
    # Crypto specific
    circulating_supply: Optional[float] = None
    total_supply: Optional[float] = None
    max_supply: Optional[float] = None
    # Commodity specific
    unit: Optional[str] = None  # oz, barrel, contract, etc.
    expiration: Optional[datetime] = None


@dataclass
class OHLCV:
    """OHLCV candle data"""
    timestamp: datetime
    open: float
    high: float
    low: float
    close: float
    volume: int


@dataclass
class MarketSnapshot:
    """Complete market snapshot"""
    timestamp: datetime
    quotes: dict[str, MarketQuote] = field(default_factory=dict)
    indices: dict[str, MarketQuote] = field(default_factory=dict)
    top_gainers: list[MarketQuote] = field(default_factory=list)
    top_losers: list[MarketQuote] = field(default_factory=list)
    most_active: list[MarketQuote] = field(default_factory=list)
    crypto_fear_greed: Optional[int] = None  # 0-100
    vix: Optional[float] = None  # Volatility index


class MarketDataClient:
    """Unified market data client with multiple provider support"""
    
    def __init__(self, alpha_vantage_key: Optional[str] = None):
        self.providers = {}
        self._init_providers(alpha_vantage_key)
        
    def _init_providers(self, alpha_vantage_key: Optional[str]):
        """Initialize all available providers"""
        from .providers.yahoo import YahooFinanceProvider
        from .providers.alphavantage import AlphaVantageProvider
        from .providers.coingecko import CoinGeckoProvider
        from .providers.forex import ForexProvider
        from .providers.commodities import CommoditiesProvider
        
        # Yahoo Finance (most comprehensive, free tier generous)
        self.providers["yahoo"] = YahooFinanceProvider()
        
        # Alpha Vantage (rate limited on free tier)
        if alpha_vantage_key:
            self.providers["alphavantage"] = AlphaVantageProvider(api_key=alpha_vantage_key)
        
        # CoinGecko (crypto, free tier very generous)
        self.providers["coingecko"] = CoinGeckoProvider()
        
        # Forex specific
        self.providers["forex"] = ForexProvider()
        
        # Commodities
        self.providers["commodities"] = CommoditiesProvider()
        
        logger.info(f"MarketDataClient initialized with {len(self.providers)} providers")
    
    # ═════════════════════════════════════════════════════════════════
    # STOCKS
    # ═════════════════════════════════════════════════════════════════
    
    async def get_stock_quote(self, symbol: str) -> Optional[MarketQuote]:
        """Get real-time stock quote"""
        return await self.providers["yahoo"].get_stock_quote(symbol)
    
    async def get_stock_ohlcv(self, symbol: str, period: str = "1d", interval: str = "1d") -> list[OHLCV]:
        """Get historical OHLCV data for stocks
        
        Args:
            symbol: Stock ticker (e.g., "AAPL", "MSFT")
            period: 1d, 5d, 1mo, 3mo, 6mo, 1y, 2y, 5y, 10y, ytd, max
            interval: 1m, 2m, 5m, 15m, 30m, 60m, 90m, 1h, 1d, 5d, 1wk, 1mo, 3mo
        """
        return await self.providers["yahoo"].get_ohlcv(symbol, period, interval)
    
    async def get_multiple_stocks(self, symbols: list[str]) -> dict[str, MarketQuote]:
        """Get quotes for multiple stocks"""
        return await self.providers["yahoo"].get_multiple_quotes(symbols)
    
    # ═════════════════════════════════════════════════════════════════
    # CRYPTO
    # ═════════════════════════════════════════════════════════════════
    
    async def get_crypto_quote(self, symbol: str) -> Optional[MarketQuote]:
        """Get real-time crypto quote
        
        Args:
            symbol: Crypto ticker (e.g., "BTC", "ETH", "SOL")
        """
        try:
            return await self.providers["coingecko"].get_crypto_quote(symbol)
        except Exception as e:
            logger.warning(f"CoinGecko failed for {symbol}, trying Yahoo: {e}")
            return await self.providers["yahoo"].get_crypto_quote(symbol)
    
    async def get_multiple_crypto(self, symbols: list[str]) -> dict[str, MarketQuote]:
        """Get quotes for multiple cryptocurrencies"""
        try:
            return await self.providers["coingecko"].get_multiple_crypto(symbols)
        except Exception:
            # Fallback to Yahoo
            return await self.providers["yahoo"].get_multiple_crypto(symbols)
    
    async def get_crypto_global_metrics(self) -> dict[str, Any]:
        """Get global crypto market metrics"""
        return await self.providers["coingecko"].get_global_metrics()
    
    # ═════════════════════════════════════════════════════════════════
    # FOREX
    # ═════════════════════════════════════════════════════════════════
    
    async def get_forex_quote(self, from_currency: str, to_currency: str) -> Optional[MarketQuote]:
        """Get forex rate
        
        Args:
            from_currency: Base currency (e.g., "EUR")
            to_currency: Quote currency (e.g., "USD")
        """
        pair = f"{from_currency}{to_currency}"
        return await self.providers["yahoo"].get_forex_quote(pair)
    
    async def get_multiple_forex(self, pairs: list[str]) -> dict[str, MarketQuote]:
        """Get multiple forex rates"""
        return await self.providers["yahoo"].get_multiple_forex(pairs)
    
    # ═════════════════════════════════════════════════════════════════
    # COMMODITIES
    # ═════════════════════════════════════════════════════════════════
    
    async def get_commodity_quote(self, symbol: str) -> Optional[MarketQuote]:
        """Get commodity price
        
        Supported:
        - Precious Metals: GC=F (Gold), SI=F (Silver), PL=F (Platinum), PA=F (Palladium)
        - Energy: CL=F (Crude Oil), NG=F (Natural Gas), RB=F (Gasoline), HO=F (Heating Oil)
        - Agriculture: ZC=F (Corn), ZW=F (Wheat), ZS=F (Soybeans)
        """
        return await self.providers["yahoo"].get_commodity_quote(symbol)
    
    async def get_gold_price(self) -> Optional[MarketQuote]:
        """Get current gold price (GC=F)"""
        return await self.get_commodity_quote("GC=F")
    
    async def get_silver_price(self) -> Optional[MarketQuote]:
        """Get current silver price (SI=F)"""
        return await self.get_commodity_quote("SI=F")
    
    async def get_oil_price(self) -> Optional[MarketQuote]:
        """Get current WTI crude oil price (CL=F)"""
        return await self.get_commodity_quote("CL=F")
    
    # ═════════════════════════════════════════════════════════════════
    # INDICES
    # ═════════════════════════════════════════════════════════════════
    
    async def get_index_quote(self, symbol: str) -> Optional[MarketQuote]:
        """Get major index quote
        
        Supported:
        - S&P500: ^GSPC
        - NASDAQ Composite: ^IXIC
        - Dow Jones: ^DJI
        - Russell 2000: ^RUT
        - VIX: ^VIX
        - FTSE 100: ^FTSE
        - DAX: ^GDAXI
        - Nikkei 225: ^N225
        - Shanghai Composite: ^SSEC
        - Gold spot: 
        """
        return await self.providers["yahoo"].get_index_quote(symbol)
    
    async def get_market_snapshot(self) -> Optional[MarketSnapshot]:
        """Get comprehensive market snapshot of major indices and movers"""
        from .providers.yahoo import MAJOR_INDICES, MAJOR_STOCKS
        
        snapshot = MarketSnapshot(timestamp=datetime.now())
        
        # Get all major indices
        for name, symbol in MAJOR_INDICES.items():
            try:
                quote = await self.get_index_quote(symbol)
                if quote:
                    snapshot.indices[name] = quote
            except Exception as e:
                logger.warning(f"Failed to get index {name}: {e}")
        
        # VIX
        if "^VIX" in MAJOR_INDICES.values():
            vix_quote = await self.get_index_quote("^VIX")
            if vix_quote:
                snapshot.vix = vix_quote.price
        
        # Sample of stocks
        stock_quotes = await self.get_multiple_stocks(MAJOR_STOCKS[:20])
        snapshot.quotes = stock_quotes
        
        # Top gainers/losers
        sorted_by_change = sorted(
            stock_quotes.values(),
            key=lambda x: x.change_percent,
            reverse=True
        )
        snapshot.top_gainers = sorted_by_change[:5]
        snapshot.top_losers = sorted_by_change[-5:][::-1]
        
        # Most active by volume
        sorted_by_volume = sorted(
            [q for q in stock_quotes.values() if q.volume],
            key=lambda x: x.volume or 0,
            reverse=True
        )
        snapshot.most_active = sorted_by_volume[:5]
        
        return snapshot
    
    # ═════════════════════════════════════════════════════════════════
    # UNIFIED INTERFACE
    # ═════════════════════════════════════════════════════════════════
    
    async def get_quote(self, symbol: str, asset_type: Optional[str] = None) -> Optional[MarketQuote]:
        """Generic quote method - auto-detects asset type if not provided"""
        if asset_type:
            if asset_type == "stock":
                return await self.get_stock_quote(symbol)
            elif asset_type == "crypto":
                return await self.get_crypto_quote(symbol)
            elif asset_type == "forex":
                return await self.get_forex_quote(symbol[:3], symbol[3:])
            elif asset_type == "commodity":
                return await self.get_commodity_quote(symbol)
            elif asset_type == "index":
                return await self.get_index_quote(symbol)
        
        # Auto-detect
        symbol_upper = symbol.upper()
        
        # Index detection
        if symbol_upper.startswith("^"):
            return await self.get_index_quote(symbol_upper)
        
        # Crypto detection (popular tickers)
        crypto_tickers = {"BTC", "ETH", "SOL", "ADA", "DOT", "AVAX", "MATIC", "LINK", "UNI", "AAVE", "XRP", "LTC", "BCH"}
        if symbol_upper in crypto_tickers:
            return await self.get_crypto_quote(symbol_upper)
        
        # Forex detection (6 letter pairs like EURUSD)
        if len(symbol_upper) == 6 and symbol_upper.isalpha():
            return await self.get_forex_quote(symbol_upper[:3], symbol_upper[3:])
        
        # Commodity futures detection
        if "=F" in symbol_upper:
            return await self.get_commodity_quote(symbol_upper)
        
        # Default to stock
        return await self.get_stock_quote(symbol_upper)
    
    async def get_watchlist_prices(self, watchlist: dict[str, list[str]]) -> dict[str, list[MarketQuote]]:
        """Get prices for a watchlist organized by category
        
        Args:
            watchlist: Dict like {"stocks": ["AAPL", "MSFT"], "crypto": ["BTC", "ETH"]}
        
        Returns:
            Dict with same structure containing MarketQuote objects
        """
        results = {}
        
        for category, symbols in watchlist.items():
            results[category] = []
            
            if category == "stocks":
                quotes = await self.get_multiple_stocks(symbols)
                results[category] = list(quotes.values())
            elif category == "crypto":
                quotes = await self.get_multiple_crypto(symbols)
                results[category] = list(quotes.values())
            elif category == "forex":
                quotes = await self.get_multiple_forex(symbols)
                results[category] = list(quotes.values())
            elif category == "commodities":
                for sym in symbols:
                    quote = await self.get_commodity_quote(sym)
                    if quote:
                        results[category].append(quote)
            elif category == "indices":
                for sym in symbols:
                    quote = await self.get_index_quote(sym)
                    if quote:
                        results[category].append(quote)
        
        return results

    async def __aenter__(self):
        return self
    
    async def __aexit__(self, exc_type, exc_val, exc_tb):
        """Cleanup provider sessions"""
        for provider in self.providers.values():
            if hasattr(provider, "__aexit__"):
                await provider.__aexit__(exc_type, exc_val, exc_tb)

