"""Named Entity Extraction for financial content"""

import logging
import re
from typing import List, Optional

from src.config import settings

logger = logging.getLogger(__name__)


class EntityExtractor:
    """Extract financial entities from text"""
    
    def __init__(self):
        self.companies_cache = set()
        self.tickers_cache = set()
    
    def extract_tickers(self, text: str) -> List[str]:
        """Extract stock tickers from text"""
        # Look for $TICKER or ticker in parentheses
        patterns = [
            r'\$([A-Z]{1,5})',  # $TICKER
            r'\(([A-Z]{1,5})\)',  # (TICKER)
            r'NASDAQ:\s*([A-Z]{1,5})',
            r'NYSE:\s*([A-Z]{1,5})',
        ]
        
        tickers = set()
        for pattern in patterns:
            matches = re.findall(pattern, text)
            tickers.update(m for m in matches if len(m) >= 1)
        
        return sorted(tickers)
    
    def extract_companies(self, text: str) -> List[str]:
        """Extract company names using patterns"""
        # Common company keywords
        company_indicators = [
            r'([A-Z][a-z]+\s+(?:Corp|Inc|Ltd|LLC|PLC|Group|Holdings|Enterprises))',
            r'([A-Z][a-zA-Z]+\s+(?:Technologies|Solutions|Systems|Services))',
        ]
        
        companies = set()
        for pattern in company_indicators:
            matches = re.findall(pattern, text)
            companies.update(matches)
        
        # Add known major companies
        known_companies = [
            "Apple", "Microsoft", "Google", "Alphabet", "Amazon", "Meta",
            "Tesla", "Nvidia", "Netflix", "Disney", "Berkshire Hathaway",
            "JPMorgan", "Bank of America", "Goldman Sachs", "Morgan Stanley",
            "Citigroup", "Wells Fargo", "Exxon", "Chevron", "Shell",
            "Toyota", "Volkswagen", "Samsung", "TSMC", "Tencent", "Alibaba"
        ]
        
        for company in known_companies:
            if re.search(rf'\b{re.escape(company)}\b', text, re.IGNORECASE):
                companies.add(company)
        
        return sorted(companies)
    
    def extract_amounts(self, text: str) -> List[dict]:
        """Extract monetary amounts with context"""
        amounts = []
        
        # Pattern: $X billion/million/thousand
        patterns = [
            (r'\$([\d,]+(?:\.\d+)?)\s*(billion|bn|B)', 'billion', 1e9),
            (r'\$([\d,]+(?:\.\d+)?)\s*(million|mn|M)', 'million', 1e6),
            (r'\$([\d,]+(?:\.\d+)?)\s*(thousand|k)', 'thousand', 1e3),
            (r'\$([\d,]+(?:\.\d+)?)\s*(trillion|tn)', 'trillion', 1e12),
            (r'\$([\d,]+(?:\.\d+)?)\b', 'unit', 1),
        ]
        
        for pattern, suffix, multiplier in patterns:
            matches = re.finditer(pattern, text, re.IGNORECASE)
            for match in matches:
                try:
                    amount_str = match.group(1).replace(',', '')
                    amount = float(amount_str) * multiplier
                    
                    # Get context around the amount
                    start = max(0, match.start() - 100)
                    end = min(len(text), match.end() + 100)
                    context = text[start:end]
                    
                    amounts.append({
                        "amount": amount,
                        "currency": "USD",
                        "raw_text": match.group(0),
                        "context": context.strip()
                    })
                except (ValueError, IndexError):
                    continue
        
        return amounts
    
    def extract_people(self, text: str) -> List[str]:
        """Extract person names using patterns"""
        # Common CEO/executive patterns
        people = set()
        
        # Pattern: Name, CEO/chairman of
        pattern = r'([A-Z][a-z]+\s[A-Z][a-z]+),?\s+(?:CEO|Chief|President|Chairman)'
        matches = re.findall(pattern, text)
        people.update(matches)
        
        # Well-known business figures
        known_figures = [
            "Elon Musk", "Jeff Bezos", "Warren Buffett", "Bill Gates",
            "Mark Zuckerberg", "Tim Cook", "Satya Nadella", "Sundar Pichai",
            "Larry Ellison", "Jamie Dimon", "Jerome Powell", "Janet Yellen"
        ]
        
        for person in known_figures:
            if re.search(rf'\b{re.escape(person)}\b', text):
                people.add(person)
        
        return sorted(people)
    
    def analyze_article(self, article: dict) -> dict:
        """Full analysis of article content"""
        text = article.get("title", "") + " " + article.get("content", "")
        
        return {
            "tickers": self.extract_tickers(text),
            "companies": self.extract_companies(text),
            "amounts": self.extract_amounts(text),
            "people": self.extract_people(text),
            "money_flows": self._detect_money_flows(text),
        }
    
    def _detect_money_flows(self, text: str) -> List[dict]:
        """Detect capital flow indicators"""
        flows = []
        
        # M&A patterns
        ma_patterns = [
            r'(acquires|acquired|acquisition|merger|merging|buys|bought)\s+(.{0,100})',
            r'(to\s+acquire|to\s+buy)\s+(.{0,100})',
        ]
        
        for pattern in ma_patterns:
            matches = re.finditer(pattern, text, re.IGNORECASE)
            for match in matches:
                flows.append({
                    "type": "acquisition",
                    "description": match.group(0),
                    "context": match.group(2) if len(match.groups()) > 1 else ""
                })
        
        # Investment/Funding patterns
        funding_patterns = [
            r'(raises|raised|funding|investment of)\s+\$?([\d,]+)',
            r'(funding round|series [A-F])',
        ]
        
        for pattern in funding_patterns:
            matches = re.finditer(pattern, text, re.IGNORECASE)
            for match in matches:
                flows.append({
                    "type": "funding",
                    "description": match.group(0),
                    "context": ""
                })
        
        return flows