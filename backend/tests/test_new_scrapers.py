"""Registry smoke tests for the live-data scraper set."""
from app.scrapers.registry import get_all_scrapers, get_scraper_by_name


class TestUpdatedRegistry:
    def test_get_all_scrapers(self):
        scrapers = get_all_scrapers()
        assert len(scrapers) == 4

    def test_get_scraper_by_name(self):
        assert get_scraper_by_name("openrouter").PROVIDER_NAME == "OpenRouter"
        assert get_scraper_by_name("google ai studio").PROVIDER_NAME == "Google AI Studio"
        assert get_scraper_by_name("cohere").PROVIDER_NAME == "Cohere"
