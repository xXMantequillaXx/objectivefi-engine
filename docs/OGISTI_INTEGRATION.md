# ObjectiveFi ↔ Ogisti Integration Guide

## Overview

**ObjectiveFi Engine** outputs structured data designed for seamless integration with **Ogisti** (your Ontologic RAG Graph Engine). This document describes the data flow and integration patterns.

## Data Flow Architecture

```
┌─────────────────────────────────────────────────────────────────┐
│                     ObjectiveFi Engine                            │
│  ┌─────────────┐    ┌─────────────┐    ┌─────────────────────┐    │
│  │ News Fetch  │───▶│ NLP Pipeline│───▶│ 5-Step Analysis     │    │
│  └─────────────┘    └─────────────┘    └─────────────────────┘    │
│                                                   │                │
│                         ┌─────────────────────────▼───────────┐   │
│                         │   Objective Truth Synthesis        │   │
│                         └─────────────────────────┬───────────┘   │
│                                                   │                │
└───────────────────────────────────────────────────┼────────────────┘
                                                    │
                                                    ▼
                              ┌───────────────────────────────────┐
                              │    Ogisti Graph Import API        │
                              │    POST /api/graph/ingest         │
                              └───────────────────────────────────┘
                                                    │
                                                    ▼
                              ┌───────────────────────────────────┐
                              │    Ogisti Knowledge Graph         │
                              │    (Graphiti + Neo4j)               │
                              └───────────────────────────────────┘
                                                    │
                                                    ▼
                              ┌───────────────────────────────────┐
                              │    OASIS Multi-Agent Simulation    │
                              │    Agent Personas + Context        │
                              └───────────────────────────────────┘
```

## Output Format

### Graph Nodes

#### 1. FinancialArticle
```json
{
  "type": "FinancialArticle",
  "attributes": {
    "id": "uuid",
    "title": "Article headline",
    "url": "https://example.com/article",
    "source": "Bloomberg",
    "source_category": "mainstream|independent|alternative",
    "bias_score": -0.2,
    "sentiment_score": 0.45,
    "sentiment_label": "positive",
    "published_at": "2026-04-01T15:00:00Z",
    "themes": ["earnings", "ai"],
    "reliability": 5,
    "content_summary": "Article text..."
  }
}
```

#### 2. Company
```json
{
  "type": "Company",
  "attributes": {
    "id": "company:Apple",
    "name": "Apple",
    "ticker": "AAPL",
    "sector": "technology",
    "market_cap": 2800000000000,
    "sentiment_trend": [0.1, 0.2, -0.1, 0.3]
  }
}
```

#### 3. CapitalFlow
```json
{
  "type": "CapitalFlow",
  "attributes": {
    "id": "flow:uuid",
    "flow_type": "acquisition|funding|investment|ipo",
    "amount_usd": 90000000000,
    "source_entity": "Acquirer",
    "target_entity": "Target Company",
    "announced_date": "2026-04-01T15:00:00Z",
    "confidence": 0.85,
    "validation_status": "pending"
  }
}
```

#### 4. Thesis
```json
{
  "type": "Thesis",
  "attributes": {
    "id": "thesis:uuid",
    "hypothesis": "Article-based hypothesis...",
    "entity": "AAPL",
    "direction": "long|short",
    "confidence_score": 0.72,
    "timeframe_days": 30,
    "position_size_pct": 5.0,
    "success_conditions": [...],
    "failure_conditions": [...],
    "status": "proposed|active|closed"
  }
}
```

#### 5. Asymmetry
```json
{
  "type": "Asymmetry",
  "attributes": {
    "id": "asymmetry:uuid",
    "entity": "Company or theme",
    "divergence_score": 0.45,
    "left_sentiment": 0.6,
    "right_sentiment": -0.2,
    "interpretation": "bullish_left|bullish_right",
    "magnitude": "medium"
  }
}
```

### Graph Edges

```json
[
  {
    "type": "ArticleMentionsCompany",
    "source": "article:uuid",
    "target": "company:Apple",
    "attributes": {
      "sentiment_in_context": 0.3,
      "mention_count": 3
    }
  },
  {
    "type": "CompanyReceivesCapital",
    "source": "company:Target",
    "target": "flow:uuid",
    "attributes": {
      "role": "target"
    }
  },
  {
    "type": "ThesisBasedOn",
    "source": "thesis:uuid",
    "target": "article:uuid",
    "attributes": {
      "weight": 0.8
    }
  },
  {
    "type": "ThesisTargets",
    "source": "thesis:uuid",
    "target": "company:AAPL",
    "attributes": {
      "direction": "long"
    }
  },
  {
    "type": "AsymmetryDetectedIn",
    "source": "asymmetry:uuid",
    "target": "company:Target",
    "attributes": {
      "divergence": 0.45
    }
  }
]
```

## Integration Code

### Python Integration

```python
# objectivefi/integrations/ogisti_connector.py
import httpx
from src.config import settings
from src.core.report_generator import ReportGenerator

class OgistiConnector:
    def __init__(self, base_url: str = None, api_key: str = None):
        self.base_url = base_url or settings.ANXIETY_API_URL
        self.api_key = api_key or settings.ANXIETY_API_KEY
    
    async def ingest_report(self, report_id: str) -> dict:
        """Send ObjectiveFi report to Ogisti"""
        
        # Load report
        import json
        from pathlib import Path
        
        report_path = Path(settings.REPORTS_DIR) / f"{report_id}.json"
        with open(report_path) as f:
            report = json.load(f)
        
        # Generate Ogisti-compatible graph
        report_gen = ReportGenerator()
        graph_data = report_gen.generate_ogisti_compatible(report)
        
        # Send to Ogisti
        async with httpx.AsyncClient() as client:
            response = await client.post(
                f"{self.base_url}/api/graph/ingest",
                headers={"Authorization": f"Bearer {self.api_key}"},
                json=graph_data
            )
            response.raise_for_status()
            return response.json()
    
    async def create_simulation_context(
        self,
        report_id: str,
        entities: list = None,
        theses: list = None
    ) -> dict:
        """Create OASIS simulation context from ObjectiveFi data"""
        
        context = {
            "scenario_name": f"Financial News Analysis - {report_id}",
            "environment_description": self._generate_scenario_desc(report),
            "agent_personas": self._generate_personas(report),
            "starting_conditions": {
                "market_sentiment": report["synthesis"]["reliability_weighted_sentiment"],
                "narrative_distance": report["synthesis"]["narrative_distance"]["normalized_score"],
                "hot_entities": [e["entity"] for e in report["step1"]["hot_entities"][:5]],
            },
            "constraints": {
                "timeframe_days": 30,
                "max_agents": 10,
            }
        }
        
        async with httpx.AsyncClient() as client:
            response = await client.post(
                f"{self.base_url}/api/simulation/context",
                json=context
            )
            return response.json()
    
    def _generate_scenario_desc(self, report: dict) -> str:
        """Generate OASIS scenario description"""
        synthesis = report["synthesis"]
        consensus = synthesis["consensus_reality"]
        
        return f"""
        Market scenario: {report['articles_processed']} news articles analyzed.
        Consensus level: {consensus['consensus_label']}
        Narrative distance: {synthesis['narrative_distance']['normalized_score']:.2f}
        
        Top themes: {', '.join([t[0] for t in consensus['dominant_themes'][:3]])}
        
        Agent task: Navigate this information landscape and identify 
        which narratives will become dominant vs. fade.
        """
    
    def _generate_personas(self, report: dict) -> list:
        """Generate agent personas based on source biases"""
        
        # Create personas representing different bias viewpoints
        personas = [
            {
                "name": "Center_Analyst",
                "bias": 0.0,
                "description": "Neutral financial analyst from mainstream source",
                "believes_in": ["consensus", "data"],
                "skeptical_of": ["extremes", "biases"]
            },
            {
                "name": "Independent_Investigator",
                "bias": -0.8,
                "description": "Skeptical investigative journalist from independent source",
                "believes_in": ["transparency", "regulatory action"],
                "skeptical_of": ["corporate narratives", "market efficiency"]
            },
            {
                "name": "Contrarian_Trader",
                "bias": 1.2,
                "description": "Alternative source contrarian looking for overlooked signals",
                "believes_in": ["hidden information", "market manipulation"],
                "skeptical_of": ["mainstream consensus", "official narratives"]
            },
        ]
        
        return personas


# Usage
async def main():
    connector = OgistiConnector()
    
    # Ingest latest ObjectiveFi report
    result = await connector.ingest_report("RPT_20260401_160500")
    print(f"Imported {result['nodes_imported']} nodes, {result['edges_imported']} edges")
    
    # Create simulation context
    sim_context = await connector.create_simulation_context(
        "RPT_20260401_160500"
    )
    print(f"Simulation context created: {sim_context['id']}")

if __name__ == "__main__":
    import asyncio
    asyncio.run(main())
```

### Auto-Ingest on Report Generation

```python
# Modify src/core/engine.py to auto-export to Ogisti

async def _save_results(self, session, results: dict):
    """Save results and optionally export to Ogisti"""
    
    # Generate report
    report_gen = ReportGenerator()
    report = report_gen.generate(results, datetime.utcnow(), 0)
    
    # Auto-export to Ogisti if configured
    if settings.ANXIETY_API_URL:
        from src.integrations.ogisti_connector import OgistiConnector
        
        connector = OgistiConnector()
        try:
            await connector.ingest_report(report["id"])
            logger.info(f"Report {report['id']} exported to Ogisti")
        except Exception as e:
            logger.error(f"Failed to export to Ogisti: {e}")
```

## Scheduled Integration

### Hourly Pipeline + Ogisti Sync

```python
# scheduler.py
from apscheduler.schedulers.asyncio import AsyncIOScheduler

async def hourly_pipeline():
    """Full pipeline + Ogisti sync"""
    
    # Run ObjectiveFi
    engine = ObjectiveFiEngine()
    results = await engine.run_full_pipeline()
    
    # Export to Ogisti
    if results.get("status") == "success":
        connector = OgistiConnector()
        
        # Get latest report
        from pathlib import Path
        reports = sorted(
            Path(settings.REPORTS_DIR).glob("*.json"),
            key=lambda x: x.stat().st_mtime,
            reverse=True
        )
        
        if reports:
            report_id = reports[0].stem
            await connector.ingest_report(report_id)
            
            # Optionally create simulation
            await connector.create_simulation_context(report_id)

# Schedule
scheduler = AsyncIOScheduler()
scheduler.add_job(hourly_pipeline, 'interval', hours=1)
scheduler.start()
```

## Use Cases

### 1. Multi-Agent News Analysis
- **Ogisti Role:** Run OASIS simulation with agents representing different bias viewpoints
- **ObjectiveFi Input:** Article nodes, sentiment edges, detected asymmetries
- **Result:** See how news narratives evolve when agents with different bias levels interact

### 2. Thesis Validation
- **Ogisti Role:** Simulate thesis outcomes using historical data
- **ObjectiveFi Input:** Testable theses with entry/exit conditions
- **Result:** Backtest thesis performance before real trading

### 3. Contrarian Detection
- **Ogisti Role:** Identify agents that accurately predict narrative reversals
- **ObjectiveFi Input:** Asymmetry nodes showing divergence
- **Result:** Determine which bias level is currently "right"

### 4. Scenario Planning
- **Ogisti Role:** Run "what-if" scenarios
- **ObjectiveFi Input:** Current market sentiment, consensus themes
- **Result:** Predict how information asymmetries will resolve

## API Endpoints for Integration

### ObjectiveFi Provides:

| Endpoint | Data |
|----------|------|
| `GET /api/v1/reports/latest` | Full JSON report with graph data |
| `GET /api/v1/step2/asymmetries` | Asymmetry nodes for Ogisti |
| `GET /api/v1/step5/theses` | Thesis nodes for Ogisti |
| `GET /api/v1/analysis/sentiment` | Sentiment edges per source |

### Ogisti Consumes:

| Endpoint | Action |
|----------|--------|
| `POST /api/graph/ingest` | Import ObjectiveFi graph data |
| `POST /api/simulation/context` | Create sim context from report |

## Configuration

Add to `.env`:

```bash
# Ogisti Integration
ANXIETY_API_URL=http://localhost:5001
ANXIETY_API_KEY=your_ogisti_api_key
AUTO_EXPORT_TO_OGISTI=true
CREATE_SIMULATION_ON_REPORT=true
```

## Quick Start

1. **Ensure Ogisti is running:**
   ```bash
   cd /path/to/anxiety
   npm run dev  # or docker compose up
   ```

2. **Run ObjectiveFi with export:**
   ```bash
   # Set auto-export in .env
   AUTO_EXPORT_TO_OGISTI=true
   
   # Run pipeline
   python -m src.cli.commands run
   ```

3. **Verify in Ogisti:**
   - Check Neo4j Browser: http://localhost:7474
   - Query: `MATCH (n:FinancialArticle) RETURN n LIMIT 10`

4. **Run simulation:**
   ```python
   from integrations.ogisti_connector import OgistiConnector
   
   connector = OgistiConnector()
   await connector.create_simulation_context("RPT_20260401_160500")
   ```

## Troubleshooting

### Node Duplicates
Use `MERGE` instead of `CREATE` in Ogisti to avoid duplicate nodes:
```cypher
MERGE (a:FinancialArticle {url: $url})
ON CREATE SET a = $properties
```

### Performance
Batch imports for large datasets:
```python
# Chunk imports
for chunk in chunks(nodes, 100):
    await connector.import_nodes(chunk)
```

### Sync Timing
ObjectiveFi runs hourly ➜ Ogisti simulation runs after export:
```python
# Add delay between ObjectiveFi and Ogisti
await asyncio.sleep(60)
await connector.create_simulation_context(...)
```

---

**Integration Status:** [x] Basic export  [ ] Real-time sync  [ ] Simulation automation