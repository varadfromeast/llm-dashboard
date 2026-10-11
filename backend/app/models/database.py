"""Database models and schema."""
import os
from sqlalchemy import Column, Integer, String, Float, Boolean, DateTime, Text, Enum as SQLEnum
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession, async_sessionmaker
from sqlalchemy.orm import DeclarativeBase
import enum

from app.config import settings
from app.utils import utc_now


class Base(DeclarativeBase):
    pass


class CapabilityType(str, enum.Enum):
    TOOL_CALLING = "tool_calling"
    MULTIMODAL = "multimodal"
    REASONING = "reasoning"
    CODE_GEN = "code_gen"
    VISION = "vision"
    AUDIO = "audio"
    JSON_MODE = "json_mode"


class FreeTierStatus(str, enum.Enum):
    FULLY_FREE = "fully_free"
    FREE_TIER = "free_tier"
    TRIAL = "trial"
    LIMITED_FREE = "limited_free"


class Model(Base):
    __tablename__ = "models"

    id = Column(Integer, primary_key=True, autoincrement=True)
    provider = Column(String(100), nullable=False, index=True)
    model_id = Column(String(255), nullable=False)
    display_name = Column(String(255), nullable=False)
    endpoint = Column(Text, nullable=True)
    model_url = Column(Text, nullable=True)  # Link to provider's model page
    
    # Context & limits
    context_window = Column(Integer, default=0)
    max_output_tokens = Column(Integer, default=0)
    rpm = Column(Integer, default=0)  # Requests per minute
    tpm = Column(Integer, default=0)  # Tokens per minute
    rpd = Column(Integer, default=0)  # Requests per day
    
    # Capabilities
    tool_calling = Column(Boolean, default=False)
    multimodal = Column(Boolean, default=False)
    reasoning = Column(Boolean, default=False)
    code_gen = Column(Boolean, default=False)
    vision = Column(Boolean, default=False)
    audio = Column(Boolean, default=False)
    json_mode = Column(Boolean, default=False)
    
    # Free tier info
    free_tier_status = Column(SQLEnum(FreeTierStatus), default=FreeTierStatus.FULLY_FREE)
    free_tier_conditions = Column(Text, nullable=True)
    
    # Scoring
    score = Column(Float, default=0.0)
    score_context = Column(Float, default=0.0)
    score_rate_limit = Column(Float, default=0.0)
    score_agentic = Column(Float, default=0.0)
    score_coding = Column(Float, default=0.0)
    
    # Metadata
    last_updated = Column(DateTime, default=utc_now)
    created_at = Column(DateTime, default=utc_now)
    is_active = Column(Boolean, default=True)
    raw_data = Column(Text, nullable=True)  # JSON of raw scraped data
    
    def __repr__(self):
        return f"<Model(provider={self.provider}, model={self.display_name}, score={self.score})>"


class ScrapeRun(Base):
    __tablename__ = "scrape_runs"

    id = Column(Integer, primary_key=True, autoincrement=True)
    provider = Column(String(100), nullable=False)
    started_at = Column(DateTime, default=utc_now)
    completed_at = Column(DateTime, nullable=True)
    success = Column(Boolean, default=False)
    models_found = Column(Integer, default=0)
    error_message = Column(Text, nullable=True)


# Database engine & session
engine = None
async_session = None


async def init_db():
    """Initialize database and create tables."""
    global engine, async_session
    
    os.makedirs("./data", exist_ok=True)
    
    engine = create_async_engine(
        settings.DATABASE_URL,
        echo=False,
        future=True,
    )
    
    async_session = async_sessionmaker(
        engine,
        class_=AsyncSession,
        expire_on_commit=False,
    )
    
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)


async def get_session() -> AsyncSession:
    """Get database session."""
    async with async_session() as session:
        yield session
