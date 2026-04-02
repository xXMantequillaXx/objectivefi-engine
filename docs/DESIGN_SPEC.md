# ObjectiveFi Engine - Design Specification

## Integration Context
**Companion service for Anxiety Ontologic RAG Graph Engine**
- Consumes: Financial news from diverse sources
- Produces: Structured intelligence reports that feed into Anxiety's graph
- Mode: Headless API + Human Dashboard
- Schedule: Hourly batches + On-demand via `/run` endpoint

---

## System Architecture

```
┌─────────────────────────────────────────────────────────────────────────────┐
│                         OBJECTIVEFI ENGINE v1.0                              │
│                    Financial Intelligence for Anxiety                       │
├─────────────────────────────────────────────────────────────────────────────┤
│                                                                              │
│  ┌─────────────────────────────────────────────────────────────────────────┐│
│  │                      DATA INGESTION LAYER                              ││
│  │  ┌─────────────┐ ┌─────────────┐ ┌────────────┐ ┌─────────────────────┐ ││
│  │  │MAINSTREAM   │ │INDEPENDENT  │ │ALTERNATIVE │ │OFFICIAL SOURCES     │ ││
│  │  │• Reuters    │ │• ProPublica │ │• ZeroHedge │ │• SEC EDGAR        │ ││
│  │  │• Bloomberg  │ │• Intercept  │ │• Substack  │ │• FRED API         │ ││
│  │  │• AP         │ │• The Appeal │ │• Medium    │ │• AlphaVantage     │ ││
│  │  │• WSJ        │ │• The Markup │ │• Beehiiv   │ │• CryptoCompare    │ ││
│  │  │• FT         │ │• Unicorn Riot│ │            │ │• World Bank       │ ││
│  │  │• Guardian   │ │• CalMatters│ │            │ │                    │ ││
│  │  │• BBC        │ │• Local Indy │ │            │ │                    │ ││
│  │  │• CNN/FoxBiz │ │            │ │            │ │                    │ ││
│  │  └─────────────┘ └─────────────┘ └────────────┘ └─────────────────────┘ ││
│  └─────────────────────────────────────────────────────────────────────────┘│
│                              ↓                                              │
│  ┌─────────────────────────────────────────────────────────────────────────┐│
│  │                    NORMALIZATION & ENRICHMENT                           ││
│  │  [Deduplicate] → [Extract Entities] → [Bias Score] → [Geography Tag]    ││
│  │  [Temporal Analysis] → [Sentiment by Source] → [Theme Clustering]       ││
│  └─────────────────────────────────────────────────────────────────────────┘│
│                              ↓                                              │
│  ┌─────────────────────────────────────────────────────────────────────────┐│
│  │              THE 5-STEP ANALYTICAL FRAMEWORK                            ││
│  │                                                                          ││
│  │   ┌─────────────────────────────────────────────────────────────────┐  ││
│  │   │ STEP 1: FOLLOW THE MONEY                                          │  ││
│  │   │ • Named Entity Recognition (Companies, People, $ amounts)         │  ││
│  │   │ • Capital flow tracking (Investment, M&A, Funding rounds)         │  ││
│  │   │ • Sector rotation detection                                       │  ││
│  │   │ • Insider trading patterns                                        │  ││
│  │   │ Output: Money Flow Graph (JSON)                                   │  ││
│  │   └─────────────────────────────────────────────────────────────────┘  ││
│  │                              ↓                                        │  ││
│  │   ┌─────────────────────────────────────────────────────────────────┐  ││
│  │   │ STEP 2: FIND THE ASYMMETRY                                        │  ││
│  │   │ • Cross-source sentiment divergence analysis                      │  ││
│  │   │ • Information gap detection (covered by left, not right, etc.)    │  ││
│  │   │ • Narrative spread analysis (viral vs suppressed)                 │  ││
│  │   │ • Expert opinion dispersion                                       │  ││
│  │   │ Output: Asymmetry Matrix + Information Gap Report                  │  ││
│  │   └─────────────────────────────────────────────────────────────────┘  ││
│  │                              ↓                                        │  ││
│  │   ┌─────────────────────────────────────────────────────────────────┐  ││
│  │   │ STEP 3: VALIDATE WITH DATA                                        │  ││
│  │   │ • Market data cross-reference (price movements, volume)          │  ││
│  │   │ • Economic indicator verification (earnings, GDP, inflation)       │  ││
│  │   │ • Fact-checking quantitative claims                               │  ││
│  │   │ • Correlation analysis (news → market reaction)                    │  ││
│  │   │ • SEC filing cross-reference                                       │  ││
│  │   │ Output: Validation Score + Data Integrity Report                     │  ││
│  │   └─────────────────────────────────────────────────────────────────┘  ││
│  │                              ↓                                        │  ││
│  │   ┌─────────────────────────────────────────────────────────────────┐  ││
│  │   │ STEP 4: SIZE FOR ASYMMETRY                                        │  ││
│  │   │ • Kelly Criterion position sizing                                │  ││
│  │   │ • Value at Risk (VaR) calculation                                  │  ││
│  │   │ • Risk-adjusted return potential                                  │  ││
│  │   │ • Portfolio impact assessment                                     │  ││
│  │   │ • Asset class allocation suggestion                               │  ││
│  │   │ Output: Recommended Position Size + Risk Metrics                   │  ││
│  │   └─────────────────────────────────────────────────────────────────┘  ││
│  │                              ↓                                        │  ││
│  │   ┌─────────────────────────────────────────────────────────────────┐  ││
│  │   │ STEP 5: BUILD & TEST THESIS                                       │  ││
│  │   │ • Generate testable investment hypothesis                         │  ││
│  │   │ • Define entry/exit criteria with price targets                   │  ││
│  │   │ • Create falsifiable predictions with timeframes                  │  ││
│  │   │ • Confidence scoring based on asymmetry magnitude               │  ││
│  │   │ • Backtest against historical data                                │  ││
│  │   │ Output: Structured Thesis + Backtest Results                       │  ││
│  │   └─────────────────────────────────────────────────────────────────┘  ││
│  └───────────────────────────────────────────────────────────────────────┘│
│                              ↓                                              │
│  ┌─────────────────────────────────────────────────────────────────────────┐│
│  │              OBJECTIVE TRUTH SYNTHESIS                                ││
│  │  • Weight articles by source reliability + bias inversion              ││
│  │  • Calculate consensus reality across political spectrum               ││
│  │  • Generate "narrative distance" score (how far sources diverge)       ││
│  │  • Produce unified intelligence narrative                            ││
│  │  • Flag high-confidence vs high-controversy signals                   ││
│  │  Output: Objective Truth Report (JSON + Markdown)                      ││
│  └─────────────────────────────────────────────────────────────────────────┘│
│                              ↓                                              │
│  ┌─────────────────────────────────────────────────────────────────────────┐│
│  │                      OUTPUT CHANNELS                                    ││
│  │                                                                          ││
│  │  ┌───────────────┐    ┌───────────────┐    ┌───────────────────────┐   ││
│  │  │ HEADLESS API  │    │ HUMAN DASH    │    │ ANXIETY INTEGRATION   │   ││
│  │  │• REST/JSON API│    │• Web Dashboard│    │• Graphiti compatible   │   ││
│  │  │• WebSocket    │    │• CLI Reports  │    │• Ontology enrichment   │   ││
│  │  │• MCP Server   │    │• Email digest │    │• Agent persona data     │   ││
│  │  │• Webhooks     │    │• PDF exports  │    │• Simulation inputs      │   ││
│  │  └───────────────┘    └───────────────┘    └───────────────────────┘   ││
│  └─────────────────────────────────────────────────────────────────────────┘│
│                                                                              │
└─────────────────────────────────────────────────────────────────────────────┘
```

---

## Data Sources (50+ Free Sources)

### Tier 1: Wire Services & Official (Bias: Center, Reliability: High)
| Source | Type | Bias | API/RSS | Rate Limit |
|--------|------|------|---------|------------|
| Reuters | Wire | Center | RSS | Free |
| AP News | Wire | Center | API | 250/day |
| Bloomberg | Financial | Center | RSS | Free |
| SEC EDGAR | Official | Center | API | 10/sec |
| FRED (Fed) | Official | Center | API | Free |

### Tier 2: Mainstream (Political Spectrum)
| Source | Type | Bias | API/RSS |
|--------|------|------|---------|
| WSJ | Financial | Center-Right | RSS |
| Financial Times | Financial | Center | Limited API |
| BBC Business | General | Center-Left | RSS |
| Bloomberg Business | Financial | Center | RSS |
| CNN Business | General | Center-Left | RSS |
| Fox Business | General | Center-Right | RSS |
| CNBC | Financial | Center | RSS |
| MarketWatch | Financial | Center | RSS |

### Tier 3: Independent Journalism (Bias Varies, Accountability High)
| Source | Focus | Bias | Method |
|--------|-------|------|--------|
| ProPublica | Investigative | Left | RSS |
| The Intercept | Investigative | Left | RSS |
| The Appeal | Criminal Justice | Left | RSS |
| The Markup | Tech/Investigative | Center | RSS |
| CalMatters | CA Local | Center | RSS |
| Unicorn Riot | Grassroots | Left | RSS |
| The New Humanitarian | Global Crisis | Center | RSS |
| Organized Crime & Corruption | Investigations | Center | RSS |

### Tier 4: Alternative/Underground (High Noise, Occasional Signal)
| Source | Focus | Bias | Method |
|--------|-------|------|--------|
| ZeroHedge | Finance/Conspiracy | Right | RSS |
| Substack (curated) | Essays | Mixed | RSS |
| Medium Publications | Essays | Mixed | RSS |
| HackerNews | Tech | Center | RSS |
| Reddit (r/finance, r/investing) | Crowd | Mixed | API |
| Indie Hackers | Business | Center | RSS |

### Tier 5: Financial Data (Validation Source)
| Source | Data | Free Tier |
|--------|------|-----------|
| Alpha Vantage | Stocks | 25 calls/day |
| Yahoo Finance | Stocks | Unofficial |
| CryptoCompare | Crypto | Free tier |
| FRED | Economic | Free |
| World Bank | Global | Free |

---

## Technical Stack

```
ObjectiveFi Engine/
├── src/
│   ├── __init__.py
│   ├── config.py                    # Configuration management
│   ├── main.py                      # Entry point
│   ├── scheduler.py                 # Hourly batch scheduler
│   ├── api/                         # REST API layer
│   │   ├── __init__.py
│   │   ├── server.py                # Flask/FastAPI server
│   │   ├── routes.py                # API endpoints
│   │   └── websocket.py             # Real-time updates
│   ├── core/                        # Core engine
│   │   ├── __init__.py
│   │   ├── engine.py                # Main orchestrator
│   │   └── report_generator.py      # Report generation
│   ├── sources/                     # News aggregators
│   │   ├── __init__.py
│   │   ├── base.py                  # Base class
│   │   ├── mainstream/              # Tier 2 sources
│   │   │   ├── __init__.py
│   │   │   ├── reuters.py
│   │   │   ├── bbc.py
│   │   │   ├── wsj.py
│   │   │   └── ...
│   │   ├── independent/             # Tier 3 sources
│   │   │   ├── __init__.py
│   │   │   ├── propublica.py
│   │   │   ├── theintercept.py
│   │   │   └── ...
│   │   ├── alternative/             # Tier 4 sources
│   │   │   ├── __init__.py
│   │   │   ├── zerohedge.py
│   │   │   └── substack.py
│   │   └── data/                    # Tier 5 sources
│   │       ├── __init__.py
│   │       ├── alphavantage.py
│   │       ├── yahoo.py
│   │       └── fred.py
│   ├── analysis/                  # The 5 Steps
│   │   ├── __init__.py
│   │   ├── step1_money_tracker.py      # Follow the Money
│   │   ├── step2_asymmetry_detector.py   # Find Asymmetry
│   │   ├── step3_data_validator.py       # Validate with Data
│   │   ├── step4_position_sizer.py     # Size for Asymmetry
│   │   ├── step5_thesis_builder.py       # Build Thesis
│   │   └── synthesis.py                  # Objective Truth
│   ├── nlp/                         # NLP pipeline
│   │   ├── __init__.py
│   │   ├── entity_extractor.py
│   │   ├── sentiment_analyzer.py
│   │   ├── bias_detector.py
│   │   └── theme_classifier.py
│   ├── backtesting/                 # Validation
│   │   ├── __init__.py
│   │   ├── simulator.py
│   │   └── metrics.py
│   ├── storage/                     # Data persistence
│   │   ├── __init__.py
│   │   ├── database.py              # SQLite/PostgreSQL
│   │   ├── cache.py                 # Redis
│   │   └── report_store.py
│   ├── dashboard/                   # Human interface
│   │   ├── __init__.py
│   │   ├── app.py                   # Streamlit/Dash
│   │   ├── components/              # Reusable UI
│   │   └── pages/                   # Views
│   ├── cli/                         # Command line
│   │   ├── __init__.py
│   │   └── commands.py              # Click commands
│   └── integrations/                # External hooks
│       ├── __init__.py
│       └── anxiety_connector.py     # Anxiety Graph integration
├── tests/
│   ├── unit/
│   ├── integration/
│   └── fixtures/
├── reports/                         # Generated reports
├── data/                            # Local data cache
├── config/                          # Configuration files
│   ├── sources.yaml                 # Source definitions
│   └── bias_scores.yaml             # Calibrated bias scores
├── requirements.txt
├── pyproject.toml
├── Dockerfile
└── README.md
```

---

## API Specification (Headless Mode)

### Endpoints

```yaml
# Engine Control
POST   /api/v1/engine/run           # Trigger manual run
GET    /api/v1/engine/status         # Current status
POST   /api/v1/engine/schedule       # Configure hourly batches
DELETE /api/v1/engine/schedule       # Disable batches

# News & Analysis
GET    /api/v1/news/latest           # Latest articles
GET    /api/v1/news/{id}             # Article details
GET    /api/v1/analysis/sentiment    # Sentiment by source
GET    /api/v1/analysis/asymmetry    # Current asymmetries
GET    /api/v1/analysis/entities     # Tracked entities
GET    /api/v1/analysis/themes       # Active themes

# The 5 Steps
GET    /api/v1/step1/money-flows     # Money tracking results
GET    /api/v1/step2/asymmetries     # Asymmetry detection
GET    /api/v1/step3/validations     # Data validations
GET    /api/v1/step4/positions        # Position sizing
GET    /api/v1/step5/theses          # Generated theses

# Reports
GET    /api/v1/reports              # List all reports
POST   /api/v1/reports/generate     # Generate new report
GET    /api/v1/reports/{id}          # Get report
GET    /api/v1/reports/{id}/export   # Export (PDF/JSON/MD)
GET    /api/v1/reports/latest        # Latest hourly report

# Backtesting
POST   /api/v1/backtest/run         # Run backtest on thesis
GET    /api/v1/backtest/results      # Backtest results
GET    /api/v1/backtest/metrics      # Performance metrics

# Integration
POST   /api/v1/ingest/article       # Manual article ingestion
POST   /api/v1/export/anxiety       # Export to Anxiety

# WebSocket
WS     /ws/live                     # Real-time updates
```

### Report Schema

```json
{
  "report_id": "uuid",
  "timestamp": "ISO8601",
  "period": {"start": "ISO8601", "end": "ISO8601"},
  "summary": {
    "articles_processed": 150,
    "sources_used": ["list"],
    "themes_detected": ["list"],
    "objective_truth_score": 0.82
  },
  "step1_money_tracker": {
    "capital_flows": [...],
    "hot_entities": [...],
    "sector_rotations": [...]
  },
  "step2_asymmetry_detector": {
    "asymmetries": [...],
    "information_gaps": [...],
    "sentiment_divergence_matrix": {...}
  },
  "step3_data_validator": {
    "validations": [...],
    "market_correlations": [...],
    "data_integrity_score": 0.91
  },
  "step4_position_sizer": {
    "recommendations": [...],
    "risk_metrics": {...}
  },
  "step5_thesis_builder": {
    "theses": [...],
    "backtest_results": [...]
  },
  "objective_truth_synthesis": {
    "unified_narrative": "...",
    "narrative_distance_score": 0.34,
    "confidence_levels": {...},
    "controversy_flags": [...]
  },
  "anxiety_compatible": {
    "graph_nodes": [...],
    "graph_edges": [...],
    "agent_context": {...}
  }
}
```

---

## Integration with Anxiety

### Graph Schema Extension

```yaml
# Nodes (Entity Types)
FinancialArticle:
  attributes:
    - title
    - url
    - source
    - bias_score
    - sentiment_score
    - published_at
    - themes

Company:
  attributes:
    - name
    - ticker
    - sector
    - market_cap

CapitalFlow:
  attributes:
    - amount
    - type  # investment, m&a, funding, etc.
    - date
    - confidence

Thesis:
  attributes:
    - hypothesis
    - confidence_score
    - entry_price
    - exit_price
    - timeframe

# Edges (Relationships)
ArticleMentionsCompany: Article -> Company
ArticleHasSentiment: Article -> SentimentScore
CompanyReceivesCapital: Company -> CapitalFlow
CompanyCompetesWith: Company -> Company
ThesisBasedOn: Thesis -> Article
ThesisTargets: Thesis -> Company
```

### Data Flow to Anxiety

```
ObjectiveFi Report
        ↓
[Extract graph_nodes, graph_edges]
        ↓
[Transform to Graphiti format]
        ↓
[POST to Anxiety /api/graph/ingest]
        ↓
Anxiety Graph (Neo4j)
        ↓
[Agent persona enrichment]
        ↓
OASIS Simulation
```

---

## Output Formats

### 1. JSON (Headless / API)
- Complete structured data
- Machine-readable
- Schema validated

### 2. Markdown (Human / Documentation)
- Narrative format
- Executive summary
- Detailed analysis sections
- Embed visualizations

### 3. PDF (Human / Professional)
- Styled report
- Charts and graphs
- Print-ready

### 4. Graphiti JSON (Anxiety Integration)
- Nodes and edges for import
- Ontology-compliant
- Temporal attributes

---

## Configuration

### Environment Variables

```bash
# Core
OBJECTIVEFI_ENV=development|production
OBJECTIVEFI_LOG_LEVEL=INFO

# Database
DATABASE_URL=sqlite:///data/objectivefi.db
# or DATABASE_URL=postgresql://...

# News Sources
REUTERS_RSS_URL=https://... 
AP_API_KEY=...
ALPHAVANTAGE_KEY=...
CRYPTOCOMPARE_KEY=...

# Analysis
OPENAI_API_KEY=...          # For NLP
HUGGINGFACE_KEY=...         # Alternative NLP

# Scheduling
SCHEDULER_ENABLED=true
SCHEDULER_INTERVAL_HOURS=1

# API
API_HOST=0.0.0.0
API_PORT=8080

# Anxiety Integration
ANXIETY_API_URL=http://localhost:5001
ANXIETY_API_KEY=...

# Dashboard
DASHBOARD_ENABLED=true
DASHBOARD_PORT=8501
```

---

## Dependencies

```toml
[project]
name = "objectivefi"
version = "1.0.0"
description = "Financial News Intelligence Engine"
requires-python = ">=3.10"
dependencies = [
    # Web Framework
    "fastapi>=0.104.0",
    "uvicorn[standard]>=0.24.0",
    "websockets>=12.0",
    
    # Data & Storage
    "sqlalchemy>=2.0.0",
    "alembic>=1.12.0",
    "redis>=5.0.0",
    "aiosqlite>=0.19.0",
    "asyncpg>=0.29.0",
    
    # NLP & ML
    "transformers>=4.35.0",
    "torch>=2.1.0",
    "sentence-transformers>=2.2.0",
    "spacy>=3.7.0",
    "textblob>=0.17.0",
    "nltk>=3.8.0",
    
    # RSS & Web Scraping
    "feedparser>=6.0.10",
    "beautifulsoup4>=4.12.0",
    "requests>=2.31.0",
    "aiohttp>=3.9.0",
    "playwright>=1.40.0",
    "newspaper3k>=0.2.8",
    
    # Financial Data
    "yfinance>=0.2.28",
    "alpha-vantage>=2.3.1",
    
    # Dashboard
    "streamlit>=1.28.0",
    "plotly>=5.18.0",
    "altair>=5.2.0",
    
    # Scheduling
    "apscheduler>=3.10.4",
    
    # CLI
    "click>=8.1.0",
    "rich>=13.7.0",
    "typer>=0.9.0",
    
    # Utils
    "pydantic>=2.5.0",
    "python-dotenv>=1.0.0",
    "pyyaml>=6.0.1",
    "python-dateutil>=2.8.2",
    "tenacity>=8.2.3",
    "httpx>=0.25.0",
    
    # Export  
    "markdown>=3.5.0",
    "weasyprint>=60.0",
    "jinja2>=3.1.0",
    
    # Testing
    "pytest>=7.4.0",
    "pytest-asyncio>=0.21.0",
    "pytest-cov>=4.1.0",
    "respx>=0.20.0",
]
```

---

## Development Phases

### Phase 1: Core Infrastructure (Week 1)
- [ ] Project scaffolding
- [ ] Database models
- [ ] API server setup
- [ ] Configuration management

### Phase 2: Data Ingestion (Week 2)
- [ ] RSS/Atom parser
- [ ] Web scraping framework
- [ ] Source implementations (Tier 1-3)
- [ ] Deduplication logic
- [ ] Article storage

### Phase 3: NLP Pipeline (Week 2-3)
- [ ] Entity extraction (spaCy/Transformers)
- [ ] Sentiment analysis
- [ ] Bias detection
- [ ] Theme classification
- [ ] Text normalization

### Phase 4: The 5 Steps (Week 3-4)
- [ ] Step 1: Money Tracker
- [ ] Step 2: Asymmetry Detector
- [ ] Step 3: Data Validator
- [ ] Step 4: Position Sizer
- [ ] Step 5: Thesis Builder
- [ ] Synthesis Engine

### Phase 5: Backtesting (Week 4)
- [ ] Historical data fetch
- [ ] Position simulation
- [ ] Performance metrics
- [ ] Results storage

### Phase 6: Output & Integration (Week 5)
- [ ] Report generation
- [ ] Dashboard (Streamlit)
- [ ] CLI tools
- [ ] Anxiety connector

### Phase 7: Polish & Deploy (Week 6)
- [ ] Testing
- [ ] Documentation
- [ ] Docker packaging
- [ ] Deployment scripts

---

## Success Metrics

- **Coverage**: 50+ sources across political spectrum
- **Freshness**: New articles within 15 minutes of publish
- **Accuracy**: >90% entity extraction precision
- **Asymmetry Detection**: Identify >70% of actual information gaps
- **Validation**: >85% correlation between predicted and actual market moves
- **Speed**: Full pipeline <10 minutes for hourly batch
- **Integration**: Seamless Anxiety graph population

---

## Approved Implementation

Spec complete. Ready for build phase. Proceed to `/skill:writing-plans` → `/skill:executing-plans`.
