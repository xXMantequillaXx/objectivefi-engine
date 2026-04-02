"""Theme classification for articles"""

from typing import List, Optional

from src.config import THEMES


class ThemeClassifier:
    """Classify articles by theme/topic"""
    
    def __init__(self):
        self.themes = THEMES
    
    def classify(self, text: str) -> dict:
        """Classify text by themes"""
        text_lower = text.lower()
        matches = {}
        
        for theme, keywords in self.themes.items():
            count = sum(1 for kw in keywords if kw.lower() in text_lower)
            if count > 0:
                matches[theme] = count
        
        # Sort by relevance
        sorted_themes = sorted(matches.items(), key=lambda x: x[1], reverse=True)
        
        return {
            "primary_theme": sorted_themes[0][0] if sorted_themes else "general",
            "secondary_themes": [t[0] for t in sorted_themes[1:3]],
            "all_themes": {k: v for k, v in sorted_themes},
        }
    
    def is_financial_news(self, text: str) -> bool:
        """Check if article is financial/business related"""
        financial_keywords = [
            "stock", "market", "trading", "investor", "investment", "finance",
            "earnings", "revenue", "profit", "loss", "economy", "economic",
            "fed", "federal reserve", "interest rate", "inflation", "gdp",
            "company", "corporation", "business", "industry", "sector",
            "ticker", "shares", "dividend", "ipo", "merger", "acquisition",
            "bitcoin", "crypto", "blockchain", "cryptocurrency"
        ]
        
        text_lower = text.lower()
        return any(kw in text_lower for kw in financial_keywords)
    
    def extract_sector(self, text: str) -> Optional[str]:
        """Extract sector mentions"""
        sectors = {
            "technology": ["tech", "technology", "software", "ai", "artificial intelligence", "cloud"],
            "finance": ["banking", "financial services", "fintech", "insurance", "investment bank"],
            "healthcare": ["healthcare", "pharma", "biotech", "medical", "health"],
            "energy": ["energy", "oil", "gas", "renewable", "solar", "wind"],
            "real_estate": ["real estate", "property", "housing", "mortgage", "reits"],
            "consumer": ["retail", "consumer", "e-commerce", "shopping", "brand"],
            "industrial": ["manufacturing", "industrial", "aerospace", "defense"],
        }
        
        text_lower = text.lower()
        for sector, keywords in sectors.items():
            if any(kw in text_lower for kw in keywords):
                return sector
        
        return None
    
    def has_financial_signals(self, text: str) -> dict:
        """Detect specific financial signals"""
        text_lower = text.lower()
        
        signals = {
            "has_earnings": any(word in text_lower for word in 
                ["earnings", "revenue", "profit", "eps", "quarterly", "guidance"]),
            "has_mna": any(word in text_lower for word in 
                ["acquires", "acquisition", "merger", "buys", "acquired", "deal"]),
            "has_funding": any(word in text_lower for word in 
                ["funding", "raises", "investment", "funding round", "series"]),
            "has_ceo_change": any(word in text_lower for word in 
                ["ceo", "chief executive", "steps down", "resigns", "appointed"]),
            "has_guidance": any(word in text_lower for word in 
                ["guidance", "forecast", "outlook", "expects", "projected"]),
            "has_stock_movement": any(word in text_lower for word in 
                ["surge", "plunge", "soar", "tumble", "rally", "drop", "jump"]),
        }
        
        return signals