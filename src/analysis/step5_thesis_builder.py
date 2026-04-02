"""STEP 5: Build and Test Your Thesis

Generate testable investment hypotheses from all previous steps.
"""

import logging
from datetime import datetime, timedelta
from typing import Dict, List, Optional

from src.config import settings

logger = logging.getLogger(__name__)


class ThesisBuilder:
    """Step 5: Build and Test Your Thesis"""
    
    def __init__(self):
        self.theses = []
    
    def build_theses(self, money_tracker: dict, asymmetries: List[dict], 
                     positions: List[dict]) -> dict:
        """Generate theses from analysis results"""
        logger.info(f"Building theses from {len(asymmetries)} asymmetries")
        
        theses = []
        
        for asymmetry in asymmetries[:10]:  # Top 10
            thesis = self._create_thesis(asymmetry, money_tracker, positions)
            if thesis:
                theses.append(thesis)
        
        return {
            "theses": theses,
            "by_confidence": self._group_by_confidence(theses),
            "by_asset_class": self._group_by_asset_class(theses),
            "summary": self._create_summary(theses),
            "testable_predictions": self._extract_predictions(theses),
        }
    
    def _create_thesis(self, asymmetry: dict, money_tracker: dict,
                       positions: List[dict]) -> Optional[dict]:
        """Create a single thesis from asymmetry"""
        entity = asymmetry.get("entity", "")
        divergence = asymmetry.get("divergence", 0)
        
        if divergence < 0.2:
            return None
        
        # Determine direction
        direction = "long" if asymmetry.get("interpretation") == "bullish_left" else "short"
        
        # Find position recommendation
        position = next((p for p in positions if p.get("entity") == entity), None)
        position_size = position.get("recommended_position_size", 0.05) if position else 0.05
        
        # Build hypothesis
        if direction == "long":
            hypothesis = (f"Information asymmetry detected in {entity}. "
                         f"Market hasn't fully priced in positive developments "
                         f"(divergence: {divergence:.2f}). "
                         f"Expected price appreciation as information diffuses.")
        else:
            hypothesis = (f"Information asymmetry detected in {entity}. "
                         f"Potential negative developments not yet priced in "
                         f"(divergence: {divergence:.2f}). "
                         f"Expected price decline as information diffuses.")
        
        # Create thesis
        return {
            "id": f"thesis_{len(self.theses)}",
            "entity": entity,
            "direction": direction,
            "hypothesis": hypothesis,
            "confidence_score": asymmetry.get("asymmetry_score", 0.5),
            "asymmetry_divergence": divergence,
            "asymmetry_id": asymmetry.get("id"),
            
            # Targets (simplified)
            "entry_price": None,  # Would fetch current price
            "target_price": None,  # Would calculate based on divergence
            "stop_loss": None,  # Would calculate risk level
            "timeframe_days": 30,
            
            # Position
            "position_size": position_size,
            "position_size_pct": position_size * 100,
            
            # Falsifiable conditions
            "success_conditions": [
                f"Price moves {direction} by >10% within 30 days",
                f"Information asymmetry resolves ({divergence:.2f} -> <0.1)",
                f"Cross-source sentiment converges"
            ],
            "failure_conditions": [
                "Price moves against position by >5%",
                "No price movement for 30 days",
                "New information invalidates thesis"
            ],
            
            # Meta
            "created_at": datetime.utcnow().isoformat(),
            "status": "proposed",
            "backtest_recommendation": "pending",
        }
    
    def _group_by_confidence(self, theses: List[dict]) -> dict:
        """Group theses by confidence level"""
        high = [t for t in theses if t["confidence_score"] > 0.7]
        medium = [t for t in theses if 0.4 <= t["confidence_score"] <= 0.7]
        low = [t for t in theses if t["confidence_score"] < 0.4]
        
        return {
            "high_confidence": high,
            "medium_confidence": medium,
            "low_confidence": low,
        }
    
    def _group_by_asset_class(self, theses: List[dict]) -> dict:
        """Group theses by asset class"""
        # Simplified - assume stock for now
        by_class = {
            "stocks": [],
            "crypto": [],
            "forex": [],
            "commodities": [],
        }
        
        for thesis in theses:
            entity = thesis.get("entity", "")
            
            # Simple classification
            if any(crypto in entity.lower() for crypto in ["bitcoin", "btc", "crypto"]):
                by_class["crypto"].append(thesis)
            elif any(forex in entity.lower() for forex in ["usd", "eur", "gbp", "jpy"]):
                by_class["forex"].append(thesis)
            else:
                by_class["stocks"].append(thesis)
        
        return by_class
    
    def _create_summary(self, theses: List[dict]) -> dict:
        """Create summary of all theses"""
        if not theses:
            return {
                "total_theses": 0,
                "avg_confidence": 0,
                "long_positions": 0,
                "short_positions": 0,
            }
        
        avg_conf = sum(t["confidence_score"] for t in theses) / len(theses)
        longs = len([t for t in theses if t["direction"] == "long"])
        shorts = len([t for t in theses if t["direction"] == "short"])
        
        return {
            "total_theses": len(theses),
            "avg_confidence": avg_conf,
            "long_positions": longs,
            "short_positions": shorts,
            "total_recommended_exposure": sum(t.get("position_size", 0) for t in theses),
        }
    
    def _extract_predictions(self, theses: List[dict]) -> List[dict]:
        """Extract testable predictions"""
        predictions = []
        
        for thesis in theses:
            predictions.append({
                "thesis_id": thesis["id"],
                "entity": thesis["entity"],
                "prediction": (
                    f"{thesis['entity']} will move {thesis['direction']} "
                    f"within {thesis['timeframe_days']} days"
                ),
                "confidence": thesis["confidence_score"],
                "falsifiable_by": (
                    datetime.utcnow() + timedelta(days=thesis["timeframe_days"])
                ).isoformat(),
            })
        
        return predictions