"""Main ObjectiveFi Engine

Orchestrates the entire pipeline from news fetch to thesis generation.
"""

import asyncio
import logging
from datetime import datetime
from typing import Dict, List, Optional

from sqlalchemy.ext.asyncio import AsyncSession

from src.config import settings
from src.storage.database import DatabaseManager, get_async_session
from src.sources.base import Article, fetch_all_sources, deduplicate_articles
from src.nlp.entity_extractor import EntityExtractor
from src.nlp.sentiment_analyzer import SentimentAnalyzer
from src.nlp.theme_classifier import ThemeClassifier
from src.nlp.biasometer import ArticleBiasometer
from src.analysis.step1_money_tracker import MoneyTracker
from src.analysis.step2_asymmetry_detector import AsymmetryDetector
from src.analysis.step3_data_validator import DataValidator
from src.analysis.step4_position_sizer import PositionSizer
from src.analysis.step5_thesis_builder import ThesisBuilder
from src.analysis.synthesis import ObjectiveTruthSynthesizer

logger = logging.getLogger(__name__)


class ObjectiveFiEngine:
    """Main engine orchestrator"""
    
    def __init__(self):
        self.nlp = {
            "entity_extractor": EntityExtractor(),
            "sentiment_analyzer": SentimentAnalyzer(),
            "theme_classifier": ThemeClassifier(),
            "biasometer": ArticleBiasometer(),
        }
        self.analysis = {
            "money_tracker": MoneyTracker(),
            "asymmetry_detector": AsymmetryDetector(),
            "data_validator": DataValidator(),
            "position_sizer": PositionSizer(),
            "thesis_builder": ThesisBuilder(),
            "synthesizer": ObjectiveTruthSynthesizer(),
        }
    
    async def run_full_pipeline(self) -> Dict:
        """Execute the complete analysis pipeline"""
        logger.info("Starting ObjectiveFi Engine pipeline")
        start_time = datetime.utcnow()
        
        try:
            async for session in get_async_session():
                # Step 1: Fetch news from all sources
                articles = await self._fetch_and_process(session)
                
                if not articles:
                    logger.warning("No articles fetched")
                    return {"error": "No articles fetched", "status": "failed"}
                
                # Step 2: Run NLP analysis
                analyzed_articles = await self._analyze_articles(articles)
                
                # Step 3: The 5 Steps
                step1_result = self._run_step1(analyzed_articles)
                step2_result = self._run_step2(analyzed_articles)
                step3_result = await self._run_step3(analyzed_articles)
                step4_result = self._run_step4(step2_result.get("asymmetries_detected", []))
                step5_result = self._run_step5(step1_result, step2_result, step4_result)
                
                # Step 4: Synthesize objective truth
                synthesis_result = self._synthesize(
                    analyzed_articles, step1_result, step2_result,
                    step3_result, step4_result, step5_result
                )
                
                # Step 5: Save to database
                await self._save_results(session, {
                    "articles": analyzed_articles,
                    "step1": step1_result,
                    "step2": step2_result,
                    "step3": step3_result,
                    "step4": step4_result,
                    "step5": step5_result,
                    "synthesis": synthesis_result,
                })
                
                duration = (datetime.utcnow() - start_time).total_seconds()
                
                return {
                    "status": "success",
                    "articles_processed": len(analyzed_articles),
                    "duration_seconds": duration,
                    "step1": step1_result,
                    "step2": step2_result,
                    "step3": step3_result,
                    "step4": step4_result,
                    "step5": step5_result,
                    "synthesis": synthesis_result,
                }
        
        except Exception as e:
            logger.error(f"Pipeline error: {e}", exc_info=True)
            return {"error": str(e), "status": "failed"}
    
    async def _fetch_and_process(self, session: AsyncSession) -> List[dict]:
        """Fetch articles from all sources and store in DB"""
        logger.info("Fetching articles from sources...")
        
        # Fetch from all sources
        source_results = await fetch_all_sources(settings.DEFAULT_MAX_ARTICLES_PER_SOURCE)
        
        # Combine and deduplicate
        all_articles = []
        for source_articles in source_results.values():
            all_articles.extend(source_articles)
        
        unique_articles = deduplicate_articles(all_articles)
        
        # Store in database
        stored = []
        for article in unique_articles:
            try:
                db_article = await DatabaseManager.add_article(session, article.to_dict())
                stored.append(db_article.to_dict())
            except ValueError as e:
                # Duplicate - skip
                pass
        
        logger.info(f"Stored {len(stored)} unique articles")
        return stored
    
    async def _analyze_articles(self, articles: List[dict]) -> List[dict]:
        """Run NLP analysis on articles including bias detection"""
        logger.info(f"Analyzing {len(articles)} articles...")
        
        analyzed = []
        for article in articles:
            text = article.get("title", "") + " " + article.get("content", "")
            
            # Entity extraction
            entities = self.nlp["entity_extractor"].analyze_article(article)
            
            # Sentiment analysis
            sentiment = self.nlp["sentiment_analyzer"].analyze_article(article)
            
            # Theme classification
            themes = self.nlp["theme_classifier"].classify(text)
            
            # Financial signals
            signals = self.nlp["theme_classifier"].has_financial_signals(text)
            
            # Article Biasometer - analyze actual content bias
            source_bias = article.get("bias_score", 0)
            bias_analysis = self.nlp["biasometer"].analyze(text, source_bias)
            
            # Merge results
            analyzed_article = {
                **article,
                **entities,
                **sentiment,
                **themes,
                **signals,
                "article_bias_analysis": bias_analysis,
                "article_bias_score": bias_analysis["article_bias_score"],
                "bias_label": bias_analysis["bias_label"],
                "content_bias": bias_analysis["content_bias"],
                "emotional_score": bias_analysis["emotional_score"],
                "left_markers": bias_analysis["left_markers_found"],
                "right_markers": bias_analysis["right_markers_found"],
            }
            
            analyzed.append(analyzed_article)
        
        return analyzed
    
    def _run_step1(self, articles: List[dict]) -> dict:
        """Step 1: Follow the Money"""
        logger.info("Running Step 1: Follow the Money")
        return self.analysis["money_tracker"].process_articles(articles)
    
    def _run_step2(self, articles: List[dict]) -> dict:
        """Step 2: Find the Asymmetry"""
        logger.info("Running Step 2: Find the Asymmetry")
        return self.analysis["asymmetry_detector"].analyze(articles)
    
    async def _run_step3(self, articles: List[dict]) -> dict:
        """Step 3: Validate with Data"""
        logger.info("Running Step 3: Validate with Data")
        return await self.analysis["data_validator"].validate_articles(articles)
    
    def _run_step4(self, asymmetries: List[dict]) -> dict:
        """Step 4: Size for Asymmetry"""
        logger.info("Running Step 4: Size for Asymmetry")
        # Create positions from asymmetries
        positions = []
        for asym in asymmetries:
            positions.append({
                "entity": asym.get("entity"),
                "win_probability": asym.get("win_probability", 0.5),
                "payoff_ratio": asym.get("payoff_ratio", 2.0),
                "recommended_position_size": asym.get("position_size", 0.05),
                "confidence": asym.get("confidence", 0.5),
            })
        
        return self.analysis["position_sizer"].calculate_positions(asymmetries, [])
    
    def _run_step5(
        self,
        step1_result: dict,
        step2_result: dict,
        step4_result: dict,
    ) -> dict:
        """Step 5: Build Thesis"""
        logger.info("Running Step 5: Build Thesis")
        
        asymmetries = step2_result.get("asymmetries_detected", [])
        positions = step4_result.get("recommendations", [])
        
        return self.analysis["thesis_builder"].build_theses(
            step1_result, asymmetries, positions
        )
    
    def _synthesize(
        self,
        articles: List[dict],
        step1: dict, step2: dict, step3: dict,
        step4: dict, step5: dict,
    ) -> dict:
        """Synthesize objective truth"""
        logger.info("Synthesizing objective truth...")
        
        return self.analysis["synthesizer"].synthesize(
            articles, step1, step2, step3, step4, step5
        )
    
    async def _save_results(self, session: AsyncSession, results: dict) -> None:
        """Save results to database"""
        # Results are already saved incrementally
        # This is a placeholder for any additional saving
        pass