"""Alpha Vantage Provider - Alternative data source with fundamentals"""

from datetime import datetime
from typing import Optional
import logging

try:
    from alpha_vantage.timeseries import TimeSeries
    from alpha_vantage.fundamentaldata import FundamentalData
    from alpha_vantage.foreignexchange import ForeignExchange
    from alpha_vantage.cryptocurrencies import CryptoCurrencies
    ALPHAVANTAGE_AVAILABLE = True
except ImportError:
    ALPHAVANTAGE_AVAILABLE = False
    TimeSeries = FundamentalData = ForeignExchange = CryptoCurrencies = None

from ..client import MarketQuote

logger = logging.getLogger(__name__)


class AlphaVantageProvider:
    """Alpha Vantage - Good for fundamentals, income statements, balance sheets
    
    Free tier: 25 API calls/day (very limited)
    Premium: $50/month for more calls
    
    Best used for:
    - Fundamental data (P/E, EPS, etc.)
    - Company financials
    - Economic indicators
    """
    
    def __init__(self, api_key: str):
        if not ALPHAVANTAGE_AVAILABLE:
            raise ImportError("alpha-vantage not installed. Run: pip install alpha-vantage")
        
        self.api_key = api_key
        self.ts = TimeSeries(api_key, output_format='pandas')
        self.fd = FundamentalData(api_key, output_format='pandas')
        self.fx = ForeignExchange(api_key, output_format='pandas')
        self.cc = CryptoCurrencies(api_key, output_format='pandas')
        
    async def get_stock_quote(self, symbol: str) -> Optional[MarketQuote]:
        """Get stock quote - NOTE: Limited to 25 calls/day on free tier"""
        try:
            data, meta = self.ts.get_quote_endpoint(symbol.upper())
            
            quote_data = data.iloc[0]
            
            return MarketQuote(
                symbol=symbol.upper(),
                asset_type="stock",
                price=float(quote_data['05. price']),
                change=float(quote_data['09. change']),
                change_percent=float(quote_data['10. change percent'].replace('%', '')),
                volume=int(quote_data['06. volume']),
                timestamp=datetime.now(),
                source="alphavantage"
            )
        except Exception as e:
            logger.error(f"Alpha Vantage error for {symbol}: {e}")
            return None
    
    async def get_fundamentals(self, symbol: str) -> dict:
        """Get fundamental data - INCOME_STATEMENT, BALANCE_SHEET, CASH_FLOW"""
        try:
            income, _ = self.fd.get_income_statement_annual(symbol.upper())
            balance, _ = self.fd.get_balance_sheet_annual(symbol.upper())
            cashflow, _ = self.fd.get_cash_flow_annual(symbol.upper())
            overview, _ = self.fd.get_company_overview(symbol.upper())
            
            return {
                "income_statement": income.to_dict() if not income.empty else {},
                "balance_sheet": balance.to_dict() if not balance.empty else {},
                "cash_flow": cashflow.to_dict() if not cashflow.empty else {},
                "overview": overview.to_dict() if not overview.empty else {}
            }
        except Exception as e:
            logger.error(f"Alpha Vantage fundamentals error for {symbol}: {e}")
            return {}
    
    async def get_forex_quote(self, from_currency: str, to_currency: str) -> Optional[MarketQuote]:
        """Get forex rate"""
        try:
            data, _ = self.fx.get_currency_exchange_rate(
                from_currency=from_currency.upper(),
                to_currency=to_currency.upper()
            )
            rate = float(data['Exchange Rate'].iloc[0])
            
            return MarketQuote(
                symbol=f"{from_currency}{to_currency}",
                asset_type="forex",
                price=rate,
                change=0,  # Not provided in simple quote
                change_percent=0,
                timestamp=datetime.now(),
                source="alphavantage"
            )
        except Exception as e:
            logger.error(f"Alpha Vantage forex error for {from_currency}/{to_currency}: {e}")
            return None
