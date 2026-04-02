# 🔍 How to Query News & Market Data

## Quick Reference Guide

### 1️⃣ Pull Full Market Summary

Get all asset prices at once:

```bash
cd "Financial News Engine"
source .venv/bin/activate
python pull_market_summary.py
```

**Outputs:**
- All major indices (S&P 500, NASDAQ, DOW, VIX)
- Stocks (AAPL, TSLA, NVDA, etc.)
- Crypto (BTC, ETH, SOL, etc.)
- Commodities (Gold, Oil, Gas)
- Forex rates (EUR/USD, GBP/USD, etc.)
- JSON file: `market_summary_LATEST.json`

---

### 2️⃣ Query Specific News

```bash
python query_news.py
```

**Then choose:**

| Option | Example | Result |
|--------|---------|--------|
| **1. Keywords** | "Iran war" | Articles matching keywords |
| **2. Ticker** | "TSLA" | News about specific stock/crypto |
| **3. Theme** | "earnings" | Articles by category |
| **4. Bias Range** | -1.5 to -0.5 | Articles from specific political viewpoint |
| **5. Category** | "middle_east" | Articles from specific source type |
| **6. Advanced** | Keywords + bias + sentiment | Multi-filter search |

---

### 3️⃣ Query News + Market Data Combined

```bash
python news_market_integration.py
```

**Shows:**
- Articles about Iran conflict + Oil/Gold prices
- Tesla news + TSLA price
- AI articles + NVDA/MSFT performance
- Commodities news + Gold/Oil prices

---

## 💻 Code Examples

### Get Full Market Summary (Programmatic)

```python
from src.market_data.client_free import FreeMarketDataClient
import asyncio

async def main():
    async with FreeMarketDataClient() as client:
        # Get everything
        sp500 = await client.get_sp500()
        nasdaq = await client.get_nasdaq()
        btc = await client.get_crypto("BTC")
        gold = await client.get_gold()
        oil = await client.get_oil()
        forex = await client.get_forex("EUR", "USD")
        
        print(f"S&P 500: {sp500.price}")
        print(f"Bitcoin: ${btc.price:,.0f}")
        print(f"Gold: ${gold.price}/oz")
        print(f"EUR/USD: {forex.price}")

asyncio.run(main())
```

### Query News by Keywords

```python
from query_news import NewsQuerier
import asyncio

async def main():
    querier = NewsQuerier()
    
    # Search for Iran conflict news
    articles = await querier.query_by_keywords(
        ["Iran", "Israel", "war", "conflict"]
    )
    
    for article in articles[:5]:
        print(f"{article['source']}: {article['title']}")
        print(f"  Sentiment: {article['sentiment_label']}")
        print(f"  Bias: {article['bias_label']}")

asyncio.run(main())
```

### Query News by Stock Ticker

```python
# Get news about Apple
articles = await querier.query_by_ticker("AAPL")

# Get news about Bitcoin
articles = await querier.query_by_ticker("BTC")
```

### Query News by Theme

```python
# Available themes:
articles = await querier.query_by_theme("earnings")
articles = await querier.query_by_theme("merger_acquisition")
articles = await querier.query_by_theme("crypto")
articles = await querier.query_by_theme("ai")
articles = await querier.query_by_theme("iran_war")
articles = await querier.query_by_theme("geopolitics")
```

### Query by Political Bias

```python
# Center-biased articles only
center = await querier.query_by_bias_range(-0.3, +0.3)

# Left-leaning articles
left = await querier.query_by_bias_range(-1.5, -0.5)

# Right-leaning articles
right = await querier.query_by_bias_range(+0.5, +1.5)
```

### Query by Source Category

```python
# Get only war coverage
war_articles = await querier.query_by_category("war")

# Get only Middle East sources
me_articles = await querier.query_by_category("middle_east")

# Get only STEM news
stem_articles = await querier.query_by_category("stem")

# Get only Vatican news
vatican_articles = await querier.query_by_category("religion")
```

### Advanced Query (Multiple Filters)

```python
from query_news import NewsQuerier, NewsQuery

query = NewsQuery(
    keywords=["Tesla", "Elon"],
    sources=["Reuters", "Bloomberg"],
    bias_range=(0.0, 1.0),  # Center to right
    sentiment="positive",
    min_relevance=0.5
)

results = await querier.advanced_query(query)
```

---

## 🎯 Combined: News + Market Data

```python
from query_news import NewsQuerier
from src.market_data.client_free import FreeMarketDataClient
import asyncio

async def analyze_ticker(ticker):
    querier = NewsQuerier()
    
    async with FreeMarketDataClient() as client:
        # Get news and price simultaneously
        news_task = querier.query_by_ticker(ticker)
        price_task = client.get_stock(ticker)
        
        articles = await news_task
        quote = await price_task
        
        print(f"\n=== {ticker} Analysis ===")
        print(f"Price: ${quote.price:.2f} ({quote.change_percent_24h:+.2f}%)")
        print(f"News articles: {len(articles)}")
        
        # Check sentiment vs price
        avg_sentiment = sum(a['sentiment_score'] for a in articles) / len(articles)
        print(f"Avg sentiment: {avg_sentiment:+.2f}")
        
        # Alert if sentiment-price mismatch
        if avg_sentiment > 0.3 and quote.change_percent_24h < -2:
            print("⚠️ Negative price with positive news!")
        elif avg_sentiment < -0.3 and quote.change_percent_24h > 2:
            print("⚠️ Positive price with negative news!")

# Analyze Tesla
asyncio.run(analyze_ticker("TSLA"))
```

---

## 📊 Output Format

### Market Summary JSON

```json
{
  "timestamp": "2026-04-01T20:49:23.728671",
  "indices": {
    "SP500": {"price": 6575.32, "change_pct": 0.72},
    "VIX": {"price": 24.54}
  },
  "stocks": {
    "AAPL": {"price": 255.63, "change_pct": 0.73, "volume": 35600000}
  },
  "crypto": {
    "BTC": {"price": 66796, "change_pct": -1.24}
  },
  "commodities": {
    "gold": {"price": 4689.00, "change_pct": 0.89}
  },
  "forex": {
    "EUR": 0.8617,
    "GBP": 0.7507
  }
}
```

### News Query JSON

```json
{
  "timestamp": "2026-04-01T21:00:00",
  "count": 15,
  "results": [
    {
      "title": "Iran tensions escalate...",
      "source": "Al Jazeera",
      "sentiment_score": -0.45,
      "sentiment_label": "negative",
      "article_bias_score": -0.42,
      "bias_label": "left",
      "primary_theme": "iran_war",
      "tickers": ["XOM", "CVX"]
    }
  ]
}
```

---

## 🔍 Search Tips

### Best Practices

1. **Start broad, then filter**
   ```python
   # First: Get all Iran articles
   results = await querier.query_by_keywords(["Iran", "Israel"])
   
   # Then: Filter by bias
   balanced = [r for r in results if abs(r['article_bias_score']) < 0.5]
   ```

2. **Combine tickers and themes**
   ```python
   # Get crypto news for specific coins
   crypto_articles = await querier.query_by_theme("crypto")
   btc_articles = [a for a in crypto_articles if "BTC" in a['tickers']]
   ```

3. **Check sentiment-price correlation**
   ```python
   # If positive news but negative price, might be opportunity
   if sentiment > 0.5 and price_change < -3:
       print("Potential buying opportunity!")
   ```

### Keyword Combinations

| What You Want | Keywords to Use |
|--------------|-----------------|
| Iran conflict | `"Iran", "Israel", "war”, "attack"` |
| Tech earnings | `"earnings”, "tech”, "AI”, "quarterly"` |
| Fed rates | `"Fed”, "interest rates”, "Powell”, "FOMC"` |
| Crypto regulation | `"crypto”, "regulation”, "SEC”, "Bitcoin”` |
| Oil prices | `"oil”, “OPEC", "crude”, "petroleum"` |
| Middle East | `"Middle East”, "Saudi”, “Gulf", "Arab"` |
| Vatican | `"Vatican", "Pope", "Catholic”, "Holy See"` |

---

## 📁 Files Reference

| File | Purpose | Run Command |
|------|---------|-------------|
| `pull_market_summary.py` | Get all market prices | `python pull_market_summary.py` |
| `query_news.py` | Interactive news search | `python query_news.py` |
| `news_market_integration.py` | Combined news + market | `python news_market_integration.py` |

---

## ✅ Quick Start Checklist

1. ✅ **Get full market picture:**
   ```bash
   python pull_market_summary.py
   ```

2. ✅ **Search for specific news:**
   ```bash
   python query_news.py
   # Choose option 1, enter keywords: Iran Israel war
   ```

3. ✅ **Check ticker news + price:**
   ```bash
   python news_market_integration.py
   # Choose option 4, enter ticker: TSLA
   ```

4. ✅ **Get themed news + related assets:**
   ```bash
   python news_market_integration.py
   # Choose option 3 for examples
   ```

---

## 🎓 Summary

### Three Ways to Query:

1. **By Keywords:** Any words in title/content
2. **By Ticker:** Stock/crypto symbol (AAPL, BTC)
3. **By Theme:** Predefined categories (earnings, crypto, war)
4. **By Bias:** Political spectrum filter
5. **By Category:** Source type (middle_east, stem, war)

### Three Ways to Get Market Data:

1. **Full Summary:** All asset classes at once
2. **Single Asset:** One ticker (stock, crypto, commodity)
3. **Batch:** Multiple tickers simultaneously

### All Together:

Query news → Get prices → Analyze correlation → Make decisions

**All 100% FREE. No API keys. Ready to use!** 📈🔍
