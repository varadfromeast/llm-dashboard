"""Scraper registry - imports all scrapers."""
from app.scrapers.openrouter import OpenRouterScraper
from app.scrapers.groq import GroqScraper
from app.scrapers.google import GoogleScraper
from app.scrapers.cohere import CohereScraper

# All available scrapers
ALL_SCRAPERS = [
    OpenRouterScraper,
    GroqScraper,
    GoogleScraper,
    CohereScraper,
]


def get_all_scrapers():
    """Instantiate all scrapers."""
    return [ScraperClass() for ScraperClass in ALL_SCRAPERS]


def get_scraper_by_name(name: str):
    """Get a specific scraper by provider name."""
    for ScraperClass in ALL_SCRAPERS:
        if ScraperClass.PROVIDER_NAME.lower() == name.lower():
            return ScraperClass()
    return None
