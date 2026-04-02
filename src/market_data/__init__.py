"""Live Market Data Module for ObjectiveFi Engine

Supports:
- Stocks & ETFs (US, EU, Asia)
- Crypto (Bitcoin, Ethereum, Altcoins)
- Forex (Currency pairs)
- Commodities (Gold, Silver, Oil, Gas)
- Indices (S&P500, NASDAQ, DJIA, VIX)
- Futures & Options data
"""

from .client import MarketDataClient
from .providers.yahoo import YahooFinanceProvider
from .providers.alphavantage import AlphaVantageProvider
from .providers.coingecko import CoinGeckoProvider
from .providers.forex import ForexProvider
from .providers.commodities import CommoditiesProvider

__all__ = [
    "MarketDataClient",
    "YahooFinanceProvider",
    "AlphaVantageProvider", 
    "CoinGeckoProvider",
    "ForexProvider",
    "CommoditiesProvider",
]
