"""Sentiment analysis for financial content"""

import logging
from typing import Optional

from vaderSentiment.vaderSentiment import SentimentIntensityAnalyzer
from textblob import TextBlob

from src.config import settings

logger = logging.getLogger(__name__)


class SentimentAnalyzer:
    """Analyze sentiment of financial text"""
    
    def __init__(self):
        self.vader = SentimentIntensityAnalyzer()
        
        # Add financial domain-specific words to VADER
        self.vader.lexicon.update({
            'bullish': 3.0,
            'bearish': -3.0,
            'strong buy': 3.5,
            'buy': 2.0,
            'sell': -2.0,
            'outperform': 2.5,
            'underperform': -2.5,
            'upgrade': 2.0,
            'downgrade': -2.0,
            'beats': 2.0,
            'misses': -2.0,
            'exceeds': 2.0,
            'shortfall': -2.0,
            'bankruptcy': -4.0,
            'layoffs': -2.5,
            'restructuring': -1.5,
            'earnings growth': 2.5,
            'revenue growth': 2.0,
            'profit increase': 2.0,
            'loss': -2.0,
            'surge': 2.5,
            'plunge': -2.5,
            'soar': 2.5,
            'tumble': -2.5,
            'rally': 2.0,
            'sell-off': -2.0,
            'correction': -1.5,
            'crash': -4.0,
            'recovery': 2.0,
        })
    
    def analyze_vader(self, text: str) -> dict:
        """Analyze sentiment using VADER"""
        scores = self.vader.polarity_scores(text)
        return {
            "compound": scores['compound'],
            "positive": scores['pos'],
            "negative": scores['neg'],
            "neutral": scores['neu'],
        }
    
    def analyze_textblob(self, text: str) -> dict:
        """Analyze sentiment using TextBlob"""
        blob = TextBlob(text)
        return {
            "polarity": blob.sentiment.polarity,
            "subjectivity": blob.sentiment.subjectivity,
        }
    
    def combined_sentiment(self, text: str) -> dict:
        """Combined sentiment analysis"""
        vader_result = self.analyze_vader(text)
        textblob_result = self.analyze_textblob(text)
        
        # Normalize VADER compound to [-1, 1] and average with TextBlob
        vader_normalized = vader_result["compound"]  # Already in [-1, 1]
        textblob_normalized = textblob_result["polarity"]
        
        # Weighted average (VADER is better for short text like headlines)
        combined = (vader_normalized * 0.7) + (textblob_normalized * 0.3)
        
        # Label based on combined score
        label = self._get_label(combined)
        
        return {
            "score": combined,
            "label": label,
            "vader": vader_result,
            "textblob": textblob_result,
            "confidence": self._calculate_confidence(vader_result, textblob_result),
        }
    
    def _get_label(self, score: float) -> str:
        """Convert score to label"""
        if score >= 0.5:
            return "very_positive"
        elif score >= 0.1:
            return "positive"
        elif score > -0.1:
            return "neutral"
        elif score > -0.5:
            return "negative"
        else:
            return "very_negative"
    
    def _calculate_confidence(self, vader: dict, textblob: dict) -> float:
        """Calculate confidence based on agreement"""
        vader_sign = 1 if vader["compound"] > 0 else -1 if vader["compound"] < 0 else 0
        textblob_sign = 1 if textblob["polarity"] > 0 else -1 if textblob["polarity"] < 0 else 0
        
        if vader_sign == textblob_sign:
            return 0.8  # High agreement
        elif vader_sign == 0 or textblob_sign == 0:
            return 0.6  # One neutral
        else:
            return 0.4  # Disagreement
    
    def analyze_article(self, article: dict) -> dict:
        """Analyze full article"""
        # Combine title and content
        text = f"{article.get('title', '')}. {article.get('content', '')}"
        
        if len(text) < 10:
            return {
                "score": 0.0,
                "label": "neutral",
                "vader": {},
                "textblob": {},
                "confidence": 0.0,
            }
        
        result = self.combined_sentiment(text)
        
        return {
            "sentiment_score": result["score"],
            "sentiment_label": result["label"],
            "sentiment_vader": result["vader"].get("compound"),
            "sentiment_textblob": result["textblob"].get("polarity"),
            "subjectivity": result["textblob"].get("subjectivity"),
            "sentiment_confidence": result["confidence"],
        }
    
    def detect_bias_indicators(self, text: str, source: str) -> dict:
        """Detect potential bias indicators in text"""
        text_lower = text.lower()
        
        # Political markers
        left_markers = ['progressive', 'social justice', 'workers', 'unions', 'inequality', 
                        'climate crisis', 'corporate greed']
        right_markers = ['free market', 'deregulation', 'tax cuts', 'america first',
                        'traditional', 'family values', 'small government']
        
        left_count = sum(1 for m in left_markers if m in text_lower)
        right_count = sum(1 for m in right_markers if m in text_lower)
        
        # Emotional language
        emotional_words = ['outrageous', 'disaster', 'crisis', 'catastrophic',
                          'devastating', 'shocking', 'unbelievable', 'scandal']
        emotional_count = sum(1 for w in emotional_words if w in text_lower)
        
        return {
            "left_indicators": left_count,
            "right_indicators": right_count,
            "emotional_language": emotional_count,
            "sensationalism_score": min(emotional_count / 3, 1.0),
        }