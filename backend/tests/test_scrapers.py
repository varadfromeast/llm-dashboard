"""Tests for live-data scrapers."""
import pytest

from app.scrapers.base import BaseScraper, ModelData
from app.scrapers.cohere import CohereScraper
from app.scrapers.google import GoogleScraper
from app.scrapers.groq import GroqScraper
from app.scrapers.openrouter import OpenRouterScraper
from app.scrapers.registry import get_all_scrapers, get_scraper_by_name


class TestBaseScraper:
    def test_detect_capabilities_tool_calling(self):
        class Dummy(BaseScraper):
            PROVIDER_NAME = "dummy"
            async def scrape(self):
                return []

        s = Dummy()
        caps = s._detect_capabilities("gpt-4-turbo", "a powerful model with function calling")
        assert caps["tool_calling"] is True

    def test_detect_capabilities_reasoning(self):
        class Dummy(BaseScraper):
            PROVIDER_NAME = "dummy"
            async def scrape(self):
                return []

        s = Dummy()
        caps = s._detect_capabilities("deepseek-r1", "reasoning model")
        assert caps["reasoning"] is True


class TestModelData:
    def test_to_dict(self):
        model = ModelData(provider="Test", model_id="test-1", display_name="Test Model", context_window=8192)
        payload = model.to_dict()
        assert payload["provider"] == "Test"
        assert payload["model_id"] == "test-1"
        assert payload["context_window"] == 8192


class TestScrapers:
    @pytest.mark.parametrize("ScraperClass", [
        OpenRouterScraper,
        GroqScraper,
        GoogleScraper,
        CohereScraper,
    ])
    def test_scraper_produces_models(self, ScraperClass):
        import asyncio

        async def run():
            scraper = ScraperClass()
            models = await scraper.scrape()
            await scraper.close()
            return models

        models = asyncio.get_event_loop().run_until_complete(run())
        assert isinstance(models, list)
        for model in models:
            assert isinstance(model, ModelData)
            assert model.provider == ScraperClass.PROVIDER_NAME
            assert model.model_id
            assert model.display_name


class TestRegistry:
    def test_get_all_scrapers(self):
        scrapers = get_all_scrapers()
        providers = {s.PROVIDER_NAME for s in scrapers}
        assert providers == {"OpenRouter", "Groq", "Google AI Studio", "Cohere"}

    def test_get_scraper_by_name(self):
        scraper = get_scraper_by_name("groq")
        assert scraper is not None
        assert scraper.PROVIDER_NAME == "Groq"

    def test_get_scraper_by_name_unknown(self):
        assert get_scraper_by_name("nonexistent") is None
