"""
Article Biasometer - Detects political bias in individual articles
Analyzes content beyond source-level bias to detect article-specific indicators
"""

import re
from typing import Dict, List, Tuple
from collections import Counter


class ArticleBiasometer:
    """
    Analyzes individual articles for political bias indicators
    Complements source-level bias with content analysis
    """
    
    # Political bias indicators - weighted by strength
    LEFT_INDICATORS = {
        # Strong left markers (weight 2.0)
        "corporate greed": 2.0,
        "wealth inequality": 2.0,
        "workers rights": 2.0,
        "systemic racism": 2.0,
        "climate crisis": 2.0,
        "tax the rich": 2.0,
        "universal healthcare": 2.0,
        "living wage": 2.0,
        "progressive": 1.5,
        "social justice": 1.5,
        
        # Medium left markers (weight 1.0)
        "inequality": 1.0,
        "workers": 1.0,
        "unions": 1.0,
        "regulation": 1.0,
        "welfare": 1.0,
        "public sector": 1.0,
        "safety net": 1.0,
        "fair share": 1.0,
        "corporate": 0.5,
        "executive pay": 1.0,
        "lobbying": 0.8,
        "campaign finance": 0.8,
        "big oil": 1.0,
        "big pharma": 1.0,
        "wall street": 0.5,
        "working class": 1.0,
        "vulnerable": 0.5,
        "marginalized": 1.0,
        "underprivileged": 1.0,
        "affordable housing": 1.0,
        "student debt": 1.0,
        "medicare for all": 2.0,
        "green new deal": 2.0,
        "racial justice": 1.5,
        "police brutality": 1.5,
        "prison reform": 1.0,
        "immigrant rights": 1.0,
        "reproductive rights": 1.5,
        "voting rights": 1.0,
        "labor rights": 1.5,
        "consumer protection": 0.8,
        "environmental protection": 1.0,
        "clean energy": 1.0,
        "renewable energy": 0.5,
        "sustainability": 0.3,
    }
    
    RIGHT_INDICATORS = {
        # Strong right markers (weight 2.0)
        "free market": 2.0,
        "deregulation": 2.0,
        "tax cuts": 2.0,
        "small government": 2.0,
        "america first": 2.0,
        "national sovereignty": 2.0,
        "border security": 2.0,
        "law and order": 2.0,
        "family values": 1.5,
        "traditional values": 1.5,
        
        # Medium right markers (weight 1.0)
        "competition": 0.3,
        "meritocracy": 1.0,
        "fiscal responsibility": 1.0,
        "balanced budget": 1.0,
        "personal responsibility": 1.0,
        "self-reliance": 1.0,
        "free enterprise": 1.5,
        "private sector": 0.5,
        "business friendly": 1.0,
        "job creators": 1.5,
        "entrepreneurship": 0.3,
        "innovation": 0.2,
        "economic freedom": 1.5,
        "individual liberty": 1.5,
        "religious freedom": 1.5,
        "second amendment": 1.5,
        "school choice": 1.0,
        "voter id": 1.0,
        "illegal immigration": 1.5,
        "border wall": 1.5,
        "sanctuary cities": 1.0,
        "woke": 1.5,
        "cancel culture": 1.5,
        "big tech censorship": 1.5,
        "mainstream media": 0.5,
        "deep state": 2.0,
        "globalist": 2.0,
        "elites": 0.5,
        "establishment": 0.5,
        "drain the swamp": 2.0,
        "america first": 2.0,
        "make america great again": 2.0,
        "pro-life": 1.5,
        "gun rights": 1.5,
        "energy independence": 1.0,
        "american exceptionalism": 1.5,
    }
    
    # Emotional language indicators (higher = more sensational)
    EMOTIONAL_WORDS = {
        "outrageous": 1.0,
        "disaster": 1.0,
        "crisis": 0.5,
        "catastrophic": 1.5,
        "devastating": 1.0,
        "shocking": 1.0,
        "unbelievable": 1.0,
        "scandal": 0.8,
        "breaking": 0.3,
        "urgent": 0.5,
        "alarming": 0.8,
        "terrifying": 1.5,
        "explosive": 1.0,
        "bombshell": 1.5,
        "stunning": 0.5,
        "massive": 0.3,
        "huge": 0.2,
        "unprecedented": 0.3,
        "historic": 0.2,
        "game-changing": 0.5,
    }
    
    def analyze(self, text: str, source_bias: float = 0.0) -> Dict:
        """
        Analyze article text for bias indicators
        
        Args:
            text: Article content
            source_bias: Pre-configured bias score for the source (-2 to +2)
        
        Returns:
            Dictionary with bias analysis results
        """
        text_lower = text.lower()
        
        # Count bias indicators
        left_score = self._count_indicators(text_lower, self.LEFT_INDICATORS)
        right_score = self._count_indicators(text_lower, self.RIGHT_INDICATORS)
        
        # Calculate content bias
        if left_score + right_score > 0:
            content_bias = (right_score - left_score) / (left_score + right_score)
        else:
            content_bias = 0.0
        
        # Combined score (70% source, 30% content)
        combined_bias = (source_bias * 0.7) + (content_bias * 2.0 * 0.3)
        
        # Detect specific bias markers found
        left_markers = self._find_markers(text_lower, self.LEFT_INDICATORS)
        right_markers = self._find_markers(text_lower, self.RIGHT_INDICATORS)
        
        # Emotional/sensationalism score
        emotional_score = self._calculate_emotional_score(text_lower)
        
        # Confidence level based on text length and marker count
        confidence = self._calculate_confidence(text, len(left_markers) + len(right_markers))
        
        return {
            "article_bias_score": combined_bias,  # -2 to +2
            "bias_label": self._get_bias_label(combined_bias),
            "source_bias": source_bias,
            "content_bias": content_bias * 2.0,  # Scale to match source range
            "left_markers_found": left_markers,
            "right_markers_found": right_markers,
            "left_score": left_score,
            "right_score": right_score,
            "emotional_score": emotional_score,
            "sensationalism_level": self._get_sensationalism_level(emotional_score),
            "confidence": confidence,
            "bias_shift_from_source": combined_bias - source_bias,
        }
    
    def _count_indicators(self, text: str, indicators: Dict[str, float]) -> float:
        """Count weighted occurrences of bias indicators"""
        score = 0.0
        for indicator, weight in indicators.items():
            count = text.count(indicator)
            if count > 0:
                score += count * weight
        return score
    
    def _find_markers(self, text: str, indicators: Dict[str, float]) -> List[str]:
        """Find which specific markers appear in text"""
        found = []
        for indicator in indicators.keys():
            if indicator in text:
                found.append(indicator)
        return found[:10]  # Limit to top 10
    
    def _calculate_emotional_score(self, text: str) -> float:
        """Calculate emotional/sensationalism score"""
        score = 0.0
        for word, weight in self.EMOTIONAL_WORDS.items():
            count = text.count(word)
            score += count * weight
        
        # Check for ALL CAPS words (shouting)
        caps_words = len(re.findall(r'\b[A-Z]{3,}\b', text))
        score += caps_words * 0.1
        
        # Check for excessive punctuation
        exclamations = text.count('!')
        score += exclamations * 0.2
        
        return min(score, 10.0)  # Cap at 10
    
    def _calculate_confidence(self, text: str, marker_count: int) -> str:
        """Calculate confidence level of bias detection"""
        text_length = len(text.split())
        
        if text_length < 50:
            return "low"
        elif marker_count >= 5:
            return "high"
        elif marker_count >= 2:
            return "medium"
        else:
            return "low"
    
    def _get_bias_label(self, score: float) -> str:
        """Convert score to label"""
        if score <= -1.5:
            return "far_left"
        elif score <= -0.7:
            return "left"
        elif score <= -0.3:
            return "center_left"
        elif score <= 0.3:
            return "center"
        elif score <= 0.7:
            return "center_right"
        elif score <= 1.5:
            return "right"
        else:
            return "far_right"
    
    def _get_sensationalism_level(self, score: float) -> str:
        """Rate sensationalism level"""
        if score >= 5:
            return "very_high"
        elif score >= 3:
            return "high"
        elif score >= 1:
            return "moderate"
        else:
            return "low"
    
    def compare_bias_spectrum(self, articles: List[Dict]) -> Dict:
        """
        Analyze a collection of articles for bias spectrum coverage
        
        Args:
            articles: List of articles with bias analysis
        
        Returns:
            Dict with spectrum analysis
        """
        bias_distribution = Counter(art.get("bias_label", "unknown") for art in articles)
        
        avg_bias = sum(art.get("article_bias_score", 0) for art in articles) / len(articles) if articles else 0
        
        left_count = sum(1 for art in articles if art.get("article_bias_score", 0) < -0.3)
        right_count = sum(1 for art in articles if art.get("article_bias_score", 0) > 0.3)
        center_count = len(articles) - left_count - right_count
        
        # Calculate narrative distance
        if articles:
            bias_scores = [art.get("article_bias_score", 0) for art in articles]
            max_bias = max(bias_scores)
            min_bias = min(bias_scores)
            narrative_distance = max_bias - min_bias
        else:
            narrative_distance = 0
        
        return {
            "bias_distribution": dict(bias_distribution),
            "average_bias": avg_bias,
            "left_count": left_count,
            "center_count": center_count,
            "right_count": right_count,
            "narrative_distance": narrative_distance,
            "spectrum_coverage": "full" if narrative_distance > 1.5 else "partial",
        }


# Convenience function
def analyze_article_bias(text: str, source_bias: float = 0.0) -> Dict:
    """Quick function to analyze article bias"""
    biasometer = ArticleBiasometer()
    return biasometer.analyze(text, source_bias)
