"""Objective Truth Synthesis

Combine all perspectives to generate an objective, utilizable truth.
"""

import logging
from typing import Dict, List

logger = logging.getLogger(__name__)


class ObjectiveTruthSynthesizer:
    """Synthesize objective truth from multiple sources"""
    
    def __init__(self):
        pass
    
    def synthesize(
        self,
        articles: List[dict],
        money_tracker_result: dict,
        asymmetries_result: dict,
        validations_result: dict,
        positions_result: dict,
        theses_result: dict,
    ) -> dict:
        """Master synthesis function"""
        logger.info("Synthesizing objective truth...")
        
        # Weight articles by source reliability and bias
        weighted_narrative = self._weight_by_reliability(articles)
        
        # Calculate consensus reality
        consensus = self._calculate_consensus(articles)
        
        # Identify high-confidence insights
        insights = self._extract_insights(
            asymmetries_result, 
            positions_result, 
            theses_result
        )
        
        # Generate unified narrative
        narrative = self._generate_unified_narrative(
            articles, 
            weighted_narrative,
            insights
        )
        
        return {
            "unified_narrative": narrative,
            "consensus_reality": consensus,
            "high_confidence_insights": insights,
            "narrative_distance": asymmetries_result.get("narrative_distance", {}),
            "reliability_weighted_sentiment": weighted_narrative.get("avg_sentiment", 0),
            "controversy_flags": self._detect_controversies(asymmetries_result),
            "source_confidence_levels": self._assess_source_confidence(articles),
            "timestamp": weighted_narrative.get("synthesized_at"),
        }
    
    def _weight_by_reliability(self, articles: List[dict]) -> dict:
        """Re-weight articles by source reliability and inverse bias"""
        weighted_sentiments = []
        
        for article in articles:
            reliability = article.get("reliability", 3)  # 1-5
            bias = abs(article.get("bias_score", 0))  # 0-2
            sentiment = article.get("sentiment_score", 0)
            
            # Weight: higher reliability, lower bias = higher weight
            # Inverse the bias (closer to center = higher weight)
            weight = (reliability / 5.0) * (1 - (bias / 2.5))
            
            weighted_sentiments.append({
                "sentiment": sentiment,
                "weight": weight,
            })
        
        # Calculate weighted average
        if weighted_sentiments:
            total_weight = sum(s["weight"] for s in weighted_sentiments)
            weighted_sum = sum(s["sentiment"] * s["weight"] for s in weighted_sentiments)
            avg_sentiment = weighted_sum / total_weight if total_weight > 0 else 0
        else:
            avg_sentiment = 0
        
        return {
            "avg_sentiment": avg_sentiment,
            "weighted_sentiment_label": self._sentiment_to_label(avg_sentiment),
            "coverage": len(articles),
            "weighted_coverage": sum(s["weight"] for s in weighted_sentiments),
            "synthesized_at": weighted_sentiments[0]["sentiment"] if weighted_sentiments else 0,
        }
    
    def _calculate_consensus(self, articles: List[dict]) -> dict:
        """Calculate consensus reality across sources"""
        themes = {}
        for article in articles:
            primary = article.get("primary_theme", "general")
            themes[primary] = themes.get(primary, 0) + 1
        
        # Sort by frequency
        sorted_themes = sorted(themes.items(), key=lambda x: x[1], reverse=True)
        
        # Consensus level
        total = len(articles)
        top_theme_count = sorted_themes[0][1] if sorted_themes else 0
        consensus_level = top_theme_count / total if total > 0 else 0
        
        return {
            "dominant_themes": sorted_themes[:5],
            "consensus_level": consensus_level,
            "consensus_label": (
                "strong" if consensus_level > 0.5 
                else "moderate" if consensus_level > 0.3 
                else "weak"
            ),
        }
    
    def _extract_insights(
        self,
        asymmetries_result: dict,
        positions_result: dict,
        theses_result: dict,
    ) -> List[dict]:
        """Extract high-confidence insights"""
        insights = []
        
        # From asymmetries
        for asymmetry in asymmetries_result.get("asymmetries_detected", [])[:5]:
            insights.append({
                "type": "asymmetry",
                "entity": asymmetry.get("entity"),
                "summary": f"Significant sentiment divergence detected in {asymmetry.get('entity')}",
                "confidence": asymmetry.get("divergence", 0),
                "source": "cross_source_analysis",
            })
        
        # From positions
        for rec in positions_result.get("recommendations", [])[:5]:
            insights.append({
                "type": "position_suggestion",
                "entity": rec.get("entity"),
                "summary": f"Recommended position: {rec.get('recommended_position_size', 0)*100:.1f}%",
                "confidence": rec.get("confidence", 0),
                "source": "kelly_criterion",
            })
        
        # From theses
        for thesis in theses_result.get("theses", [])[:5]:
            insights.append({
                "type": "investment_thesis",
                "entity": thesis.get("entity"),
                "summary": thesis.get("hypothesis", "")[:200],
                "confidence": thesis.get("confidence_score", 0),
                "source": "synthesis",
            })
        
        return sorted(insights, key=lambda x: x["confidence"], reverse=True)
    
    def _generate_unified_narrative(
        self,
        articles: List[dict],
        weighted: dict,
        insights: List[dict]
    ) -> str:
        """Generate a unified narrative from all sources"""
        sentiment = weighted.get("avg_sentiment", 0)
        sentiment_label = weighted.get("weighted_sentiment_label", "neutral")
        
        # Get top themes
        themes = {}
        for article in articles:
            theme = article.get("primary_theme", "general")
            themes[theme] = themes.get(theme, 0) + 1
        
        top_themes = sorted(themes.items(), key=lambda x: x[1], reverse=True)[:3]
        
        # Build narrative
        parts = [
            f"## Objective Truth Synthesis Report",
            "",
            f"**Overall Market Sentiment:** {sentiment_label} ({sentiment:.2f})",
            f"**Articles Analyzed:** {len(articles)}",
            "",
            "### Key Themes:",
        ]
        
        for theme, count in top_themes:
            parts.append(f"- {theme.replace('_', ' ').title()}: {count} articles")
        
        parts.extend([
            "",
            "### High-Confidence Insights:",
        ])
        
        for i, insight in enumerate(insights[:5], 1):
            parts.append(f"{i}. {insight['summary']}")
        
        parts.extend([
            "",
            "### Interpretation:",
            f"The narrative across sources shows {sentiment_label} sentiment.",
        ])
        
        if sentiment > 0.3:
            parts.append("Sources collectively suggest positive momentum.")
        elif sentiment < -0.3:
            parts.append("Sources indicate potential headwinds or concerns.")
        else:
            parts.append("Sentiment is mixed, suggesting no clear directional consensus.")
        
        return "\n".join(parts)
    
    def _detect_controversies(self, asymmetries_result: dict) -> List[dict]:
        """Detect areas of controversy"""
        gaps = asymmetries_result.get("information_gaps", [])
        controversies = []
        
        for gap in gaps:
            if gap.get("severity") == "high":
                controversies.append({
                    "topic": gap.get("topic"),
                    "gap_type": gap.get("gap_type"),
                    "sources": gap.get("covered_by"),
                    "severity": gap.get("severity"),
                })
        
        return controversies
    
    def _assess_source_confidence(self, articles: List[dict]) -> dict:
        """Assess confidence by source category"""
        by_source = {}
        
        for article in articles:
            source = article.get("source", "unknown")
            reliability = article.get("reliability", 3)
            
            if source not in by_source:
                by_source[source] = {"count": 0, "reliability": reliability}
            by_source[source]["count"] += 1
        
        # Calculate confidence for each
        confidence = {}
        for source, data in by_source.items():
            # Confidence increases with reliability and article count
            base = data["reliability"] / 5.0
            volume = min(data["count"] / 10, 1.0)  # Cap at 10
            confidence[source] = (base * 0.7) + (volume * 0.3)
        
        return confidence
    
    def _sentiment_to_label(self, score: float) -> str:
        """Convert sentiment score to label"""
        if score >= 0.5:
            return "very_positive"
        elif score >= 0.1:
            return "positive"
        elif score >= -0.1:
            return "neutral"
        elif score >= -0.5:
            return "negative"
        else:
            return "very_negative"