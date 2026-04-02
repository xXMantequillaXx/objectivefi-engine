"""Commodities Provider - Precious metals, energy, agriculture"""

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


class CommoditiesProvider:
    """Commodities prices
    
    Data sources:
    - GoldAPI.io (free tier: 100 requests/day)
    - Metals-API.com (free tier: 100 requests/month)
    - Yahoo Finance (via futures symbols)
    """
    
    # Commodity symbols for Yahoo Finance
    COMMODITY_SYMBOLS = {
        # Precious Metals
        "XAUUSD": "GC=F",      # Gold
        "XAGUSD": "SI=F",      # Silver
        "XPTUSD": "PL=F",      # Platinum
        "XPDUSD": "PA=F",      # Palladium
        # Energy
        "WTI": "CL=F",         # Crude Oil (WTI)
        "BRENT": "BZ=F",       # Brent Oil
        "NATGAS": "NG=F",      # Natural Gas
        "GASOLINE": "RB=F",    # RBOB Gasoline
        "HEATING_OIL": "HO=F", # Heating Oil
        # Agriculture
        "CORN": "ZC=F",        # Corn
        "WHEAT": "ZW=F",       # Wheat
        "SOYBEANS": "ZS=F",    # Soybeans
        "CATTLE": "LE=F",      # Live Cattle
        "HOGS": "HE=F",        # Lean Hogs
        "COFFEE": "KC=F",      # Coffee
        "COCOA": "CC=F",       # Cocoa
        "COTTON": "CT=F",      # Cotton
        "SUGAR": "SB=F",       # Sugar
        # Metals
        "COPPER": "HG=F",      # Copper
        "ALUMINUM": "ALI=F",   # Aluminum
    }
    
    def __init__(self):
        self.session = None
    
    async def _get_session(self):
        if self.session is None or self.session.closed:
            self.session = aiohttp.ClientSession()
        return self.session
    
    async def get_gold_price(self) -> Optional[MarketQuote]:
        """Get gold spot price"""
        try:
            # Use free gold price API
            url = "https://api.gold-api.com/price/XAU"
            session = await self._get_session()
            
            async with session.get(url) as response:
                if response.status != 200:
                    return None
                data = await response.json()
                
                return MarketQuote(
                    symbol="XAU",
                    asset_type="commodity",
                    price=data.get('price', 0),
                    change=data.get('change', 0),
                    change_percent=data.get('change_percent', 0),
                    timestamp=datetime.now(),
                    source="gold-api",
                    unit="USD/oz"
                )
        except Exception as e:
            logger.debug(f"Gold API error: {e}")
            return None
    
    async def get_quote(self, symbol: str) -> Optional[MarketQuote]:
        """Get commodity quote
        
        Falls back to Yahoo Finance via the main client
        """
        # This will be used as fallback, Yahoo Finance handles most commodities
        return None
    
    async def __aenter__(self):
        self.session = await self._get_session()
        return self
    
    async def __aexit__(self, exc_type, exc_val, exc_tb):
        if self.session:
            await self.session.close()
