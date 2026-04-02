"""STEP 4: Size for Asymmetry

Calculate risk-adjusted position sizes based on asymmetry magnitude.
"""

import logging
import math
from typing import Dict, List, Optional

logger = logging.getLogger(__name__)


class PositionSizer:
    """Step 4: Size for Asymmetry"""
    
    def __init__(self):
        self.positions = []
    
    def calculate_positions(self, asymmetries: List[dict], theses: List[dict]) -> dict:
        """Calculate position sizes for identified asymmetries"""
        logger.info(f"Calculating positions for {len(asymmetries)} asymmetries")
        
        recommendations = []
        
        for asymmetry in asymmetries:
            entity = asymmetry.get("entity", "")
            divergence = asymmetry.get("divergence", 0)
            
            if divergence < 0.2:
                continue  # Skip weak signals
            
            # Calculate Kelly criterion
            win_prob = self._estimate_win_probability(asymmetry)
            payoff_ratio = self._calculate_payoff_ratio(divergence)
            kelly = self._kelly_criterion(win_prob, payoff_ratio)
            
            # Adjust Kelly (half Kelly is common)
            position_size = kelly * 0.5
            
            # Cap at reasonable maximum
            position_size = min(position_size, 0.25)  # Max 25% of portfolio
            
            recommendations.append({
                "entity": entity,
                "asymmetry_divergence": divergence,
                "asymmetry_score": asymmetry.get("asymmetry_score", 0),
                "win_probability": win_prob,
                "payoff_ratio": payoff_ratio,
                "kelly_fraction": kelly,
                "recommended_position_size": position_size,  # 0-1, fraction of portfolio
                "position_size_pct": position_size * 100,  # Percentage
                "confidence": self._calculate_confidence(asymmetry),
                "direction": asymmetry.get("interpretation", "unknown"),
            })
        
        return {
            "recommendations": sorted(recommendations, key=lambda x: x["asymmetry_score"], reverse=True),
            "risk_summary": self._calculate_risk_summary(recommendations),
            "portfolio_adjustments": self._calculate_portfolio_adjustments(recommendations),
        }
    
    def _estimate_win_probability(self, asymmetry: dict) -> float:
        """Estimate probability of profitable trade"""
        divergence = asymmetry.get("divergence", 0)
        score = asymmetry.get("asymmetry_score", 0)
        
        # Base probability on divergence and score
        base_prob = 0.5 + (divergence * 0.3) + (score * 0.1)
        
        # Clamp to reasonable range
        return min(max(base_prob, 0.1), 0.9)
    
    def _calculate_payoff_ratio(self, divergence: float) -> float:
        """Calculate potential payoff ratio (2:1, 3:1, etc.)"""
        # Higher divergence = higher potential payoff
        base_ratio = 2.0
        bonus = divergence * 2.0
        return base_ratio + bonus
    
    def _kelly_criterion(self, win_prob: float, payoff_ratio: float) -> float:
        """Calculate Kelly criterion optimal bet size"""
        if payoff_ratio <= 0:
            return 0
        
        # Kelly formula: f* = (p*b - q) / b
        # where p = win prob, q = loss prob (1-p), b = payoff ratio
        p = win_prob
        q = 1 - p
        b = payoff_ratio
        
        kelly = (p * b - q) / b
        
        return max(kelly, 0)  # Don't recommend negative positions
    
    def _calculate_confidence(self, asymmetry: dict) -> float:
        """Calculate confidence in the position"""
        score = asymmetry.get("asymmetry_score", 0)
        divergence = asymmetry.get("divergence", 0)
        
        # Normalize and combine
        return min((score + divergence) / 2, 1.0)
    
    def _calculate_risk_summary(self, recommendations: List[dict]) -> dict:
        """Calculate overall risk metrics"""
        if not recommendations:
            return {
                "total_exposure": 0,
                "avg_position_size": 0,
                "max_position_size": 0,
                "risk_level": "none",
            }
        
        total_exposure = sum(r["recommended_position_size"] for r in recommendations)
        avg_size = total_exposure / len(recommendations)
        max_size = max(r["recommended_position_size"] for r in recommendations)
        
        # Risk level
        if total_exposure > 0.8:
            risk_level = "very_high"
        elif total_exposure > 0.6:
            risk_level = "high"
        elif total_exposure > 0.4:
            risk_level = "medium"
        else:
            risk_level = "low"
        
        return {
            "total_exposure": total_exposure,
            "avg_position_size": avg_size,
            "max_position_size": max_size,
            "num_positions": len(recommendations),
            "risk_level": risk_level,
        }
    
    def _calculate_portfolio_adjustments(self, recommendations: List[dict]) -> List[dict]:
        """Calculate specific portfolio adjustments"""
        adjustments = []
        
        for rec in recommendations[:5]:  # Top 5
            size_pct = rec.get("position_size_pct", 0)
            
            if size_pct < 1:
                adjustment = "watch"
            elif size_pct < 5:
                adjustment = "small_position"
            elif size_pct < 10:
                adjustment = "medium_position"
            else:
                adjustment = "large_position"
            
            adjustments.append({
                "entity": rec["entity"],
                "size_pct": size_pct,
                "action": adjustment,
                "confidence": rec.get("confidence", 0),
            })
        
        return adjustments