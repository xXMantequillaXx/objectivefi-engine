"""Yahoo Finance Provider - Primary data source"""

import asyncio
from datetime import datetime
from typing import Optional
import logging

try:
    import yfinance as yf
    YFINANCE_AVAILABLE = True
except ImportError:
    YFINANCE_AVAILABLE = False
    yf = None

from ..client import MarketQuote, OHLCV

logger = logging.getLogger(__name__)


# Major indices supported
MAJOR_INDICES = {
    "S&P500": "^GSPC",
    "NASDAQ": "^IXIC", 
    "DOW_JONES": "^DJI",
    "RUSSELL_2000": "^RUT",
    "VIX": "^VIX",
    "FTSE_100": "^FTSE",
    "DAX": "^GDAXI",
    "CAC_40": "^FCHI",
    "NIKKEI_225": "^N225",
    "HANG_SENG": "^HSI",
    "SHANGHAI_COMPOSITE": "^SSEC",
    "GOLD_SPOT": "GC=F",
    "SILVER_SPOT": "SI=F",
    "CRUDE_OIL": "CL=F",
    "BRENT_OIL": "BZ=F",
    "NATURAL_GAS": "NG=F",
    "US_DOLLAR_INDEX": "DX-Y.NYB",
    "BITCOIN": "BTC-USD",
    "ETHEREUM": "ETH-USD",
}

# Sample stocks for market overview
MAJOR_STOCKS = [
    "AAPL", "MSFT", "GOOGL", "AMZN", "META", "TSLA", "NVDA", "JPM",
    "V", "JNJ", "UNH", "WMT", "PG", "MA", "HD", "BAC",
    "XOM", "CVX", "KO", "PEP", "DIS", "NFLX", "CRM", "ADBE",
    "INTC", "AMD", "CSCO", "QCOM", "INTU", "PYPL", "UBER", "ABNB"
]

# Popular crypto on Yahoo
CRYPTO_PAIRS = {
    "BTC": "BTC-USD",
    "ETH": "ETH-USD",
    "SOL": "SOL-USD",
    "ADA": "ADA-USD",
    "DOT": "DOT-USD",
    "AVAX": "AVAX-USD",
    "MATIC": "MATIC-USD",
    "LINK": "LINK-USD",
    "UNI": "UNI-USD",
}

# Major forex pairs (Yahoo format)
FOREX_PAIRS = {
    "EURUSD": "EURUSD=X",
    "GBPUSD": "GBPUSD=X",
    "USDJPY": "JPY=X",  # Special format
    "USDCHF": "CHF=X",
    "AUDUSD": "AUDUSD=X",
    "USDCAD": "CAD=X",
    "EURGBP": "EURGBP=X",
    "EURJPY": "EURJPY=X",
    "GBPJPY": "GBPJPY=X",
}


class YahooFinanceProvider:
    """Yahoo Finance data provider - covers stocks, crypto, forex, commodities, indices"""
    
    def __init__(self):
        if not YFINANCE_AVAILABLE:
            raise ImportError("yfinance not installed. Run: pip install yfinance")
        self.name = "Yahoo Finance"
        
    def _yf_to_quote(self, symbol: str, ticker) -> MarketQuote:
        """Convert yfinance Ticker to standardized MarketQuote"""
        info = ticker.info if hasattr(ticker, 'info') else {}
        
        # Get latest price data
        try:
            hist = ticker.history(period="2d")
            if len(hist) >= 1:
                current = hist['Close'].iloc[-1]
                prev = hist['Close'].iloc[-2] if len(hist) > 1 else current
                volume = hist['Volume'].iloc[-1] if len(hist) > 0 else 0
                high_24h = hist['High'].iloc[-1] if len(hist) > 0 else None
                low_24h = hist['Low'].iloc[-1] if len(hist) > 0 else None
            else:
                current = info.get('regularMarketPrice', 0)
                prev = info.get('regularMarketPreviousClose', current)
                volume = info.get('regularMarketVolume', 0)
                high_24h = info.get('regularMarketDayHigh')
                low_24h = info.get('regularMarketDayLow')
        except Exception as e:
            logger.debug(f"Could not get history for {symbol}: {e}")
            current = info.get('regularMarketPrice', 0)
            prev = info.get('regularMarketPreviousClose', current)
            volume = info.get('regularMarketVolume')
            high_24h = info.get('regularMarketDayHigh')
            low_24h = info.get('regularMarketDayLow')
        
        change = current - prev if current and prev else 0
        change_pct = (change / prev * 100) if prev else 0
        
        # Determine asset type
        asset_type = self._detect_asset_type(symbol)
        
        quote = MarketQuote(
            symbol=symbol.replace("=X", "").replace("-USD", "").replace("=F", ""),
            asset_type=asset_type,
            price=round(current, 4) if current else 0,
            change=round(change, 4),
            change_percent=round(change_pct, 2),
            volume=int(volume) if volume else None,
            high_24h=round(high_24h, 4) if high_24h else None,
            low_24h=round(low_24h, 4) if low_24h else None,
            market_cap=info.get('marketCap'),
            bid=info.get('bid'),
            ask=info.get('ask'),
            spread=round(info.get('ask') - info.get('bid'), 4) if info.get('ask') and info.get('bid') else None,
            timestamp=datetime.now(),
            source="yahoo",
            # Extended
            pe_ratio=info.get('trailingPE'),
            dividend_yield=info.get('dividendYield', 0) * 100 if info.get('dividendYield') else None,
            week_high_52=info.get('fiftyTwoWeekHigh'),
            week_low_52=info.get('fiftyTwoWeekLow'),
            avg_volume=info.get('averageVolume'),
            # Crypto specific
            circulating_supply=info.get('circulatingSupply'),
        )
        
        return quote
    
    def _detect_asset_type(self, symbol: str) -> str:
        """Detect asset type from symbol"""
        if symbol.startswith("^"):
            return "index"
        if "-USD" in symbol or symbol in CRYPTO_PAIRS.values():
            return "crypto"
        if "=X" in symbol:
            return "forex"
        if "=F" in symbol:
            return "commodity"
        # Check if ETF
        if symbol in ["SPY", "QQQ", "IWM", "VTI", "VOO", "VEA", "VWO", "AGG", "BND"]:
            return "etf"
        return "stock"
    
    async def get_stock_quote(self, symbol: str) -> Optional[MarketQuote]:
        """Get stock quote"""
        try:
            ticker = yf.Ticker(symbol.upper())
            return self._yf_to_quote(symbol.upper(), ticker)
        except Exception as e:
            logger.error(f"Yahoo Finance error for {symbol}: {e}")
            return None
    
    async def get_multiple_quotes(self, symbols: list[str]) -> dict[str, MarketQuote]:
        """Get quotes for multiple stocks efficiently"""
        results = {}
        
        # Use ThreadPoolExecutor for I/O-bound operations
        import concurrent.futures
        with concurrent.futures.ThreadPoolExecutor(max_workers=10) as executor:
            futures = {executor.submit(yf.Ticker, sym.upper()): sym for sym in symbols}
            for future in concurrent.futures.as_completed(futures):
                symbol = futures[future]
                try:
                    ticker = future.result()
                    quote = self._yf_to_quote(symbol.upper(), ticker)
                    if quote:
                        results[symbol.upper()] = quote
                except Exception as e:
                    logger.warning(f"Failed to get quote for {symbol}: {e}")
        
        return results
    
    async def get_ohlcv(self, symbol: str, period: str = "1d", interval: str = "1d") -> list[OHLCV]:
        """Get OHLCV data"""
        try:
            ticker = yf.Ticker(symbol.upper())
            hist = ticker.history(period=period, interval=interval)
            
            if hist.empty:
                return []
            
            ohlcv_list = []
            for timestamp, row in hist.iterrows():
                ohlcv_list.append(OHLCV(
                    timestamp=timestamp.to_pydatetime(),
                    open=round(row['Open'], 4),
                    high=round(row['High'], 4),
                    low=round(row['Low'], 4),
                    close=round(row['Close'], 4),
                    volume=int(row['Volume']) if 'Volume' in row else 0
                ))
            
            return ohlcv_list
        except Exception as e:
            logger.error(f"Yahoo Finance OHLCV error for {symbol}: {e}")
            return []
    
    async def get_crypto_quote(self, symbol: str) -> Optional[MarketQuote]:
        """Get crypto quote"""
        # Convert to Yahoo format
        yahoo_symbol = CRYPTO_PAIRS.get(symbol.upper(), f"{symbol.upper()}-USD")
        return await self.get_stock_quote(yahoo_symbol)
    
    async def get_forex_quote(self, pair: str) -> Optional[MarketQuote]:
        """Get forex quote"""
        yahoo_symbol = FOREX_PAIRS.get(pair.upper(), f"{pair.upper()}=X")
        return await self.get_stock_quote(yahoo_symbol)
    
    async def get_commodity_quote(self, symbol: str) -> Optional[MarketQuote]:
        """Get commodity futures quote"""
        return await self.get_stock_quote(symbol.upper())
    
    async def get_index_quote(self, symbol: str) -> Optional[MarketQuote]:
        """Get index quote"""
        return await self.get_stock_quote(symbol.upper())
    
    async def get_multiple_crypto(self, symbols: list[str]) -> dict[str, MarketQuote]:
        """Get multiple crypto quotes"""
        yahoo_symbols = [CRYPTO_PAIRS.get(s.upper(), f"{s.upper()}-USD") for s in symbols]
        return await self.get_multiple_quotes(yahoo_symbols)
    
    async def get_multiple_forex(self, pairs: list[str]) -> dict[str, MarketQuote]:
        """Get multiple forex quotes"""
        yahoo_symbols = [FOREX_PAIRS.get(p.upper(), f"{p.upper()}=X") for p in pairs]
        return await self.get_multiple_quotes(yahoo_symbols)
