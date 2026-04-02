# ObjectiveFi ↔ Anxiety Integration Guide

## Clarification

**Anxiety** is your Ontologic RAG Graph and People Simulation Engine that uses:
- **Graphiti** + **Neo4j** for knowledge graph construction
- **OASIS** for multi-agent social simulations

This document describes how ObjectiveFi integrates with Anxiety.

## Data Flow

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
│                        Anxiety Graph Import                        │
│              POST /api/graph/ingest (Graphiti + Neo4j)           │
                              └───────────────────────────────────┘
                                                    │
                                                    ▼
                              ┌───────────────────────────────────┐
│                    OASIS Multi-Agent Simulation                      │
│        Agent Personas based on news source biases                    │
                              └───────────────────────────────────┘
```

## Output Format for Anxiety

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
    "published_at": "2026-04-01T15:00:00Z",
    "themes": ["earnings", "ai"],
    "reliability": 5
  }
}
```

#### 2. Company
```json
{
  "type": "Company",
  "attributes": {
    "name": "Apple",
    "ticker": "AAPL",
    "sector": "technology",
    "market_cap": 2800000000000
  }
}
```

#### 3. CapitalFlow
```json
{
  "type": "CapitalFlow",
  "attributes": {
    "flow_type": "acquisition|funding|investment|ipo",
    "amount_usd": 90000000000,
    "source_entity": "Acquirer",
    "target_entity": "Target Company",
    "confidence": 0.85
  }
}
```

#### 4. Thesis
```json
{
  "type": "Thesis",
  "attributes": {
    "hypothesis": "Article-based hypothesis...",
    "entity": "AAPL",
    "direction": "long|short",
    "confidence_score": 0.72,
    "timeframe_days": 30,
    "position_size_pct": 5.0
  }
}
```

#### 5. Asymmetry
```json
{
  "type": "Asymmetry",
  "attributes": {
    "entity": "Company or theme",
    "divergence_score": 0.45,
    "left_sentiment": 0.6,
    "right_sentiment": -0.2,
    "interpretation": "bullish_left|bullish_right"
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
      "sentiment_in_context": 0.3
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
  }
]
```

## Integration Code for Anxiety

### Python Connector

```python
# objectivefi/integrations/anxiety_connector.py
import httpx
from src.config import settings

class AnxietyConnector:
    def __init__(self, base_url: str = None, api_key: str = None):
        self.base_url = base_url or settings.ANXIETY_API_URL
        self.api_key = api_key or settings.ANXIETY_API_KEY
    
    async def ingest_report(self, report_id: str) -> dict:
        """Send ObjectiveFi report to Anxiety graph"""
        
        import json
        from pathlib import Path
        from src.core.report_generator import ReportGenerator
        
        # Load report
        report_path = Path(settings.REPORTS_DIR) / f"{report_id}.json"
        with open(report_path) as f:
            report = json.load(f)
        
        # Generate Anxiety-compatible graph
        report_gen = ReportGenerator()
        graph_data = report_gen.generate_anxiety_compatible(report)
        
        # Send to Anxiety API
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
        report_id: str
    ) -> dict:
        """Create OASIS simulation context from ObjectiveFi data"""
        
        context = {
            "scenario_name": f"Financial News Analysis - {report_id}",
            "environment_description": self._generate_scenario_desc(),
            "agent_personas": self._generate_bias_personas(),
            "starting_conditions": {
                "narrative_distance": 0.33,
                "hot_entities": ["AAPL", "TSLA", "BTC"],
                "sentiment_distribution": {
                    "far_left": -0.67,
                    "left": -0.08,
                    "center": 0.03,
                    "right": 0.18
                }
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
    
    def _generate_bias_personas(self) -> list:
        """Generate agent personas for OASIS based on source biases"""
        
        return [
            {
                "name": "Center_Analyst",
                "bias": 0.0,
                "source_type": "mainstream",
                "description": "Neutral financial analyst from CNBC/Reuters",
                "believes_in": ["consensus", "data"],
                "skeptical_of": ["extremes", "biases"],
                "influence_weight": 0.25
            },
            {
                "name": "Independent_Investigator",
                "bias": -0.8,
                "source_type": "independent",
                "description": "Skeptical journalist from ProPublica/Intercept",
                "believes_in": ["transparency", "regulatory action"],
                "skeptical_of": ["corporate narratives", "market efficiency"],
                "influence_weight": 0.15
            },
            {
                "name": "Contrarian_Trader",
                "bias": 1.2,
                "source_type": "alternative",
                "description": "Contrarian from alternative sources seeking hidden signals",
                "believes_in": ["hidden information", "market manipulation"],
                "skeptical_of": ["mainstream consensus", "official narratives"],
                "influence_weight": 0.10
            },
            {
                "name": "Left_Leaning_Analyst",
                "bias": -0.4,
                "source_type": "mainstream",
                "description": "BBC/Guardian-style analyst focused on inequalities",
                "believes_in": ["systemic issues", "regulation"],
                "skeptical_of": ["unregulated markets", "corporate power"],
                "influence_weight": 0.20
            },
            {
                "name": "Right_Leaning_Analyst",
                "bias": 0.5,
                "source_type": "mainstream",
                "description": "Fox/WSJ-style analyst focused on free markets",
                "believes_in": ["free markets", "deregulation"],
                "skeptical_of": ["overregulation", "government interference"],
                "influence_weight": 0.20
            },
        ]
```

### Auto-Export Configuration

Add to `.env`:
```bash
# Anxiety Integration
ANXIETY_API_URL=http://localhost:5001
ANXIETY_API_KEY=your_anxiety_api_key
AUTO_EXPORT_TO_ANXIETY=true
CREATE_SIMULATION_ON_REPORT=true
```

### Usage

```python
from objectivefi.integrations.anxiety_connector import AnxietyConnector

async def main():
    connector = AnxietyConnector()
    
    # Step 1: Run ObjectiveFi
    from src.core.engine import ObjectiveFiEngine
    engine = ObjectiveFiEngine()
    results = await engine.run_full_pipeline()
    
    # Step 2: Export to Anxiety
    report_id = results.get("report_id")
    await connector.ingest_report(report_id)
    
    # Step 3: Create OASIS simulation
    sim_context = await connector.create_simulation_context(report_id)
    print(f"Simulation created: {sim_context['id']}")
    
    # Step 4: Run OASIS simulation
    # (This would use Anxiety's OASIS infrastructure)

# The simulation now runs with agents representing different
# bias viewpoints, ingesting the news graph from ObjectiveFi
```

## Quick Start

1. **Ensure Anxiety is running:**
   ```bash
   cd /path/to/anxiety
   npm run dev  # or uv run python run.py
   ```

2. **Run ObjectiveFi with Anxiety export:**
   ```bash
   # Set in .env
   AUTO_EXPORT_TO_ANXIETY=true
   
   # Run pipeline
   python -m src.cli.commands run
   ```

3. **Verify in Anxiety's Neo4j Browser:**
   - Open http://localhost:7474
   - Query: `MATCH (n:FinancialArticle) RETURN n LIMIT 10`

4. **Run OASIS simulation:**
   ```python
   from integrations.anxiety_connector import AnxietyConnector
   
   connector = AnxietyConnector()
   await connector.create_simulation_context("RPT_20260401_160500")
   ```

## Summary

- **ObjectiveFi** = Multi-source news intelligence
- **Anxiety** = Your existing Ontologic RAG Graph + OASIS simulation
- **Integration** = ObjectiveFi feeds graph data + personas to Anxiety
- **Result** = Multi-agent simulation with agents representing different news source biases

My apologies for the confusion with the name "Ogisti" - I was looking at your existing project structure and saw various terms, but the correct name for your system is **Anxiety**.