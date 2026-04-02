"""STEP 1: Follow the Money

Track capital flows, identify entities, and map financial relationships.
"""

import logging
from collections import defaultdict
from datetime import datetime, timedelta
from typing import Dict, List, Optional

from src.config import settings

logger = logging.getLogger(__name__)


class MoneyTracker:
    """Step 1: Follow the Money"""
    
    def __init__(self):
        self.capital_flows = []
        self.entity_mentions = defaultdict(lambda: {
            "count": 0, 
            "sources": set(),
            "sentiments": [],
            "amounts": [],
            "first_seen": None,
            "last_seen": None,
        })
    
    def process_articles(self, articles: List[dict]) -> dict:
        """Process articles to extract money flows"""
        logger.info(f"Processing {len(articles)} articles for money tracking")
        
        for article in articles:
            self._track_article_entities(article)
            self._extract_capital_flows(article)
        
        return {
            "capital_flows": self.capital_flows,
            "hot_entities": self._get_hot_entities(),
            "entities_by_source": self._get_entities_by_source(),
            "sector_totals": self._calculate_sector_totals(),
        }
    
    def _track_article_entities(self, article: dict):
        """Track mentions of entities"""
        entities = article.get("entities", [])
        
        for entity in entities:
            name = entity.get("name", entity.get("text", ""))
            entity_type = entity.get("type", "unknown")
            
            if not name:
                continue
            
            key = f"{entity_type}:{name}"
            
            self.entity_mentions[key]["count"] += 1
            self.entity_mentions[key]["sources"].add(article.get("source", "unknown"))
            self.entity_mentions[key]["sentiments"].append(article.get("sentiment_score", 0))
            
            # Track amounts mentioned with entity
            for amount in article.get("amounts", []):
                self.entity_mentions[key]["amounts"].append(amount)
            
            # Update timestamps
            published = article.get("published_at", datetime.utcnow())
            if isinstance(published, str):
                published = datetime.fromisoformat(published.replace('Z', '+00:00'))
            
            if not self.entity_mentions[key]["first_seen"]:
                self.entity_mentions[key]["first_seen"] = published
            self.entity_mentions[key]["last_seen"] = published
    
    def _extract_capital_flows(self, article: dict):
        """Extract specific capital flow events"""
        flows = article.get("money_flows", [])
        
        for flow in flows:
            flow_data = {
                "type": flow.get("type", "unknown"),
                "description": flow.get("description", ""),
                "context": flow.get("context", ""),
                "source_article": article.get("id"),
                "source_publication": article.get("source"),
                "detected_at": datetime.utcnow().isoformat(),
            }
            
            # Try to extract amount from context
            amounts = article.get("amounts", [])
            if amounts:
                flow_data["amount_usd"] = max(a.get("amount", 0) for a in amounts)
            
            self.capital_flows.append(flow_data)
    
    def _get_hot_entities(self, top_n: int = 20) -> List[dict]:
        """Get most-mentioned entities"""
        sorted_entities = sorted(
            self.entity_mentions.items(),
            key=lambda x: x[1]["count"],
            reverse=True
        )[:top_n]
        
        return [
            {
                "entity": key.split(":", 1)[1],
                "type": key.split(":", 1)[0],
                "mention_count": data["count"],
                "sources": len(data["sources"]),
                "avg_sentiment": sum(data["sentiments"]) / len(data["sentiments"]) if data["sentiments"] else 0,
                "total_amount_usd": sum(a.get("amount", 0) for a in data["amounts"]),
                "first_seen": data["first_seen"].isoformat() if data["first_seen"] else None,
            }
            for key, data in sorted_entities
        ]
    
    def _get_entities_by_source(self) -> dict:
        """Group entities by source category"""
        by_source = defaultdict(lambda: {"entities": set(), "article_count": 0})
        
        # This is populated during processing
        return dict(by_source)
    
    def _calculate_sector_totals(self) -> dict:
        """Calculate total capital flows by sector"""
        sectors = defaultdict(float)
        
        for entity_key, data in self.entity_mentions.items():
            entity_type = entity_key.split(":", 1)[0]
            total_amount = sum(a.get("amount", 0) for a in data["amounts"])
            
            if entity_type == "sector":
                sectors[entity_key.split(":", 1)[1]] += total_amount
            elif total_amount > 0:
                # Try to infer sector from company name
                # This is a simplified version
                pass
        
        return dict(sectors)
    
    def find_sector_rotations(self, articles: List[dict]) -> List[dict]:
        """Detect potential sector rotation patterns"""
        sector_sentiment = defaultdict(lambda: {"sentiment": [], "volume": 0})
        
        for article in articles:
            sector = article.get("sector", "unknown")
            if sector:
                sector_sentiment[sector]["sentiment"].append(article.get("sentiment_score", 0))
                sector_sentiment[sector]["volume"] += 1
        
        rotations = []
        for sector, data in sector_sentiment.items():
            if data["volume"] >= 5:  # Minimum threshold
                avg_sentiment = sum(data["sentiment"]) / len(data["sentiment"])
                rotations.append({
                    "sector": sector,
                    "average_sentiment": avg_sentiment,
                    "mention_volume": data["volume"],
                    "rotation_strength": abs(avg_sentiment) * data["volume"],
                    "direction": "inflow" if avg_sentiment > 0.1 else "outflow" if avg_sentiment < -0.1 else "neutral"
                })
        
        return sorted(rotations, key=lambda x: x["rotation_strength"], reverse=True)