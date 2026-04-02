"""Database models and connection management"""

from datetime import datetime
from typing import AsyncGenerator, List, Optional
from uuid import uuid4

from sqlalchemy import (
    JSON, 
    Boolean, 
    DateTime, 
    Float, 
    ForeignKey, 
    Integer, 
    String, 
    Text,
    select,
    func,
)
from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine, async_sessionmaker
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, relationship

from src.config import settings


class Base(DeclarativeBase):
    """Base class for all models"""
    pass


class Article(Base):
    """News article from any source"""
    __tablename__ = "articles"
    
    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=lambda: str(uuid4()))
    url: Mapped[str] = mapped_column(String(2048), unique=True, index=True)
    title: Mapped[str] = mapped_column(Text, nullable=False)
    content: Mapped[Optional[str]] = mapped_column(Text)
    summary: Mapped[Optional[str]] = mapped_column(Text)
    source: Mapped[str] = mapped_column(String(50), index=True)
    source_category: Mapped[str] = mapped_column(String(50))  # mainstream, independent, alternative
    published_at: Mapped[datetime] = mapped_column(DateTime, index=True)
    fetched_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
    
    # Source metadata
    bias_score: Mapped[float] = mapped_column(Float, default=0.0)  # -2 to +2
    reliability: Mapped[int] = mapped_column(Integer, default=3)  # 1-5
    
    # Content metadata
    word_count: Mapped[Optional[int]] = mapped_column(Integer)
    language: Mapped[str] = mapped_column(String(10), default="en")
    
    # Analysis results
    sentiment_score: Mapped[Optional[float]] = mapped_column(Float)  # -1 to +1
    sentiment_label: Mapped[Optional[str]] = mapped_column(String(20))  # negative, neutral, positive
    themes: Mapped[Optional[List[str]]] = mapped_column(JSON)
    
    # Relationships
    entities: Mapped[List["EntityMention"]] = relationship("EntityMention", back_populates="article")
    analysis: Mapped[Optional["ArticleAnalysis"]] = relationship(
        "ArticleAnalysis", back_populates="article", uselist=False
    )
    
    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "url": self.url,
            "title": self.title,
            "source": self.source,
            "source_category": self.source_category,
            "bias_score": self.bias_score,
            "reliability": self.reliability,
            "published_at": self.published_at.isoformat() if self.published_at else None,
            "sentiment_score": self.sentiment_score,
            "sentiment_label": self.sentiment_label,
            "themes": self.themes,
        }


class Entity(Base):
    """Financial/Named entities (companies, people, etc.)"""
    __tablename__ = "entities"
    
    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=lambda: str(uuid4()))
    name: Mapped[str] = mapped_column(String(500), index=True)
    entity_type: Mapped[str] = mapped_column(String(50))  # company, person, ticker, amount, etc.
    
    # For companies
    ticker: Mapped[Optional[str]] = mapped_column(String(20), index=True)
    sector: Mapped[Optional[str]] = mapped_column(String(100))
    market_cap: Mapped[Optional[float]] = mapped_column(Float)
    
    # For people
    role: Mapped[Optional[str]] = mapped_column(String(100))
    
    # Tracking
    first_seen: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
    last_seen: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
    mention_count: Mapped[int] = mapped_column(Integer, default=0)
    
    # Relationships
    mentions: Mapped[List["EntityMention"]] = relationship("EntityMention", back_populates="entity")


class EntityMention(Base):
    """Many-to-many between articles and entities"""
    __tablename__ = "entity_mentions"
    
    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=lambda: str(uuid4()))
    article_id: Mapped[str] = mapped_column(String(36), ForeignKey("articles.id"))
    entity_id: Mapped[str] = mapped_column(String(36), ForeignKey("entities.id"))
    
    # Context
    context_start: Mapped[Optional[int]] = mapped_column(Integer)
    context_end: Mapped[Optional[int]] = mapped_column(Integer)
    context_text: Mapped[Optional[str]] = mapped_column(Text)
    
    # Relationships
    article: Mapped[Article] = relationship("Article", back_populates="entities")
    entity: Mapped[Entity] = relationship("Entity", back_populates="mentions")


class ArticleAnalysis(Base):
    """In-depth NLP analysis of an article"""
    __tablename__ = "article_analysis"
    
    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=lambda: str(uuid4()))
    article_id: Mapped[str] = mapped_column(String(36), ForeignKey("articles.id"), unique=True)
    
    # Sentiment
    sentiment_vader: Mapped[Optional[float]] = mapped_column(Float)  # VADER score
    sentiment_textblob: Mapped[Optional[float]] = mapped_column(Float)  # TextBlob polarity
    sentiment_subjectivity: Mapped[Optional[float]] = mapped_column(Float)
    sentiment_confidence: Mapped[Optional[float]] = mapped_column(Float)
    
    # Financial signals
    has_earnings: Mapped[bool] = mapped_column(Boolean, default=False)
    has_mna: Mapped[bool] = mapped_column(Boolean, default=False)
    has_funding: Mapped[bool] = mapped_column(Boolean, default=False)
    has_ceo_change: Mapped[bool] = mapped_column(Boolean, default=False)
    has_guidance: Mapped[bool] = mapped_column(Boolean, default=False)
    
    # Entities extracted
    companies_mentioned: Mapped[Optional[List[str]]] = mapped_column(JSON)
    people_mentioned: Mapped[Optional[List[str]]] = mapped_column(JSON)
    tickers_mentioned: Mapped[Optional[List[str]]] = mapped_column(JSON)
    amounts_mentioned: Mapped[Optional[List[dict]]] = mapped_column(JSON)  # [{amount, currency, type}]
    
    # Themes (computed from content)
    primary_theme: Mapped[Optional[str]] = mapped_column(String(50))
    secondary_themes: Mapped[Optional[List[str]]] = mapped_column(JSON)
    
    # Asymmetry flags
    is_controversial: Mapped[bool] = mapped_column(Boolean, default=False)
    is_exclusive: Mapped[bool] = mapped_column(Boolean, default=False)  # Only in this source
    
    # Processing metadata
    processed_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
    processing_time_ms: Mapped[Optional[int]] = mapped_column(Integer)
    
    # Relationships
    article: Mapped[Article] = relationship("Article", back_populates="analysis")


class CapitalFlow(Base):
    """Tracked capital movements (investments, M&A, etc.)"""
    __tablename__ = "capital_flows"
    
    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=lambda: str(uuid4()))
    flow_type: Mapped[str] = mapped_column(String(50))  # acquisition, funding, investment, ipo, etc.
    
    # Parties involved
    source_entity: Mapped[Optional[str]] = mapped_column(String(500))  # Investor/acquirer
    target_entity: Mapped[str] = mapped_column(String(500), index=True)  # Target company
    
    # Financial details
    amount: Mapped[Optional[float]] = mapped_column(Float)
    currency: Mapped[str] = mapped_column(String(10), default="USD")
    amount_usd: Mapped[Optional[float]] = mapped_column(Float)
    
    # Timing
    announced_date: Mapped[Optional[datetime]] = mapped_column(DateTime)
    expected_close: Mapped[Optional[datetime]] = mapped_column(DateTime)
    detected_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
    
    # Sources
    source_articles: Mapped[List[str]] = mapped_column(JSON)  # Article IDs
    confidence: Mapped[float] = mapped_column(Float, default=0.5)  # 0-1
    
    # Validation
    validated: Mapped[bool] = mapped_column(Boolean, default=False)
    validation_data: Mapped[Optional[dict]] = mapped_column(JSON)


class Asymmetry(Base):
    """Detected information asymmetries"""
    __tablename__ = "asymmetries"
    
    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=lambda: str(uuid4()))
    
    # The asymmetry
    topic: Mapped[str] = mapped_column(String(500))
    description: Mapped[str] = mapped_column(Text)
    
    # Coverage
    left_sources: Mapped[List[str]] = mapped_column(JSON)
    center_sources: Mapped[List[str]] = mapped_column(JSON)
    right_sources: Mapped[List[str]] = mapped_column(JSON)
    
    # Sentiment divergence
    left_sentiment: Mapped[Optional[float]] = mapped_column(Float)
    center_sentiment: Mapped[Optional[float]] = mapped_column(Float)
    right_sentiment: Mapped[Optional[float]] = mapped_column(Float)
    sentiment_divergence: Mapped[float] = mapped_column(Float)  # std dev or max diff
    
    # Magnitude
    article_count: Mapped[int] = mapped_column(Integer)
    magnitude_score: Mapped[float] = mapped_column(Float)  # Combined metric
    
    # Impact
    related_entities: Mapped[Optional[List[str]]] = mapped_column(JSON)
    
    detected_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
    expires_at: Mapped[datetime] = mapped_column(DateTime)  # When asymmetry becomes common knowledge


class Thesis(Base):
    """Generated investment theses"""
    __tablename__ = "theses"
    
    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=lambda: str(uuid4()))
    
    # Core thesis
    hypothesis: Mapped[str] = mapped_column(Text)
    confidence_score: Mapped[float] = mapped_column(Float)
    asymmetry_id: Mapped[Optional[str]] = mapped_column(String(36), ForeignKey("asymmetries.id"))
    
    # Asset
    ticker: Mapped[Optional[str]] = mapped_column(String(20))
    asset_class: Mapped[str] = mapped_column(String(20))  # stock, crypto, forex, commodity
    direction: Mapped[str] = mapped_column(String(10))  # long, short
    
    # Targets
    entry_price: Mapped[Optional[float]] = mapped_column(Float)
    target_price: Mapped[Optional[float]] = mapped_column(Float)
    stop_loss: Mapped[Optional[float]] = mapped_column(Float)
    timeframe_days: Mapped[int] = mapped_column(Integer)
    
    # Risk
    position_size_pct: Mapped[Optional[float]] = mapped_column(Float)  # Portfolio %
    kelly_fraction: Mapped[Optional[float]] = mapped_column(Float)
    var_95: Mapped[Optional[float]] = mapped_column(Float)
    
    # Status
    status: Mapped[str] = mapped_column(String(20), default="proposed")  # proposed, active, closed
    outcome: Mapped[Optional[str]] = mapped_column(String(20))  # win, loss, pending
    
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
    activated_at: Mapped[Optional[datetime]] = mapped_column(DateTime)
    closed_at: Mapped[Optional[datetime]] = mapped_column(DateTime)
    
    # Backtest results (populated after closing)
    backtest_results: Mapped[Optional[dict]] = mapped_column(JSON)
    actual_return: Mapped[Optional[float]] = mapped_column(Float)


class Report(Base):
    """Hourly and on-demand reports"""
    __tablename__ = "reports"
    
    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=lambda: str(uuid4()))
    report_type: Mapped[str] = mapped_column(String(50))  # hourly, on_demand, weekly
    
    # Period
    start_time: Mapped[datetime] = mapped_column(DateTime)
    end_time: Mapped[datetime] = mapped_column(DateTime)
    
    # Summary
    articles_processed: Mapped[int] = mapped_column(Integer)
    sources_used: Mapped[int] = mapped_column(Integer)
    themes_detected: Mapped[int] = mapped_column(Integer)
    
    # Scores
    objective_truth_score: Mapped[float] = mapped_column(Float)
    narrative_distance: Mapped[Optional[float]] = mapped_column(Float)
    
    # Content (stored as JSON for flexibility)
    summary: Mapped[dict] = mapped_column(JSON)
    step1_money_tracker: Mapped[dict] = mapped_column(JSON)
    step2_asymmetries: Mapped[Optional[dict]] = mapped_column(JSON)
    step3_validations: Mapped[Optional[dict]] = mapped_column(JSON)
    step4_positions: Mapped[Optional[dict]] = mapped_column(JSON)
    step5_theses: Mapped[dict] = mapped_column(JSON)
    objective_truth: Mapped[dict] = mapped_column(JSON)
    
    # Anxiety-compatible graph data
    graph_nodes: Mapped[Optional[List[dict]]] = mapped_column(JSON)
    graph_edges: Mapped[Optional[List[dict]]] = mapped_column(JSON)
    
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
    generated_in_ms: Mapped[Optional[int]] = mapped_column(Integer)
    
    # File paths
    json_path: Mapped[Optional[str]] = mapped_column(String(500))
    markdown_path: Mapped[Optional[str]] = mapped_column(String(500))


# Database engine and session factory
engine = create_async_engine(settings.DATABASE_URL, echo=False)
async_session_maker = async_sessionmaker(engine, expire_on_commit=False, class_=AsyncSession)


async def init_db() -> None:
    """Initialize database tables"""
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)


async def get_async_session() -> AsyncGenerator[AsyncSession, None]:
    """Get async database session"""
    async with async_session_maker() as session:
        try:
            yield session
            await session.commit()
        except Exception:
            await session.rollback()
            raise
        finally:
            await session.close()


class DatabaseManager:
    """High-level database operations"""
    
    @staticmethod
    async def add_article(session: AsyncSession, article_data: dict) -> Article:
        """Add a new article, handling duplicates"""
        # Check for existing
        existing = await session.execute(
            select(Article).where(Article.url == article_data["url"])
        )
        if existing.scalar_one_or_none():
            raise ValueError(f"Article already exists: {article_data['url']}")
        
        article = Article(**article_data)
        session.add(article)
        await session.flush()
        return article
    
    @staticmethod
    async def get_recent_articles(
        session: AsyncSession, 
        hours: int = 24,
        limit: int = 500
    ) -> List[Article]:
        """Get articles from the last N hours"""
        from datetime import timedelta
        
        cutoff = datetime.utcnow() - timedelta(hours=hours)
        result = await session.execute(
            select(Article)
            .where(Article.published_at >= cutoff)
            .order_by(Article.published_at.desc())
            .limit(limit)
        )
        return result.scalars().all()
    
    @staticmethod
    async def get_article_stats(session: AsyncSession, hours: int = 24) -> dict:
        """Get statistics for recent articles"""
        from datetime import timedelta
        
        cutoff = datetime.utcnow() - timedelta(hours=hours)
        
        result = await session.execute(
            select(
                func.count(Article.id).label("total"),
                func.avg(Article.sentiment_score).label("avg_sentiment"),
                func.count(func.distinct(Article.source)).label("sources"),
            ).where(Article.published_at >= cutoff)
        )
        row = result.one()
        
        return {
            "total_articles": row.total,
            "avg_sentiment": float(row.avg_sentiment) if row.avg_sentiment else 0.0,
            "unique_sources": row.sources,
        }
    
    @staticmethod
    async def get_sentiment_by_source(
        session: AsyncSession, 
        hours: int = 24
    ) -> List[dict]:
        """Get average sentiment grouped by source"""
        from datetime import timedelta
        
        cutoff = datetime.utcnow() - timedelta(hours=hours)
        
        result = await session.execute(
            select(
                Article.source,
                Article.source_category,
                Article.bias_score,
                func.count(Article.id).label("count"),
                func.avg(Article.sentiment_score).label("avg_sentiment"),
            )
            .where(Article.published_at >= cutoff)
            .group_by(Article.source, Article.source_category, Article.bias_score)
            .order_by(func.avg(Article.sentiment_score).desc())
        )
        
        return [
            {
                "source": row.source,
                "category": row.source_category,
                "bias_score": row.bias_score,
                "article_count": row.count,
                "avg_sentiment": float(row.avg_sentiment) if row.avg_sentiment else 0.0,
            }
            for row in result.all()
        ]