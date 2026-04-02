"""CoinGecko Provider - Best free crypto API (generous rate limits)"""

from datetime import datetime
from typing import Optional
import logging
import asyncio

try:
    import aiohttp
    AIOHTTP_AVAILABLE = True
except ImportError:
    AIOHTTP_AVAILABLE = False

from ..client import MarketQuote

logger = logging.getLogger(__name__)


class CoinGeckoProvider:
    """CoinGecko API - Free tier: 10-30 calls/minute, very generous!
    
    Best for:
    - Crypto prices and market data
    - Global crypto metrics
    - Exchange volumes
    - Fear & Greed index alternative
    
    API Docs: https://www.coingecko.com/en/api
    """
    
    BASE_URL = "https://api.coingecko.com/api/v3"
    
    # Map common symbols to CoinGecko IDs
    SYMBOL_MAP = {
        "BTC": "bitcoin",
        "ETH": "ethereum",
        "SOL": "solana",
        "ADA": "cardano",
        "DOT": "polkadot",
        "AVAX": "avalanche-2",
        "MATIC": "matic-network",
        "LINK": "chainlink",
        "UNI": "uniswap",
        "AAVE": "aave",
        "MKR": "maker",
        "LDO": "lido-dao",
        "OP": "optimism",
        "ARB": "arbitrum",
        "XRP": "ripple",
        "LTC": "litecoin",
        "BCH": "bitcoin-cash",
        "DOGE": "dogecoin",
        "SHIB": "shiba-inu",
        "ATOM": "cosmos",
        "NEAR": "near",
        "ALGO": "algorand",
        "VET": "vechain",
        "FIL": "filecoin",
        "EOS": "eos",
        "XTZ": "tezos",
        "XLM": "stellar",
        "TRX": "tron",
        "ETC": "ethereum-classic",
    }
    
    def __init__(self):
        self.session = None
        self._last_request_time = None
        self._rate_limit_delay = 1.2  # seconds between requests (50/min max)
        
    async def _get_session(self):
        """Get or create aiohttp session"""
        if self.session is None or self.session.closed:
            self.session = aiohttp.ClientSession()
        return self.session
    
    async def _rate_limited_request(self, url: str) -> dict:
        """Make rate-limited request"""
        import time
        
        if self._last_request_time:
            elapsed = time.time() - self._last_request_time
            if elapsed < self._rate_limit_delay:
                await asyncio.sleep(self._rate_limit_delay - elapsed)
        
        session = await self._get_session()
        
        async with session.get(url) as response:
            self._last_request_time = time.time()
            
            if response.status == 429:
                logger.warning("CoinGecko rate limit hit, waiting...")
                await asyncio.sleep(60)  # Wait a minute
                return await self._rate_limited_request(url)
            
            response.raise_for_status()
            return await response.json()
    
    def _symbol_to_id(self, symbol: str) -> str:
        """Convert symbol to CoinGecko ID"""
        return self.SYMBOL_MAP.get(symbol.upper(), symbol.lower())
    
    async def get_crypto_quote(self, symbol: str) -> Optional[MarketQuote]:
        """Get cryptocurrency quote"""
        try:
            coin_id = self._symbol_to_id(symbol)
            url = f"{self.BASE_URL}/coins/{coin_id}?localization=false&tickers=false&market_data=true&community_data=false&developer_data=false"
            
            data = await self._rate_limited_request(url)
            market_data = data.get('market_data', {})
            current_price = market_data.get('current_price', {})
            price_usd = current_price.get('usd', 0)
            
            if not price_usd:
                return None
            
            price_change_24h = market_data.get('price_change_24h', 0)
            price_change_pct = market_data.get('price_change_percentage_24h', 0)
            
            return MarketQuote(
                symbol=symbol.upper(),
                asset_type="crypto",
                price=round(price_usd, 8) if price_usd < 1 else round(price_usd, 2),
                change=round(price_change_24h, 8) if abs(price_change_24h) < 1 else round(price_change_24h, 2),
                change_percent=round(price_change_pct, 2),
                volume=int(market_data.get('total_volume', {}).get('usd', 0) or 0),
                market_cap=market_data.get('market_cap', {}).get('usd'),
                high_24h=market_data.get('high_24h', {}).get('usd'),
                low_24h=market_data.get('low_24h', {}).get('usd'),
                circulating_supply=market_data.get('circulating_supply'),
                total_supply=market_data.get('total_supply'),
                max_supply=market_data.get('max_supply'),
                timestamp=datetime.now(),
                source="coingecko"
            )
        except Exception as e:
            logger.error(f"CoinGecko error for {symbol}: {e}")
            return None
    
    async def get_multiple_crypto(self, symbols: list[str]) -> dict[str, MarketQuote]:
        """Get multiple crypto quotes efficiently"""
        results = {}
        
        try:
            # Use simpler endpoint for bulk data
            ids = ",".join([self._symbol_to_id(s) for s in symbols])
            url = f"{self.BASE_URL}/coins/markets?vs_currency=usd&ids={ids}&order=market_cap_desc&per_page=100&page=1&sparkline=false"
            
            data = await self._rate_limited_request(url)
            
            for coin_data in data:
                symbol = coin_data.get('symbol', '').upper()
                if symbol in [s.upper() for s in symbols]:
                    results[symbol] = MarketQuote(
                        symbol=symbol,
                        asset_type="crypto",
                        price=round(coin_data.get('current_price', 0), 8),
                        change=round(coin_data.get('price_change_24h', 0), 8),
                        change_percent=round(coin_data.get('price_change_percentage_24h', 0) or 0, 2),
                        volume=int(coin_data.get('total_volume', 0) or 0),
                        market_cap=coin_data.get('market_cap'),
                        high_24h=coin_data.get('high_24h'),
                        low_24h=coin_data.get('low_24h'),
                        circulating_supply=coin_data.get('circulating_supply'),
                        total_supply=coin_data.get('total_supply'),
                        timestamp=datetime.now(),
                        source="coingecko"
                    )
            
            return results
        except Exception as e:
            logger.error(f"CoinGecko bulk error: {e}")
            # Fallback to individual requests
            for symbol in symbols:
                quote = await self.get_crypto_quote(symbol)
                if quote:
                    results[symbol] = quote
            return results
    
    async def get_global_metrics(self) -> dict:
        """Get global crypto market metrics"""
        try:
            url = f"{self.BASE_URL}/global"
            data = await self._rate_limited_request(url)
            
            market_data = data.get('data', {})
            
            return {
                "total_market_cap_usd": market_data.get('total_market_cap', {}).get('usd'),
                "total_volume_24h_usd": market_data.get('total_volume', {}).get('usd'),
                "market_cap_change_24h": market_data.get('market_cap_change_percentage_24h_usd'),
                "btc_dominance": market_data.get('market_cap_percentage', {}).get('btc'),
                "eth_dominance": market_data.get('market_cap_percentage', {}).get('eth'),
                "active_cryptocurrencies": market_data.get('active_cryptocurrencies'),
                "markets": market_data.get('markets'),
                "timestamp": datetime.now().isoformat()
            }
        except Exception as e:
            logger.error(f"CoinGecko global metrics error: {e}")
            return {}
    
    async def get_trending(self) -> list[dict]:
        """Get trending cryptocurrencies"""
        try:
            url = f"{self.BASE_URL}/search/trending"
            data = await self._rate_limited_request(url)
            return data.get('coins', [])
        except Exception as e:
            logger.error(f"CoinGecko trending error: {e}")
            return []
    
    async def __aenter__(self):
        self.session = await self._get_session()
        return self
    
    async def __aexit__(self, exc_type, exc_val, exc_tb):
        if self.session:
            await self.session.close()
