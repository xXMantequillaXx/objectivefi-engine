# ObjectiveFi Engine - Implementation Plan

## Overview
Building the Financial News Intelligence Engine per DESIGN_SPEC.md
Target: MVP with core functionality working

---

## Phase Overview

| Phase | Task | Estimated | Dependencies |
|-------|------|-----------|--------------|
| 1 | Project scaffolding & dependencies | 30 min | None |
| 2 | Database models & storage | 45 min | Phase 1 |
| 3 | News source aggregators | 60 min | Phase 2 |
| 4 | NLP pipeline (entities + sentiment) | 60 min | Phase 3 |
| 5 | Step 1: Money Tracker | 45 min | Phase 4 |
| 6 | Step 2: Asymmetry Detector | 45 min | Phase 5 |
| 7 | Step 3: Data Validator | 45 min | Phase 6 |
| 8 | Step 4: Position Sizer | 45 min | Phase 7 |
| 9 | Step 5: Thesis Builder | 45 min | Phase 8 |
| 10 | Report Generator | 30 min | Phase 9 |
| 11 | API server (FastAPI) | 45 min | Phase 10 |
| 12 | CLI interface | 30 min | Phase 11 |
| 13 | Dashboard (Streamlit) | 60 min | Phase 12 |
| 14 | Backtesting engine | 60 min | Phase 13 |
| 15 | Integration tests & polish | 45 min | Phase 14 |

**Total Estimated: ~11 hours**

---

## Detailed Steps

### Phase 1: Project Scaffolding
**Goal:** Create project structure and install dependencies

1. Create directory structure
   - `src/` with all subdirectories
   - `tests/`
   - `reports/`
   - `data/`
   - `config/`

2. Create pyproject.toml
   - Define all dependencies
   - Set up Python 3.10+ requirement

3. Create virtual environment
   - `uv venv` or `python -m venv`
   - Install dependencies

4. Create basic files
   - `.env.example`
   - `.gitignore`
   - `README.md`

**Verification:**
- [ ] `python -c "import fastapi, sqlalchemy, feedparser"` works
- [ ] Directory structure matches spec

---

### Phase 2: Database Models
**Goal:** Define data models for articles, analysis, and reports

1. Create SQLAlchemy models
   - `Article` model
   - `Entity` model (companies, people)
   - `Analysis` model (NLP results)
   - `Report` model (hourly reports)

2. Create database connection
   - SQLite for MVP
   - Connection pooling

3. Create migration setup
   - Alembic configuration (optional for MVP)

**Verification:**
- [ ] Can create tables: `python -c "from src.storage.database import init_db; init_db()"`
- [ ] Can insert/read data

---

### Phase 3: News Aggregators
**Goal:** Fetch news from 10+ diverse sources

1. Create base aggregator class
   - Abstract base with common methods
   - Rate limiting
   - Error handling

2. Implement Tier 1 sources (Wire services)
   - Reuters RSS
   - AP News RSS
   - BBC Business RSS

3. Implement Tier 2 sources (Mainstream)
   - Bloomberg RSS
   - MarketWatch RSS
   - CNBC RSS

4. Implement Tier 3 sources (Independent)
   - ProPublica RSS
   - Intercept RSS
   - Guardian RSS

5. Deduplication logic
   - URL-based dedup
   - Title similarity

**Verification:**
- [ ] Can fetch from 5+ sources: `python -c "from src.sources import fetch_all; len(fetch_all()) > 0"`
- [ ] No duplicate articles

---

### Phase 4: NLP Pipeline
**Goal:** Extract entities and sentiment from articles

1. Entity extraction
   - Use spaCy or simple NER
   - Extract: companies, people, $ amounts, tickers

2. Sentiment analysis
   - Use TextBlob or VADER
   - Score: -1 to +1

3. Bias detection (simple version)
   - Source-based bias scoring
   - Keyword-based political lean

4. Theme classification
   - Keyword matching: earnings, m&a, crypto, etc.

**Verification:**
- [ ] Can process article: `python -c "from src.nlp import process; process(text)"`
- [ ] Returns entities, sentiment, themes

---

### Phase 5: Step 1 - Money Tracker
**Goal:** Identify capital flows and financial entities

1. Capital flow detection
   - Parse $ amounts with context
   - Identify: investment, acquisition, funding

2. Entity relationship mapping
   - Who's buying/selling
   - Sector tracking

3. Hot entity ranking
   - Most mentioned companies
   - Frequency weighting

**Verification:**
- [ ] Can extract flows from sample articles
- [ ] Generates money flow graph

---

### Phase 6: Step 2 - Asymmetry Detector
**Goal:** Find information gaps and sentiment divergence

1. Sentiment divergence analysis
   - Compare left/center/right sentiment
   - Calculate divergence score

2. Coverage gap detection
   - Stories covered by one side, not others
   - Keyword-based political filtering

3. Narrative spread analysis
   - Virality detection (indirect via source count)

**Verification:**
- [ ] Can detect asymmetries in test data
- [ ] Generates asymmetry matrix

---

### Phase 7: Step 3 - Data Validator
**Goal:** Cross-reference with market/financial data

1. Market data integration
   - Alpha Vantage for stocks
   - Yahoo Finance as backup
   - CryptoCompare for crypto

2. Validation logic
   - Check if claims match market movements
   - Correlation analysis

3. Data integrity scoring
   - Weight by verification sources

**Verification:**
- [ ] Can fetch real stock prices
- [ ] Matches claims to market data

---

### Phase 8: Step 4 - Position Sizer
**Goal:** Calculate risk-adjusted position sizes

1. Kelly Criterion calculation
   - Win probability from data
   - Payoff ratio calculation

2. Risk metrics
   - VaR estimation
   - Risk-adjusted position size

3. Asset class allocation
   - Stocks, crypto, forex recommendations

**Verification:**
- [ ] Generates position sizes for test theses
- [ ] Calculates Kelly fraction correctly

---

### Phase 9: Step 5 - Thesis Builder
**Goal:** Generate testable investment hypotheses

1. Thesis generation
   - Combine steps 1-4
   - LLM-based or template-based

2. Entry/exit criteria
   - Price targets
   - Timeframes
   - Confidence scores

3. Falsifiable predictions
   - Clear success/failure conditions

**Verification:**
- [ ] Generates structured theses
- [ ] Includes all required fields

---

### Phase 10: Report Generator
**Goal:** Create comprehensive output reports

1. Report assembler
   - Combine all step outputs
   - Generate unified narrative

2. Objective truth synthesis
   - Weight by source reliability
   - Calculate consensus

3. Multi-format export
   - JSON (machine)
   - Markdown (human)
   - Graphiti JSON (Anxiety)

**Verification:**
- [ ] Generates complete report from inputs
- [ ] All formats export correctly

---

### Phase 11: API Server
**Goal:** Headless access for AI harnesses

1. FastAPI setup
   - Routes for all endpoints
   - Pydantic models

2. Core endpoints
   - POST /run (trigger)
   - GET /reports (list)
   - GET /reports/latest

3. Background task support
   - Celery or APScheduler for hourly runs

**Verification:**
- [ ] Server starts: `uvicorn src.api.server:app`
- [ ] Endpoints respond: `curl http://localhost:8080/api/v1/status`

---

### Phase 12: CLI Interface
**Goal:** Command-line access

1. Click/Typer setup
   - Main command group
   - Subcommands for each action

2. Commands
   - `objectivefi run` (manual trigger)
   - `objectivefi status`
   - `objectivefi report` (show latest)
   - `objectivefi config`

**Verification:**
- [ ] `python -m src.cli run` works
- [ ] Shows progress with Rich

---

### Phase 13: Dashboard
**Goal:** Human-friendly web interface

1. Streamlit setup
   - Multi-page layout
   - Navigation

2. Views
   - Dashboard: Summary cards, latest report
   - Sources: Source health, bias distribution
   - Analysis: Sentiment charts, entity graph
   - Reports: Browse all reports

3. Real-time updates
   - Auto-refresh for latest data

**Verification:**
- [ ] `streamlit run src/dashboard/app.py` works
- [ ] Shows data from database

---

### Phase 14: Backtesting
**Goal:** Validate theses against historical data

1. Historical data fetch
   - Pull past prices
   - Align with thesis dates

2. Simulation engine
   - Execute trades per thesis
   - Track P&L

3. Metrics calculation
   - Sharpe ratio
   - Win rate
   - Max drawdown

**Verification:**
- [ ] Can backtest sample thesis
- [ ] Generates performance metrics

---

### Phase 15: Integration & Polish
**Goal:** Connect everything and ensure quality

1. Integration tests
   - End-to-end workflow
   - API tests with httpx

2. Error handling
   - Source failures graceful
   - Retry logic

3. Documentation
   - API docs
   - Configuration guide
   - Usage examples

**Verification:**
- [ ] Full pipeline runs: `python -m src.main --full-run`
- [ ] All tests pass: `pytest --cov`

---

## Risk Mitigation

| Risk | Mitigation |
|------|-----------|
| API rate limits exceeded | Implement caching, rotation, delays |
| NLP models too slow | Use lightweight models, cache results |
| Source goes down | Fallback sources, graceful degradation |
| Database corruption | SQLite backups, PostgreSQL option |
| Bias scoring inaccurate | Calibrate with manual review |

## Rollback Plan

If major issues:
1. Checkpoint after each phase - can revert to last working
2. Use git branches for major features
3. SQLite database is disposable - can rebuild

## Success Criteria

- [ ] Fetches from 10+ sources
- [ ] Runs full pipeline <10 minutes
- [ ] Generates hourly reports automatically
- [ ] API responds to all endpoints
- [ ] Dashboard displays data
- [ ] CLI works for manual runs
- [ ] Backtest validates theses
- [ ] Anxiety-compatible output format

---

**Status:** Ready to execute
**Starting Phase:** 1 - Project Scaffolding
