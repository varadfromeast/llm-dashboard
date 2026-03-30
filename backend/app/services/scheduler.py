"""Background scheduler for periodic scraping."""
import logging
from apscheduler.schedulers.asyncio import AsyncIOScheduler
from app.config import settings
from app.services.scraper_service import run_all_scrapers

logger = logging.getLogger(__name__)

scheduler = AsyncIOScheduler()


async def start_scheduler():
    """Start the background scraping scheduler."""
    scheduler.add_job(
        run_all_scrapers,
        "interval",
        minutes=settings.SCRAPE_INTERVAL_MINUTES,
        id="scrape_all",
        name="Scrape all providers",
        max_instances=1,
        coalesce=True,
    )
    
    scheduler.start()
    logger.info(f"Scheduler started: scraping every {settings.SCRAPE_INTERVAL_MINUTES} minutes")
    
    # Run initial scrape
    import asyncio

    async def _initial_scrape():
        try:
            await run_all_scrapers()
        except Exception as e:
            logger.error(f"Initial scrape failed: {e}")

    asyncio.create_task(_initial_scrape())


async def stop_scheduler():
    """Stop the scheduler."""
    scheduler.shutdown(wait=False)
    logger.info("Scheduler stopped")
