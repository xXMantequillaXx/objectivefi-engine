"""FastAPI server for ObjectiveFi Engine"""

import logging
from datetime import datetime
from typing import Dict, List, Optional

from fastapi import FastAPI, HTTPException, BackgroundTasks
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from sqlalchemy.ext.asyncio import AsyncSession

from src.config import settings
from src.core.engine import ObjectiveFiEngine
from src.core.report_generator import ReportGenerator
from src.storage.database import get_async_session, DatabaseManager

logger = logging.getLogger(__name__)

app = FastAPI(
    title="ObjectiveFi Engine API",
    description="Financial News Intelligence & Objective Truth Synthesis",
    version="1.0.0",
)

# CORS for dashboard
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Global engine instance
engine = ObjectiveFiEngine()


class RunRequest(BaseModel):
    """Request to trigger a manual run"""
    full_analysis: bool = True


class RunResponse(BaseModel):
    """Response from a run"""
    status: str
    articles_processed: int
    duration_seconds: float
    report_id: Optional[str] = None


@app.get("/")
async def root():
    """Root endpoint"""
    return {
        "name": "ObjectiveFi Engine",
        "version": "1.0.0",
        "status": "running",
    }


@app.get("/api/v1/status")
async def get_status():
    """Get current status"""
    return {
        "status": "running",
        "timestamp": datetime.utcnow().isoformat(),
    }


@app.post("/api/v1/engine/run", response_model=RunResponse)
async def trigger_run(
    request: RunRequest = None,
    background_tasks: BackgroundTasks = None,
):
    """Trigger manual run of the engine"""
    try:
        start_time = datetime.utcnow()
        
        results = await engine.run_full_pipeline()
        
        if results.get("status") == "failed":
            raise HTTPException(status_code=500, detail=results.get("error"))
        
        # Generate report
        duration = results.get("duration_seconds", 0)
        report_gen = ReportGenerator()
        report = report_gen.generate(results, start_time, duration)
        
        return RunResponse(
            status="success",
            articles_processed=results.get("articles_processed", 0),
            duration_seconds=duration,
            report_id=report.get("id"),
        )
    
    except Exception as e:
        logger.error(f"Run error: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/v1/reports")
async def list_reports():
    """List available reports"""
    from pathlib import Path
    
    reports_dir = Path(settings.REPORTS_DIR)
    if not reports_dir.exists():
        return {"reports": []}
    
    reports = []
    for json_file in sorted(reports_dir.glob("*.json"), key=lambda x: x.stat().st_mtime, reverse=True):
        reports.append({
            "id": json_file.stem,
            "path": str(json_file),
            "generated": datetime.fromtimestamp(json_file.stat().st_mtime).isoformat(),
        })
    
    return {"reports": reports[:20]}


@app.get("/api/v1/reports/latest")
async def get_latest_report():
    """Get the latest report"""
    from pathlib import Path
    import json as json_lib
    
    reports_dir = Path(settings.REPORTS_DIR)
    if not reports_dir.exists():
        raise HTTPException(status_code=404, detail="No reports found")
    
    json_files = sorted(reports_dir.glob("*.json"), key=lambda x: x.stat().st_mtime, reverse=True)
    if not json_files:
        raise HTTPException(status_code=404, detail="No reports found")
    
    with open(json_files[0]) as f:
        return json_lib.load(f)


@app.get("/api/v1/analysis/sentiment")
async def get_sentiment_by_source(hours: int = 24):
    """Get sentiment analysis by source"""
    async for session in get_async_session():
        return await DatabaseManager.get_sentiment_by_source(session, hours)


@app.get("/api/v1/step1/money-flows")
async def get_money_flows():
    """Get Step 1: Money Tracker results"""
    async for session in get_async_session():
        # Get recent articles
        articles = await DatabaseManager.get_recent_articles(session, hours=24)
        
        # Process with money tracker
        from src.analysis.step1_money_tracker import MoneyTracker
        tracker = MoneyTracker()
        
        articles_dict = [a.to_dict() for a in articles]
        result = tracker.process_articles(articles_dict)
        
        return result


@app.get("/api/v1/step2/asymmetries")
async def get_asymmetries():
    """Get Step 2: Asymmetry Detection results"""
    async for session in get_async_session():
        from src.analysis.step2_asymmetry_detector import AsymmetryDetector
        
        articles = await DatabaseManager.get_recent_articles(session, hours=24)
        articles_dict = [a.to_dict() for a in articles]
        
        detector = AsymmetryDetector()
        return detector.analyze(articles_dict)


@app.get("/api/v1/step5/theses")
async def get_theses():
    """Get generated theses"""
    async for session in get_async_session():
        articles = await DatabaseManager.get_recent_articles(session, hours=24)
        articles_dict = [a.to_dict() for a in articles]
        
        from src.analysis.step2_asymmetry_detector import AsymmetryDetector
        from src.analysis.step1_money_tracker import MoneyTracker
        from src.analysis.step4_position_sizer import PositionSizer
        from src.analysis.step5_thesis_builder import ThesisBuilder
        
        step1 = MoneyTracker().process_articles(articles_dict)
        step2 = AsymmetryDetector().analyze(articles_dict)
        step4 = PositionSizer().calculate_positions(step2.get("asymmetries_detected", []), [])
        step5 = ThesisBuilder().build_theses(step1, step2.get("asymmetries_detected", []), step4.get("recommendations", []))
        
        return step5


def create_app() -> FastAPI:
    """Factory function for creating the app"""
    return app


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "src.api.server:app",
        host=settings.API_HOST,
        port=settings.API_PORT,
        reload=settings.OBJECTIVEFI_ENV == "development",
    )