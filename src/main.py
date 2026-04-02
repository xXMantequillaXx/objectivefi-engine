#!/usr/bin/env python3
"""ObjectiveFi Engine - Main Entry Point"""

import asyncio
import logging
from datetime import datetime

from src.config import settings
from src.core.engine import ObjectiveFiEngine
from src.storage.database import init_db

logger = logging.getLogger("objectivefi")


async def main():
    """Main entry point"""
    
    # Setup logging
    logging.basicConfig(
        level=getattr(logging, settings.OBJECTIVEFI_LOG_LEVEL),
        format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    )
    
    logger.info("=" * 60)
    logger.info("ObjectiveFi Engine v1.0.0 Starting...")
    logger.info("=" * 60)
    
    # Initialize database
    logger.info("Initializing database...")
    await init_db()
    logger.info("✓ Database ready")
    
    # Create and run engine
    engine = ObjectiveFiEngine()
    
    logger.info("Running full pipeline...")
    results = await engine.run_full_pipeline()
    
    if results.get("status") == "failed":
        logger.error(f"Pipeline failed: {results.get('error')}")
        return 1
    
    # Generate report
    logger.info("Generating report...")
    from src.core.report_generator import ReportGenerator
    
    start_time = datetime.utcnow()
    duration = results.get("duration_seconds", 0)
    report_gen = ReportGenerator()
    report = report_gen.generate(results, start_time, duration)
    
    # Output summary
    logger.info("=" * 60)
    logger.info("Pipeline Complete!")
    logger.info("=" * 60)
    logger.info(f"Articles processed: {results.get('articles_processed', 0)}")
    logger.info(f"Duration: {duration:.2f}s")
    logger.info(f"Report saved: {report.get('paths', {}).get('markdown', 'N/A')}")
    
    synthesis = results.get("synthesis", {})
    logger.info(f"Consensus level: {synthesis.get('consensus_reality', {}).get('consensus_level', 0):.2f}")
    
    return 0


if __name__ == "__main__":
    exit(asyncio.run(main()))
