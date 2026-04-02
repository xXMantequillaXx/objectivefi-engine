"""Streamlit Dashboard for ObjectiveFi Engine"""

import asyncio
import json
from pathlib import Path
from datetime import datetime, timedelta
import sys
sys.path.insert(0, str(Path(__file__).parent.parent.parent))

import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go

from src.config import settings
from src.storage.database import get_async_session, DatabaseManager

st.set_page_config(
    page_title="ObjectiveFi Dashboard",
    page_icon="📈",
    layout="wide",
)

st.title("📈 ObjectiveFi Dashboard")
st.subheader("Financial News Intelligence & Objective Truth Synthesis")

# Sidebar
st.sidebar.title("Navigation")
page = st.sidebar.radio(
    "Select Page",
    ["Overview", "Sentiment Analysis", "Asymmetries", "Theses", "Sources", "Reports"]
)

st.sidebar.markdown("---")
st.sidebar.markdown("**ObjectiveFi Engine v1.0.0**")

async def fetch_data():
    """Fetch data from database"""
    async for session in get_async_session():
        articles = await DatabaseManager.get_recent_articles(session, hours=24)
        sentiment = await DatabaseManager.get_article_stats(session, hours=24)
        return articles, sentiment

# Overview Page
if page == "Overview":
    st.header("Overview")
    
    col1, col2, col3, col4 = st.columns(4)
    
    try:
        articles, sentiment = asyncio.run(fetch_data())
        
        col1.metric("Articles (24h)", len(articles))
        col2.metric("Unique Sources", sentiment.get("unique_sources", 0))
        col3.metric("Avg Sentiment", f"{sentiment.get('avg_sentiment', 0):.2f}")
        col4.metric("Data Status", "✓ Live")
        
        # Recent articles
        st.subheader("Recent Articles")
        recent = [
            {
                "Source": a.source,
                "Title": a.title[:80] + "..." if len(a.title) > 80 else a.title,
                "Sentiment": a.sentiment_score,
                "Bias": a.bias_score,
            }
            for a in articles[:10]
        ]
        st.dataframe(pd.DataFrame(recent), use_container_width=True)
        
        # Sentiment distribution
        col1, col2 = st.columns(2)
        
        with col1:
            st.subheader("Sentiment Distribution")
            sentiments = [a.sentiment_score for a in articles if a.sentiment_score is not None]
            if sentiments:
                fig = px.histogram(sentiments, nbins=20, title="Sentiment Score Distribution")
                fig.update_layout(showlegend=False)
                st.plotly_chart(fig, use_container_width=True)
        
        with col2:
            st.subheader("Articles by Source Distribution")
            sources = {}
            for a in articles:
                sources[a.source] = sources.get(a.source, 0) + 1
            if sources:
                df = pd.DataFrame(list(sources.items()), columns=["Source", "Count"])
                fig = px.pie(df, values="Count", names="Source", title="Source Distribution")
                st.plotly_chart(fig, use_container_width=True)
    
    except Exception as e:
        st.error(f"Error loading data: {e}")
        st.info("Run 'objectivefi run' to generate initial data")

# Sentiment Analysis
elif page == "Sentiment Analysis":
    st.header("Sentiment Analysis by Source")
    
    try:
        articles, _ = asyncio.run(fetch_data())
        
        # Group by source
        source_sentiment = {}
        for a in articles:
            if a.source not in source_sentiment:
                source_sentiment[a.source] = {
                    "sentiments": [],
                    "bias": a.bias_score,
                    "category": a.source_category,
                }
            if a.sentiment_score is not None:
                source_sentiment[a.source]["sentiments"].append(a.sentiment_score)
        
        # Create chart
        data = []
        for source, info in source_sentiment.items():
            if info["sentiments"]:
                data.append({
                    "Source": source,
                    "Avg Sentiment": sum(info["sentiments"]) / len(info["sentiments"]),
                    "Bias": info["bias"],
                    "Category": info["category"],
                    "Count": len(info["sentiments"]),
                })
        
        if data:
            df = pd.DataFrame(data)
            
            # Sentiment by source
            fig = px.scatter(
                df, x="Bias", y="Avg Sentiment", size="Count",
                color="Category", hover_data=["Source"],
                title="Sentiment vs Political Bias"
            )
            fig.add_hline(y=0, line_dash="dash", line_color="gray")
            fig.add_vline(x=0, line_dash="dash", line_color="gray")
            st.plotly_chart(fig, use_container_width=True)
            
            # Table
            st.dataframe(df.sort_values("Avg Sentiment", ascending=False), use_container_width=True)
    
    except Exception as e:
        st.error(f"Error: {e}")

# Asymmetries
elif page == "Asymmetries":
    st.header("Detected Asymmetries")
    
    try:
        articles, _ = asyncio.run(fetch_data())
        
        from src.analysis.step2_asymmetry_detector import AsymmetryDetector
        from src.analysis.step1_money_tracker import MoneyTracker
        from src.analysis.step4_position_sizer import PositionSizer
        from src.analysis.step5_thesis_builder import ThesisBuilder
        
        if not articles:
            st.info("No articles found. Run the pipeline first.")
        else:
            articles_dict = [{
                **a.to_dict(),
                "companies_mentioned": [],  # Would come from NLP
                "tickers_mentioned": [],
            } for a in articles]
            
            step1 = MoneyTracker().process_articles(articles_dict)
            step2 = AsymmetryDetector().analyze(articles_dict)
            step4 = PositionSizer().calculate_positions(step2.get("asymmetries_detected", []), [])
            
            # Show sentiment divergence
            divergence = step2.get("sentiment_divergence", {})
            st.metric("Max Divergence", f"{divergence.get('max_divergence', 0):.3f}")
            
            # Asymmetries table
            st.subheader("Top Asymmetries")
            asymms = step2.get("asymmetries_detected", [])
            if asymms:
                df = pd.DataFrame(asymms[:10])
                st.dataframe(df, use_container_width=True)
            else:
                st.info("No significant asymmetries detected")
            
            # Position recommendations
            st.subheader("Position Recommendations")
            positions = step4.get("recommendations", [])
            if positions:
                df = pd.DataFrame(positions[:10])
                st.dataframe(df, use_container_width=True)
            else:
                st.info("No position recommendations")
    
    except Exception as e:
        st.error(f"Error: {e}")
        st.exception(e)

# Theses
elif page == "Theses":
    st.header("Generated Theses")
    
    st.info("Theses are generated from detected asymmetries and money flows")
    
    try:
        articles, _ = asyncio.run(fetch_data())
        
        if not articles:
            st.info("No articles. Run the pipeline first.")
        else:
            articles_dict = [a.to_dict() for a in articles]
            
            from src.analysis.step1_money_tracker import MoneyTracker
            from src.analysis.step2_asymmetry_detector import AsymmetryDetector
            from src.analysis.step4_position_sizer import PositionSizer
            from src.analysis.step5_thesis_builder import ThesisBuilder
            
            step1 = MoneyTracker().process_articles(articles_dict)
            step2 = AsymmetryDetector().analyze(articles_dict)
            step4 = PositionSizer().calculate_positions(step2.get("asymmetries_detected", []), [])
            step5 = ThesisBuilder().build_theses(step1, step2.get("asymmetries_detected", []), step4.get("recommendations", []))
            
            theses = step5.get("theses", [])
            
            st.metric("Total Theses", len(theses))
            
            for i, thesis in enumerate(theses[:5], 1):
                with st.expander(f"📊 {thesis.get('entity', 'Unknown')} ({thesis.get('direction', 'N/A').upper()})", expanded=i==1):
                    st.write(f"**Confidence:** {thesis.get('confidence_score', 0)*100:.0f}%")
                    st.write(f"**Hypothesis:** {thesis.get('hypothesis', 'N/A')}")
                    st.write(f"**Position Size:** {thesis.get('position_size_pct', 0):.1f}%")
                    st.write(f"**Timeframe:** {thesis.get('timeframe_days', 30)} days")
                    
                    st.write("**Success Conditions:**")
                    for cond in thesis.get("success_conditions", []):
                        st.write(f"- ✓ {cond}")
                    
                    st.write("**Failure Conditions:**")
                    for cond in thesis.get("failure_conditions", []):
                        st.write(f"- ✗ {cond}")
    
    except Exception as e:
        st.error(f"Error: {e}")

# Sources
elif page == "Sources":
    st.header("News Sources")
    
    from src.config import SOURCE_CONFIGS
    
    data = []
    for key, config in SOURCE_CONFIGS.items():
        data.append({
            "Source": config.get("name", key),
            "Category": config.get("category", "unknown"),
            "Bias Score": config.get("bias_score", 0),
            "Reliability": config.get("reliability", 3),
            "Enabled": config.get("enabled", True),
        })
    
    df = pd.DataFrame(data)
    st.dataframe(df, use_container_width=True)
    
    st.subheader("Bias Distribution")
    fig = px.histogram(df, x="Bias Score", nbins=20,
                       title="Political Bias Distribution of Sources",
                       labels={"Bias Score": "Bias (-2: Far Left, +2: Far Right)"})
    st.plotly_chart(fig, use_container_width=True)

# Reports
elif page == "Reports":
    st.header("Generated Reports")
    
    reports_dir = Path(settings.REPORTS_DIR)
    if reports_dir.exists():
        reports = sorted(reports_dir.glob("*.md"), key=lambda x: x.stat().st_mtime, reverse=True)
        
        for report in reports[:10]:
            with st.expander(report.name):
                with open(report) as f:
                    st.markdown(f.read()[:5000] + "...")
    else:
        st.info("No reports found. Run 'objectivefi run' to generate reports.")

def main():
    """Entry point for Streamlit"""
    pass

if __name__ == "__main__":
    pass  # Streamlit handles this