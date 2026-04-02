"""STEP 2: Find the Asymmetry

Detect information gaps, sentiment divergence, and narrative asymmetrics.
"""

import logging
import statistics
from collections import defaultdict
from datetime import datetime
from typing import Dict, List, Optional

logger = logging.getLogger(__name__)


class AsymmetryDetector:
    """Step 2: Find the Asymmetry"""
    
    def __init__(self):
        self.asymmetries = []
    
    def analyze(self, articles: List[dict]) -> dict:
        """Analyze articles for asymmetries"""
        logger.info(f"Analyzing {len(articles)} articles for asymmetries")
        
        return {
            "sentiment_divergence": self._calculate_sentiment_divergence(articles),
            "information_gaps": self._detect_information_gaps(articles),
            "coverage_by_bias": self._analyze_coverage_by_bias(articles),
            "asymmetries_detected": self._identify_asymmetries(articles),
            "narrative_distance": self._calculate_narrative_distance(articles),
        }
    
    def _calculate_sentiment_divergence(self, articles: List[dict]) -> dict:
        """Calculate sentiment divergence across political spectrum"""
        bias_groups = {
            "far_left": [],
            "left": [],
            "center_left": [],
            "center": [],
            "center_right": [],
            "right": [],
            "far_right": [],
        }
        
        for article in articles:
            bias = article.get("bias_score", 0)
            sentiment = article.get("sentiment_score", 0)
            
            if bias <= -1.0:
                bias_groups["far_left"].append(sentiment)
            elif bias <= -0.4:
                bias_groups["left"].append(sentiment)
            elif bias < 0:
                bias_groups["center_left"].append(sentiment)
            elif bias == 0:
                bias_groups["center"].append(sentiment)
            elif bias < 0.4:
                bias_groups["center_right"].append(sentiment)
            elif bias < 1.0:
                bias_groups["right"].append(sentiment)
            else:
                bias_groups["far_right"].append(sentiment)
        
        # Calculate averages
        averages = {}
        for group, sentiments in bias_groups.items():
            if sentiments:
                averages[group] = {
                    "avg_sentiment": sum(sentiments) / len(sentiments),
                    "count": len(sentiments),
                    "std": statistics.stdev(sentiments) if len(sentiments) > 1 else 0,
                }
            else:
                averages[group] = {"avg_sentiment": None, "count": 0, "std": 0}
        
        # Calculate divergence (max difference between any two groups)
        all_avg = [a["avg_sentiment"] for a in averages.values() if a["avg_sentiment"] is not None]
        if len(all_avg) >= 2:
            divergence = max(all_avg) - min(all_avg)
        else:
            divergence = 0
        
        return {
            "by_political_group": averages,
            "max_divergence": divergence,
            "divergence_detected": divergence > 0.3,  # Threshold
        }
    
    def _detect_information_gaps(self, articles: List[dict]) -> List[dict]:
        """Find stories covered by one side but not others"""
        # Group articles by topic
        topic_articles = defaultdict(lambda: {"left": [], "center": [], "right": []})
        
        for article in articles:
            topic = article.get("primary_theme", "general")
            bias = article.get("bias_score", 0)
            
            if bias < -0.4:
                topic_articles[topic]["left"].append(article)
            elif bias > 0.4:
                topic_articles[topic]["right"].append(article)
            else:
                topic_articles[topic]["center"].append(article)
        
        gaps = []
        for topic, sides in topic_articles.items():
            left_has = len(sides["left"]) > 0
            center_has = len(sides["center"]) > 0
            right_has = len(sides["right"]) > 0
            
            # Information gap: covered by one side only
            if (left_has and not center_has and not right_has) or \
               (right_has and not center_has and not left_has) or \
               (center_has and not left_has and not right_has):
                
                source = "left" if left_has else "right" if right_has else "center"
                articles_with = sides[source]
                
                gaps.append({
                    "topic": topic,
                    "gap_type": f"exclusive_{source}",
                    "covered_by": source,
                    "article_count": len(articles_with),
                    "severity": "high" if len(articles_with) > 3 else "medium",
                    "sample_titles": [a.get("title", "")[:100] for a in articles_with[:3]],
                })
        
        return sorted(gaps, key=lambda x: x["article_count"], reverse=True)
    
    def _analyze_coverage_by_bias(self, articles: List[dict]) -> dict:
        """Analyze how topics are covered differently by bias"""
        topic_sentiment = defaultdict(lambda: {
            "left": [], "center": [], "right": []
        })
        
        for article in articles:
            topic = article.get("primary_theme", "general")
            bias = article.get("bias_score", 0)
            sentiment = article.get("sentiment_score", 0)
            
            if bias < -0.4:
                topic_sentiment[topic]["left"].append(sentiment)
            elif bias > 0.4:
                topic_sentiment[topic]["right"].append(sentiment)
            else:
                topic_sentiment[topic]["center"].append(sentiment)
        
        # Find topics with divergent sentiment
        divergent = []
        for topic, sentiments in topic_sentiment.items():
            left_avg = sum(sentiments["left"]) / len(sentiments["left"]) if sentiments["left"] else 0
            right_avg = sum(sentiments["right"]) / len(sentiments["right"]) if sentiments["right"] else 0
            
            divergence = abs(left_avg - right_avg)
            if divergence > 0.5:
                divergent.append({
                    "topic": topic,
                    "left_sentiment": left_avg,
                    "right_sentiment": right_avg,
                    "divergence": divergence,
                    "interpretation": "left_positive" if left_avg > right_avg else "right_positive"
                })
        
        return {
            "topic_sentiments": dict(topic_sentiment),
            "divergent_topics": sorted(divergent, key=lambda x: x["divergence"], reverse=True)[:10]
        }
    
    def _identify_asymmetries(self, articles: List[dict]) -> List[dict]:
        """Identify specific asymmetries for actionable intelligence"""
        asymmetries = []
        
        # Find entities with big sentiment differences
        entity_sentiment = defaultdict(lambda: {"left": [], "right": [], "center": []})
        
        for article in articles:
            entities = article.get("companies_mentioned", []) + article.get("tickers_mentioned", [])
            bias = article.get("bias_score", 0)
            sentiment = article.get("sentiment_score", 0)
            
            for entity in entities:
                if bias < -0.4:
                    entity_sentiment[entity]["left"].append(sentiment)
                elif bias > 0.4:
                    entity_sentiment[entity]["right"].append(sentiment)
                else:
                    entity_sentiment[entity]["center"].append(sentiment)
        
        for entity, sentiments in entity_sentiment.items():
            if len(sentiments["left"]) >= 2 and len(sentiments["right"]) >= 2:
                left_avg = sum(sentiments["left"]) / len(sentiments["left"])
                right_avg = sum(sentiments["right"]) / len(sentiments["right"])
                gap = abs(left_avg - right_avg)
                
                if gap > 0.3:
                    asymmetries.append({
                        "entity": entity,
                        "type": "sentiment_divergence",
                        "left_sentiment": left_avg,
                        "right_sentiment": right_avg,
                        "divergence": gap,
                        "asymmetry_score": gap * min(len(sentiments["left"]), len(sentiments["right"])),
                        "interpretation": "bullish_left" if left_avg > right_avg else "bullish_right"
                    })
        
        return sorted(asymmetries, key=lambda x: x["asymmetry_score"], reverse=True)[:20]
    
    def _calculate_narrative_distance(self, articles: List[dict]) -> dict:
        """Calculate how far apart sources are in their narratives"""
        # Use sentiment divergence as proxy
        divergence = self._calculate_sentiment_divergence(articles)
        
        max_div = divergence.get("max_divergence", 0)
        
        # Normalize to 0-1 scale
        normalized = min(max_div / 2.0, 1.0)
        
        return {
            "raw_divergence": max_div,
            "normalized_score": normalized,
            "interpretation": self._interpret_distance(normalized)
        }
    
    def _interpret_distance(self, score: float) -> str:
        """Interpret narrative distance score"""
        if score < 0.2:
            return "consensus"  # Strong agreement
        elif score < 0.4:
            return "minor_divergence"  # Some disagreement
        elif score < 0.6:
            return "significant_divergence"  # Clear disagreement
        elif score < 0.8:
            return "major_divergence"  # Strong disagreement
        else:
            return "polarization"  # Extreme disagreement