"""Scraper registry - imports all scrapers."""
from app.scrapers.openrouter import OpenRouterScraper
from app.scrapers.groq import GroqScraper
from app.scrapers.google import GoogleScraper
from app.scrapers.huggingface import HuggingFaceScraper
from app.scrapers.github_models import GitHubModelsScraper
from app.scrapers.cloudflare import CloudflareScraper
from app.scrapers.together import TogetherScraper
from app.scrapers.fireworks import FireworksScraper
from app.scrapers.cerebras import CerebrasScraper
from app.scrapers.nvidia_nim import NvidiaNimScraper
from app.scrapers.mistral import MistralScraper
from app.scrapers.cohere import CohereScraper
from app.scrapers.opencode_zen import OpenCodeZenScraper
from app.scrapers.vercel import VercelScraper

# All available scrapers
ALL_SCRAPERS = [
    OpenRouterScraper,
    GroqScraper,
    GoogleScraper,
    HuggingFaceScraper,
    GitHubModelsScraper,
    CloudflareScraper,
    TogetherScraper,
    FireworksScraper,
    CerebrasScraper,
    NvidiaNimScraper,
    MistralScraper,
    CohereScraper,
    OpenCodeZenScraper,
    VercelScraper,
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
