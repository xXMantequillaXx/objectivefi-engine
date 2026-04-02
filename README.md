# 📊 ObjectiveFi Engine

A **multi-source financial news intelligence system** that aggregates news from 97+ global sources, analyzes sentiment and political bias, and correlates with live market data.

## 🎯 Key Features

| Feature | Description |
|---------|-------------|
| 🔍 **News Aggregation** | 97 sources: STEM, Politics, War, Middle East, Commodities, Press Releases |
| ⚖️ **Bias Detection** | Per-article political bias analysis (-2 Far Left to +2 Far Right) |
| 💰 **Live Market Data** | FREE real-time prices: Stocks, Crypto, Forex, Commodities, Indices |
| 📈 **Sentiment Analysis** | NLP-powered positive/neutral/negative classification |
| 🔗 **News-Market Correlation** | See how news sentiment relates to price movements |
| 🌍 **Global Coverage** | US, EU, UK, Asia, Middle East, Latin America |

## 🚀 Quick Start

```bash
# 1. Install dependencies
cd "Financial News Engine"
python -m venv .venv
source .venv/bin/activate  # Linux/Mac
# or .venv\Scripts\activate  # Windows
pip install -r requirements.txt

# 2. Run demos
cd scripts
python pull_market_summary.py      # Get all market prices
python query_news.py               # Search specific news
python news_market_integration.py # News + market correlation
```

## 📂 Project Structure

```
📁 ObjectiveFi Engine/
├── 📁 src/                     # Core engine code
│   ├── analysis/              # 5-step analysis framework
│   ├── api/                   # FastAPI REST server
│   ├── cli/                   # Command-line interface
│   ├── core/                  # Engine orchestration
│   ├── dashboard/             # Streamlit dashboard
│   ├── market_data/           # Live market data module
│   ├── nlp/                   # NLP pipeline
│   ├── sources/               # RSS/news crawlers
│   ├── storage/               # Database layer
│   └── config.py              # Source configurations
│
├── 📁 scripts/                 # Runnable scripts
│   ├── pull_market_summary.py  # Get market prices
│   ├── query_news.py           # Search news
│   └── news_market_integration.py
│
├── 📁 demos/                   # Demo files
│   ├── demo_market_data.py
│   ├── demo_free_market_data.py
│   └── demo.py
│
├── 📁 docs/                    # Documentation
│   ├── DESIGN_SPEC.md
│   ├── QUERY_GUIDE.md
│   ├── FREE_MARKET_DATA_GUIDE.md
│   └── ...
│
├── 📁 data/                    # Data files
├── 📁 reports/                 # Generated reports
├── 📁 tests/                   # Test suite
├── 📄 README.md                # This file
└── 📄 pyproject.toml          # Project config
```

## 💻 Usage Examples

### Get Market Summary

```bash
python scripts/pull_market_summary.py
```

**Output:**
```
📊 Market Summary
═══════════════════════════════════════════
🌍 S&P 500: 6,575.32    +0.72%
📈 TSLA:     $381.26    +2.56%
₿ BTC:     $66,796     -1.24%
🥇 Gold:  $2,885/oz    +0.89%
💱 EUR/USD:   1.1557
```

### Query News

```python
from scripts.query_news import NewsQuerier
import asyncio

async def main():
    querier = NewsQuerier()
    
    # Search by keywords
    articles = await querier.query_by_keywords(["Iran", "Israel", "war"])
    
    # Search by ticker
    tsla_articles = await querier.query_by_ticker("TSLA")
    
    # Search by theme
    ai_articles = await querier.query_by_theme("ai")
    
    # Filter by bias
    center_articles = await querier.query_by_bias_range(-0.3, 0.3)

asyncio.run(main())
```

### Get Live Prices (FREE - No API Keys)

```python
from src.market_data.client_free import FreeMarketDataClient
import asyncio

async def main():
    async with FreeMarketDataClient() as client:
        # Stocks
        apple = await client.get_stock("AAPL")
        
        # Crypto
        bitcoin = await client.get_crypto("BTC")
        
        # Commodities
        gold = await client.get_gold()
        oil = await client.get_oil()
        
        # Forex
        eurusd = await client.get_forex("EUR", "USD")
        
        # Indices
        sp500 = await client.get_sp500()
        
        print(f"AAPL: ${apple.price}")
        print(f"BTC: ${bitcoin.price:,.0f}")
        print(f"Gold: ${gold.price}/oz")

asyncio.run(main())
```

## 📚 Documentation

| Document | Description |
|----------|-------------|
| [docs/FREE_MARKET_DATA_GUIDE.md](docs/FREE_MARKET_DATA_GUIDE.md) | Free market data without API keys |
| [docs/QUERY_GUIDE.md](docs/QUERY_GUIDE.md) | How to search news and market data |
| [docs/SPECIALIZED_ENGINE_SUMMARY.md](docs/SPECIALIZED_ENGINE_SUMMARY.md) | Specialized coverage details |
| [docs/DESIGN_SPEC.md](docs/DESIGN_SPEC.md) | Architecture and design |

## 🎓 The 5-Step Analysis Framework

```python
from src.analysis.synthesis import AnalysisSynthesizer

synthesizer = AnalysisSynthesizer()

# 1. Follow the Money - Track capital flows
# 2. Find the Asymmetry - Identify information gaps
# 3. Validate with Data - Cross-reference sources
# 4. Size for Asymmetry - Calculate position sizing
# 5. Build Thesis - Synthesize objective conclusion
```

## 🌍 Source Coverage

### Specialized Categories (40+ sources)
- 🔬 **STEM**: Nature, MIT Technology Review, IEEE Spectrum
- 🏛️ **Politics/IR**: Foreign Policy, CFR, Brookings, Carnegie
- ⚔️ **War**: Institute for Study of War, Defense News, Military.com
- 🕌 **Middle East**: Al Jazeera, Times of Israel, MEMRI
- ⛪ **Vatican**: Vatican News, Catholic News Agency
- 🥇 **Gold/Metals**: Kitco, World Gold Council
- 🛢️ **Energy**: OilPrice, World Oil, Rigzone

### Mainstream (50+ sources)
- 📊 **Financial**: Reuters, Bloomberg, CNBC, WSJ, FT
- 📰 **Global**: BBC, Economist, Guardian, Telegraph
- 🌏 **Regional**: Nikkei, SCMP, Caixin, Economic Times

## 💰 Free Market Data Providers

| Provider | Coverage | API Key |
|----------|----------|---------|
| **Yahoo Finance** | Stocks, indices, commodities, forex | ❌ Not needed |
| **CoinGecko** | 12,000+ cryptocurrencies | ❌ Not needed |
| **Frankfurter API** | 32 forex pairs (ECB rates) | ❌ Not needed |

**100% Free. No registration required.**

## 🔧 Technical Stack

| Component | Technology |
|-----------|------------|
| Backend | Python 3.10+, FastAPI |
| NLP | spaCy, Transformers, VADER, TextBlob |
| Data | SQLite + async storage |
| Dashboard | Streamlit |
| Scraping | BeautifulSoup, feedparser |
| CLI | Click, Rich |

## 📈 Output Formats

- **JSON**: Machine-readable data
- **Markdown**: Human-readable reports
- **REST API**: Real-time endpoints
- **Dashboard**: Interactive web UI

## 🗂️ Generated Reports

```
📁 reports/
├── 24h_global_news_*.md          # 24-hour news summaries
├── market_summary_*.json         # Market data snapshots
├── specialized_24h_*.md           # Specialized category reports
└── ...
```

## ⚡ Performance

- **News Pull**: ~200 articles/24h from working sources
- **NLP Processing**: ~2 seconds/article
- **Market Data**: ~500ms per quote
- **Rate Limits**: Respected for all free APIs

## 🤝 Contributing

This is a personal research project. Feel free to fork and modify.

## 📜 License

MIT License - See LICENSE file

## 🔗 Related

- **ObjectiveFi Engine** aggregates news from multiple perspectives
- **Article Biasometer** analyzes per-article political slant
- **Live Market Data** correlates news with price action

---

**"The more articles, the more the truth glimpses at us"**

*97 sources. 5-step framework. Objective truth.* 📈
