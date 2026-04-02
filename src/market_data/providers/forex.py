"""Forex Provider - Currency exchange rates"""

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


class ForexProvider:
    """Forex rates using free public APIs
    
    Sources:
    - exchangerate-api.com (free tier: 1500 requests/month)
    - frankfurter.app (completely free, ECB rates)
    - Yahoo Finance (as fallback)
    """
    
    def __init__(self):
        self.session = None
        
    async def _get_session(self):
        if self.session is None or self.session.closed:
            self.session = aiohttp.ClientSession()
        return self.session
    
    async def get_rate_frankfurter(self, from_currency: str, to_currency: str) -> Optional[float]:
        """Get rate from Frankfurter API (free, ECB rates)"""
        try:
            url = f"https://api.frankfurter.app/latest?from={from_currency.upper()}&to={to_currency.upper()}"
            session = await self._get_session()
            
            async with session.get(url) as response:
                if response.status != 200:
                    return None
                data = await response.json()
                return data.get('rates', {}).get(to_currency.upper())
        except Exception as e:
            logger.debug(f"Frankfurter API error: {e}")
            return None
    
    async def get_rate_exchangerate(self, from_currency: str, to_currency: str) -> Optional[float]:
        """Get rate from exchangerate-api.com"""
        try:
            # Free public endpoint (limited)
            url = f"https://api.exchangerate.host/latest?base={from_currency.upper()}&symbols={to_currency.upper()}"
            session = await self._get_session()
            
            async with session.get(url) as response:
                if response.status != 200:
                    return None
                data = await response.json()
                return data.get('rates', {}).get(to_currency.upper())
        except Exception as e:
            logger.debug(f"ExchangeRate API error: {e}")
            return None
    
    async def get_quote(self, from_currency: str, to_currency: str) -> Optional[MarketQuote]:
        """Get forex quote with fallback"""
        # Try Frankfurter first (most reliable)
        rate = await self.get_rate_frankfurter(from_currency, to_currency)
        source = "frankfurter"
        
        if rate is None:
            rate = await self.get_rate_exchangerate(from_currency, to_currency)
            source = "exchangerate-api"
        
        if rate is None:
            return None
        
        return MarketQuote(
            symbol=f"{from_currency}{to_currency}",
            asset_type="forex",
            price=round(rate, 6),
            change=0,
            change_percent=0,
            timestamp=datetime.now(),
            source=source
        )
    
    async def get_multiple_rates(self, base_currency: str, target_currencies: list[str]) -> dict[str, float]:
        """Get multiple rates against base currency"""
        try:
            url = f"https://api.frankfurter.app/latest?from={base_currency.upper()}"
            session = await self._get_session()
            
            async with session.get(url) as response:
                if response.status != 200:
                    return {}
                data = await response.json()
                rates = data.get('rates', {})
                
                return {
                    curr: rates.get(curr.upper()) 
                    for curr in target_currencies 
                    if curr.upper() in rates
                }
        except Exception as e:
            logger.error(f"Forex multiple rates error: {e}")
            return {}
    
    async def __aenter__(self):
        self.session = await self._get_session()
        return self
    
    async def __aexit__(self, exc_type, exc_val, exc_tb):
        if self.session:
            await self.session.close()
