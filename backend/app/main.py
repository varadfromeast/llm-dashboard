"""Free LLM Leaderboard - FastAPI Backend"""
import logging
from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.config import settings
from app.models.database import init_db
from app.api.routes import router
from app.api.websocket import ws_router
from app.services.scheduler import start_scheduler, stop_scheduler

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
)
logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan manager."""
    logger.info("Starting Free LLM Leaderboard...")
    await init_db()
    await start_scheduler()
    logger.info("Application started successfully")
    yield
    logger.info("Shutting down...")
    await stop_scheduler()


app = FastAPI(
    title="Free LLM Leaderboard",
    description="Real-time ranking of free LLM providers and models",
    version="1.0.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(router, prefix="/api")
app.include_router(ws_router)


@app.get("/health")
async def health_check():
    return {"status": "healthy", "version": "1.0.0"}
