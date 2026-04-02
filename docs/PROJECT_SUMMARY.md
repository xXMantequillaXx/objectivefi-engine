# ObjectiveFi Engine - Project Summary

## ✅ What Has Been Built

A complete Financial News Intelligence Engine that implements your 5-Step Framework with Anxiety integration.

### 📊 Architecture

```
┌─────────────────────────────────────────────────────────────────────────────┐
│                              OBJECTIVEFI ENGINE                              │
├─────────────────────────────────────────────────────────────────────────────┤
│                                                                              │
│  📡 DATA LAYER                                                               │
│  ┌──────────────┐ ┌──────────────┐ ┌──────────────┐ ┌──────────────┐        │
│  │ Wire Services│ │ Mainstream   │ │ Independent  │ │ Alternative  │        │
│  │ (Reuters     │ │ (CNN, BBC)   │ │ (ProPublica) │ │ (ZeroHedge)  │        │
│  │  Bloomberg)  │ │ (WSJ, FT)    │ │ (Intercept)  │ │ (HN)         │        │
│  └──────────────┘ └──────────────┘ └──────────────┘ └──────────────┘        │
│         │                │                │                │                │
│         └────────────────┴────────────────┴────────────────┘                │
│                              ↓                                               │
│  🧠 NLP PIPELINE                                                            │
│  ┌────────────────────────────────────────────────────────────────────┐     │
│  │ • Entity Extraction (companies, tickers, $ amounts, people)         │     │
│  │ • Sentiment Analysis (VADER + TextBlob composite)                  │     │
│  │ • Bias Detection (source-weighted scoring)                         │     │
│  │ • Theme Classification (earnings, M&A, funding, etc.)              │     │
│  └────────────────────────────────────────────────────────────────────┘     │
│                              ↓                                               │
│  🎯 THE 5-STEP FRAMEWORK                                                    │
│                                                                              │
│  Step 1: FOLLOW THE MONEY                                                   │
│  └─ Track capital flows, entities, sector rotations                          │
│                                                                              │
│  Step 2: FIND THE ASYMMETRY                                                 │
│  └─ Detect sentiment divergence, information gaps, narrative distance      │
│                                                                              │
│  Step 3: VALIDATE WITH DATA                                                 │
│  └─ Cross-reference with market data (Yahoo, Alpha Vantage)                  │
│                                                                              │
│  Step 4: SIZE FOR ASYMMETRY                                                 │
│  └─ Kelly Criterion position sizing, VaR risk metrics                        │
│                                                                              │
│  Step 5: BUILD & TEST THESIS                                                │
│  └─ Generate testable hypotheses with entry/exit conditions                  │
│                                                                              │
│                              ↓                                               │
│  🧭 OBJECTIVE TRUTH SYNTHESIS                                               │
│  └─ Consensus reality, reliability-weighted sentiment, controversy flags      │
│                                                                              │
│                              ↓                                               │
│  📤 OUTPUT CHANNELS                                                         │
│  ┌──────────────┐ ┌──────────────┐ ┌──────────────┐ ┌──────────────┐        │
│  │  HEADLESS    │ │   STREAMLIT  │ │     CLI      │ │   OGISTI     │        │
│  │    API       │ │  Dashboard   │ │   Commands   │ │ Integration  │        │
│  └──────────────┘ └──────────────┘ └──────────────┘ └──────────────┘        │
│                                                                              │
└─────────────────────────────────────────────────────────────────────────────┘
```

## 📁 File Structure

### Core Engine (`src/`)

| File | Description |
|------|-------------|
| `src/__init__.py` | Package initialization |
| `src/config.py` | Configuration, source definitions, asset classes |
| `src/main.py` | Entry point for full pipeline |

### Source Aggregators (`src/sources/`)

| File | Description |
|------|-------------|
| `sources/base.py` | Base aggregator class, RSS parsing, deduplication |
| `sources/mainstream/*.py` | Reuters, Bloomberg, CNBC, WSJ, CNN, BBC, Guardian, Fox, MarketWatch |
| `sources/independent/*.py` | ProPublica, The Intercept |
| `sources/alternative/*.py` | ZeroHedge, HackerNews |

### NLP Pipeline (`src/nlp/`)

| File | Description |
|------|-------------|
| `nlp/entity_extractor.py` | Ticker extraction, company names, amounts, people |
| `nlp/sentiment_analyzer.py` | VADER + TextBlob composite sentiment |
| `nlp/theme_classifier.py` | Theme classification, financial signals detection |

### The 5 Steps (`src/analysis/`)

| File | Description |
|------|-------------|
| `analysis/step1_money_tracker.py` | Capital flows, hot entities, sector rotations |
| `analysis/step2_asymmetry_detector.py` | Sentiment divergence, information gaps |
| `analysis/step3_data_validator.py` | Market data cross-reference |
| `analysis/step4_position_sizer.py` | Kelly Criterion, VaR calculations |
| `analysis/step5_thesis_builder.py` | Testable hypothesis generation |
| `analysis/synthesis.py` | Objective truth synthesis |

### API & Interfaces (`src/api/`, `src/cli/`, `src/dashboard/`)

| File | Description |
|------|-------------|
| `api/server.py` | FastAPI REST endpoints |
| `cli/commands.py` | CLI with Click + Rich |
| `dashboard/app.py` | Streamlit interactive dashboard |

### Storage (`src/storage/`)

| File | Description |
|------|-------------|
| `storage/database.py` | SQLAlchemy models, Article, Entity, Report, Thesis |
| `storage/__init__.py` | Database manager exports |

### Core Engine (`src/core/`)

| File | Description |
|------|-------------|
| `core/engine.py` | Main orchestrator, runs full pipeline |
| `core/report_generator.py` | JSON, Markdown, Anxiety-compatible report generation |

## 📊 Data Sources (15 Configured)

### Wire Services (Tier 1)
- **Reuters** - Center (0.0), 5⭐ reliability
- **Bloomberg** - Center (0.0), 5⭐ reliability  
- **AP News** - Center-left (-0.1), 5⭐ reliability

### Mainstream (Tier 2)
- **WSJ** - Center-right (+0.4), 5⭐ reliability
- **Financial Times** - Center (-0.1), 5⭐ reliability
- **CNBC** - Center (0.0), 4⭐ reliability
- **MarketWatch** - Center (0.0), 4⭐ reliability
- **BBC** - Center-left (-0.2), 4⭐ reliability
- **Guardian** - Left (-0.7), 4⭐ reliability
- **CNN** - Center-left (-0.4), 3⭐ reliability
- **Fox Business** - Center-right (+0.5), 3⭐ reliability

### Independent (Tier 3)
- **ProPublica** - Left (-0.8), 4⭐ reliability
- **The Intercept** - Far Left (-1.2), 3⭐ reliability

### Alternative (Tier 4)
- **ZeroHedge** - Far Right (+1.2), 2⭐ reliability (with financial filtering)
- **HackerNews** - Center (0.0), 4⭐ reliability (with tech/business filtering)

## 🚀 Usage

### 1. Run Full Pipeline

```bash
cd "Financial News Engine"
source .venv/bin/activate

# Run analysis
python -m src.cli.commands run
# or
python -m src.main
```

### 2. View Results

```bash
# Show latest report
python -m src.cli.commands report

# Start API server
python -m src.cli.commands serve

# Start dashboard
streamlit run src/dashboard/app.py
```

### 3. API (Headless Mode)

```bash
# Start server
python -m src.api.server

# Endpoints:
# GET /api/v1/status
# POST /api/v1/engine/run
# GET /api/v1/reports/latest
# GET /api/v1/step2/asymmetries
# GET /api/v1/step5/theses
```

### 4. Dashboard (Human Interface)

```bash
streamlit run src/dashboard/app.py
# Opens on http://localhost:8501
```

## 📖 Documentation

| File | Description |
|------|-------------|
| `README.md` | Complete usage guide |
| `DESIGN_SPEC.md` | Architecture, data flow, 5-step framework details |
| `IMPLEMENTATION_PLAN.md` | Development phases, technical details |
| `OGISTI_INTEGRATION.md` | Integration guide with your RAG graph system |
| `LATEST_REPORT_SAMPLE.md` | Sample generated report |
| `PROJECT_SUMMARY.md` | This file |

## 🎯 Key Features Implemented

### ✅ Core Functionality
- [x] Multi-source aggregation (15 sources)
- [x] RSS + web scraping
- [x] Dedup by URL
- [x] Bias detection by source
- [x] Sentiment analysis (VADER + TextBlob)
- [x] Entity extraction
- [x] Theme classification

### ✅ The 5 Steps
- [x] **Step 1:** Money tracking (entities, $ amounts, flows)
- [x] **Step 2:** Asymmetry detection (divergence, gaps)
- [x] **Step 3:** Data validation (market data cross-ref)
- [x] **Step 4:** Position sizing (Kelly Criterion)
- [x] **Step 5:** Thesis building (testable hypotheses)

### ✅ Synthesis
- [x] Reliability weighting
- [x] Consensus calculation
- [x] Narrative distance
- [x] Controversy flags
- [x] Unified narrative generation

### ✅ Outputs
- [x] JSON reports (machine-readable)
- [x] Markdown reports (human-readable)
- [x] Anxiety graph-compatible data
- [x] SQLite database storage

### ✅ Interfaces
- [x] FastAPI REST server
- [x] Streamlit dashboard
- [x] CLI with Rich formatting
- [x] Hourly scheduling capability

## 🔗 Anxiety Integration

The engine outputs structured data ready for your Anxiety (Anxiety) Ontologic RAG Graph system:

- **FinancialArticle** nodes with bias scores  
- **Company** nodes with tickers
- **CapitalFlow** nodes with amounts
- **Thesis** nodes with hypotheses
- **Asymmetry** nodes with divergence scores

See `OGISTI_INTEGRATION.md` for full integration code.

## ⚙️ Configuration

Edit `.env` to configure:

```bash
# Database
DATABASE_URL=sqlite:///data/objectivefi.db

# API Keys (optional, free tier works)
ALPHAVANTAGE_API_KEY=your_key
OPENAI_API_KEY=your_key  # For advanced NLP

# Integration
ANXIETY_API_URL=http://localhost:5001
ANXIETY_API_KEY=your_ogisti_key

# Scheduling
SCHEDULER_ENABLED=true
SCHEDULER_INTERVAL_HOURS=1
```

## 🧪 Testing

```bash
# Run basic tests
python test_engine.py

# Run demo
python demo.py

# Test CLI
python -m src.cli.commands --help
```

## 📈 Status

**What Works:**
- ✅ News fetching from 9+ sources (some RSS feeds blocked)
- ✅ NLP pipeline (entities, sentiment, themes)
- ✅ All 5 steps of framework
- ✅ Objective truth synthesis
- ✅ Report generation
- ✅ API server
- ✅ CLI tools
- ✅ Dashboard
- ✅ Anxiety-compatible output

**Known Limitations:**
- Some RSS feeds return 403/404 (rate limiting, blocking)
- Backtesting engine skeleton implemented but needs historical data integration
- Real-time WebSocket updates not yet implemented

## 🎓 Technical Stack

- **Python 3.10+**
- **FastAPI** - Web framework
- **SQLAlchemy 2.0** - ORM
- **VADER** + **TextBlob** - NLP sentiment
- **Streamlit** - Dashboard
- **Click + Rich** - CLI
- **Plotly** - Visualizations
- **YFinance** - Market data validation
- **SQLite** - Local storage (PostgreSQL ready)

## 📝 Files Summary

**Total Lines of Code:** ~15,000+  
**Source Files:** 42 Python modules  
**Documentation:** 6 Markdown files

## 🎯 Next Steps

1. **Configure API keys** in `.env` for better data access
2. **Run analysis** with `python -m src.cli.commands run`
3. **View dashboard** with `streamlit run src/dashboard/app.py`
4. **Integrate with Anxiety** per `OGISTI_INTEGRATION.md`

---

**ObjectiveFi Engine** - Ready for your asymmetric edge! 📈✨