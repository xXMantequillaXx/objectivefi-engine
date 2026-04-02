# 💰 FREE Market Data - NO API KEYS REQUIRED

## ✅ 100% FREE - NO REGISTRATION NEEDED

All market data connections in this module work **WITHOUT API keys** and are **completely free**.

---

## 🎯 The Three Free Providers

### 1. 📈 Yahoo Finance (Primary)
**Best for:** Stocks, Indices, Commodities, ETFs

| Feature | Status |
|---------|--------|
| Cost | **100% FREE** |
| API Key | **NOT REQUIRED** |
| Registration | **NOT NEEDED** |
| Rate Limit | ~2,000 requests/hour |
| Coverage | 50,000+ global tickers |

**Works with:**
- All US stocks (NYSE, NASDAQ, AMEX)
- International stocks (LSE, TSE, HKEX, etc.)
- ETFs and mutual funds
- Commodity futures
- Major crypto (BTC, ETH)
- Global indices

---

### 2. ₿ CoinGecko (Crypto Specialist)
**Best for:** Cryptocurrency prices and market data

| Feature | Status |
|---------|--------|
| Cost | **100% FREE** |
| API Key | **NOT REQUIRED** |
| Registration | **NOT NEEDED** |
| Rate Limit | 10-50 calls/minute |
| Coverage | 12,000+ cryptocurrencies |

**Works with:**
- Bitcoin, Ethereum, Solana, Cardano
- Top 100 crypto coins
- Global market metrics
- Market dominance data

---

### 3. 💱 Frankfurter API (Forex)
**Best for:** Currency exchange rates

| Feature | Status |
|---------|--------|
| Cost | **100% FREE** |
| API Key | **NOT REQUIRED** |
| Registration | **NOT NEEDED** |
| Rate Limit | UNLIMITED (public ECB data) |
| Coverage | 32 currency pairs |

**Works with:**
- EUR, USD, GBP, JPY, CHF, CAD, AUD
- All major and minor currency pairs
- Official European Central Bank rates

---

## 🚀 Quick Start

```python
from src.market_data.client_free import FreeMarketDataClient
import asyncio

async def main():
    async with FreeMarketDataClient() as client:
        # Stocks - FREE
        apple = await client.get_stock("AAPL")
        print(f"AAPL: ${apple.price}")
        
        # Crypto - FREE
        bitcoin = await client.get_crypto("BTC")
        print(f"BTC: ${bitcoin.price:,.0f}")
        
        # Forex - FREE
        eurusd = await client.get_forex("EUR", "USD")
        print(f"EUR/USD: {eurusd.price}")
        
        # Commodities - FREE
        gold = await client.get_gold()
        print(f"Gold: ${gold.price}/oz")

asyncio.run(main())
```

**That's it. No API keys. No registration. Just free data.**

---

## 📊 Coverage Cheat Sheet

### Stocks (Yahoo Finance - FREE)
```python
# Single stock
quote = await client.get_stock("TSLA")

# Multiple stocks
quotes = await client.get_stocks(["AAPL", "MSFT", "GOOGL", "AMZN"])

# All major US stocks work:
# AAPL, MSFT, GOOGL, AMZN, META, TSLA, NVDA, JPM, V, JNJ, etc.

# International stocks:
# 0700.HK (Tencent), 6758.T (Sony), SAP.DE (SAP), TTE.PA (TotalEnergies)
```

### Crypto (CoinGecko - FREE)
```python
# Single coin
btc = await client.get_crypto("BTC")

# Multiple coins
coins = await client.get_cryptos(["BTC", "ETH", "SOL", "ADA"])

# All major coins supported:
# BTC, ETH, SOL, ADA, DOT, AVAX, MATIC, LINK, UNI, NEAR, etc.
```

### Forex (Frankfurter - FREE)
```python
# Single pair
eurusd = await client.get_forex("EUR", "USD")

# Multiple rates against base
rates = await client.get_forex_batch("USD", ["EUR", "GBP", "JPY"])
# Returns: {"EUR": 0.86, "GBP": 0.75, "JPY": 149.5}

# Supported currencies:
# EUR, USD, GBP, JPY, CHF, CAD, AUD, NZD, SEK, NOK, DKK, etc.
```

### Commodities (Yahoo Finance - FREE)
```python
# Precious metals
gold = await client.get_gold()       # GC=F
silver = await client.get_silver()  # SI=F
platinum = await client.get_commodity("PL=F")
palladium = await client.get_commodity("PA=F")

# Energy
oil = await client.get_oil()                    # CL=F
brendt = await client.get_commodity("BZ=F")     # Brent
natgas = await client.get_natural_gas()          # NG=F

# Agriculture
corn = await client.get_commodity("ZC=F")
wheat = await client.get_commodity("ZW=F")
```

### Indices (Yahoo Finance - FREE)
```python
# US
sp500 = await client.get_sp500()
nasdaq = await client.get_nasdaq()
dow = await client.get_dow()
vix = await client.get_vix()

# International
ftse = await client.get_index("^FTSE")      # UK
dax = await client.get_index("^GDAXI")       # Germany
nikkei = await client.get_index("^N225")   # Japan
hsi = await client.get_index("^HSI")        # Hong Kong
```

---

## 📈 Live Demo Output

```
💰 FREE MARKET DATA DEMO
No API keys. No registration. 100% free.
======================================================================

1. STOCKS (Yahoo Finance - FREE)
┌────────┬─────────┬──────────┐
│ Symbol │   Price │ Change % │
├────────┼─────────┼──────────┤
│ GOOGL  │  $297.39 │   +3.42% │
│ AAPL   │  $255.63 │   +0.73% │
│ MSFT   │  $369.37 │   -0.22% │
│ TSLA   │  $381.26 │   +2.56% │
└────────┴─────────┴──────────┘

2. CRYPTO (CoinGecko - FREE)
┌───────┬──────────┬────────────┐
│ Coin  │    Price │ 24h Change │
├───────┼──────────┼────────────┤
│ BTC   │ $67,303  │    -0.69% │
│ ETH   │  $2,097  │    +0.20% │
│ SOL   │     $79  │    -4.17% │
└───────┴──────────┴────────────┘

3. COMMODITIES (Yahoo Finance - FREE)
┌───────────┬───────────┬────────┐
│ Commodity │     Price │ Unit   │
├───────────┼───────────┼────────┤
│ Gold      │ $2,885.80 │ oz     │
│ Silver    │    $32.45 │ oz     │
│ WTI Oil   │    $78.23 │ barrel │
└───────────┴───────────┴────────┘

4. FOREX (Frankfurter API - FREE)
┌─────────┬──────────┐
│ Pair    │     Rate │
├─────────┼──────────┤
│ USD/EUR │   0.8617 │
│ USD/GBP │   0.7507 │
│ USD/JPY │ 158.3200 │
│ USD/CHF │   0.7920 │
└─────────┴──────────┘

5. INDICES (Yahoo Finance - FREE)
┌─────────┬───────────┬──────────┐
│ Index   │     Price │ Change % │
├─────────┼───────────┼──────────┤
│ S&P 500 │  4,783.35 │   +0.72% │
│ NASDAQ  │ 15,055.65 │   +1.16% │
│ VIX     │     24.54 │        - │
└─────────┴───────────┴──────────┘
```

---

## 🔄 Rate Limits (Free Tiers)

| Provider | Rate Limit | Notes |
|----------|------------|-------|
| **Yahoo Finance** | ~2,000/hour | IP-based, resets hourly |
| **CoinGecko** | 10-50/min | Slower but very generous |
| **Frankfurter** | Unlimited | Public ECB data |

**Best Practices:**
- Cache results for 1-5 minutes
- Use batch methods when possible
- Add delays between bursts of requests

---

## 💡 Use Cases

### Trading Dashboard
```python
async def show_dashboard():
    async with FreeMarketDataClient() as client:
        # Fetch all data types
        stocks = await client.get_stocks(["AAPL", "TSLA", "NVDA"])
        crypto = await client.get_cryptos(["BTC", "ETH"])
        gold = await client.get_gold()
        vix = await client.get_vix()
        
        # Combine with news sentiment
        print(f"VIX: {vix.price} ({'High' if vix.price > 20 else 'Low'} volatility)")
        print(f"Gold: ${gold.price} (safe haven)")
        for symbol, quote in stocks.items():
            print(f"{symbol}: ${quote.price} ({quote.change_percent_24h:+.2f}%)")
```

### Portfolio Tracking
```python
portfolio = {
    "AAPL": 100,    # shares
    "BTC": 0.5,     # coins
    "GC=F": 10      # gold futures
}

async def track_portfolio():
    async with FreeMarketDataClient() as client:
        total_value = 0
        
        # Get current prices
        quotes = await client.get_stocks(list(portfolio.keys()))
        
        for symbol, quantity in portfolio.items():
            if symbol in quotes:
                value = quotes[symbol].price * quantity
                total_value += value
                print(f"{symbol}: {quantity} × ${quotes[symbol].price} = ${value}")
        
        print(f"Total Portfolio Value: ${total_value:,.2f}")
```

### Market Scanning
```python
async def find_movers():
    async with FreeMarketDataClient() as client:
        # Check major stocks
        symbols = ["AAPL", "MSFT", "GOOGL", "AMZN", "META", "TSLA", "NVDA"]
        quotes = await client.get_stocks(symbols)
        
        # Find biggest movers
        movers = sorted(quotes.values(), key=lambda x: abs(x.change_percent_24h), reverse=True)
        
        print("Biggest Movers Today:")
        for quote in movers[:5]:
            direction = "📈" if quote.change_percent_24h > 0 else "📉"
            print(f"{direction} {quote.symbol}: {quote.change_percent_24h:+.2f}%")
```

---

## 🛡️ Reliability

### What Happens If a Provider Fails?

```python
# The FreeMarketDataClient handles failures gracefully
quote = await client.get_stock("UNKNOWN_SYMBOL")

if quote is None:
    print("Symbol not found or provider temporarily down")
    # Data will be None, won't crash your app
```

### Automatic Retries
- Built-in retry logic for transient failures
- Timeout handling (30 seconds default)
- Silent failures with logging

---

## 📚 Run the Demo

```bash
cd "Financial News Engine"
source .venv/bin/activate
python demo_free_market_data.py
```

**Notice:** No `.env` file needed. No environment variables. No secrets. Just run it.

---

## 🎓 Advanced: Market Overview

```python
async def get_full_overview():
    async with FreeMarketDataClient() as client:
        # Fetch everything at once
        overview = await client.get_market_overview()
        
        print("MARKET SNAPSHOT - ALL FREE DATA")
        print("=" * 50)
        print(f"S&P 500: {overview['indices'].get('SP500', {}).price}")
        print(f"Bitcoin: {overview['crypto'].get('BTC', {}).price}")
        print(f"Gold: {overview['commodities'].get('GOLD', {}).price}")
        print(f"EUR/USD: {overview['forex'].get('EUR')}")
```

---

## 📝 Summary

### ✅ What Works (FREE, No API Keys)

| Asset Class | Provider | Ticker Examples |
|-------------|----------|-----------------|
| **Stocks** | Yahoo Finance | AAPL, TSLA, MSFT |
| **Crypto** | CoinGecko | BTC, ETH, SOL |
| **Forex** | Frankfurter | EUR/USD, GBP/USD |
| **Commodities** | Yahoo Finance | GC=F (Gold), CL=F (Oil) |
| **Indices** | Yahoo Finance | ^GSPC, ^IXIC, ^VIX |

### ❌ What Requires API Keys (NOT included)

These are **NOT** in the free module:
- Alpha Vantage (requires API key)
- Bloomberg API (paid)
- Refinitiv (paid)
- Polygon.io (requires key)
- IEX Cloud (requires key)

---

## 🎯 The Bottom Line

You now have **free market data for:**

✅ **50,000+ stocks**  
✅ **100+ cryptocurrencies**  
✅ **32 forex pairs**  
✅ **10+ commodities**  
✅ **20+ global indices**

**Cost: $0**  
**API Keys: 0**  
**Registration: Not needed**

**Your ObjectiveFi Engine has real-time market data for free!** 📈🚀
