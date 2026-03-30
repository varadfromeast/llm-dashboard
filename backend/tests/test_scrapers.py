"""Tests for provider scrapers."""
import pytest
from app.scrapers.base import ModelData, BaseScraper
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

    def test_detect_capabilities_code(self):
        class Dummy(BaseScraper):
            PROVIDER_NAME = "dummy"
            async def scrape(self):
                return []
        
        s = Dummy()
        caps = s._detect_capabilities("codegemma-7b", "")
        assert caps["code_gen"] is True

    def test_detect_tool_calling_known_models(self):
        class Dummy(BaseScraper):
            PROVIDER_NAME = "dummy"
            async def scrape(self):
                return []
        
        s = Dummy()
        assert s._detect_tool_calling("gpt-4") is True
        assert s._detect_tool_calling("llama-3.1-70b") is True
        assert s._detect_tool_calling("unknown-tiny-model") is False


class TestModelData:
    def test_to_dict(self):
        model = ModelData(
            provider="Test",
            model_id="test-1",
            display_name="Test Model",
            context_window=8192,
            tool_calling=True,
        )
        
        d = model.to_dict()
        assert d["provider"] == "Test"
        assert d["model_id"] == "test-1"
        assert d["context_window"] == 8192
        assert d["tool_calling"] is True


class TestScrapers:
    @pytest.mark.parametrize("ScraperClass", [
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
    ])
    def test_scraper_produces_models(self, ScraperClass):
        import asyncio
        
        async def run():
            scraper = ScraperClass()
            models = await scraper.scrape()
            await scraper.close()
            return models
        
        models = asyncio.get_event_loop().run_until_complete(run())
        assert len(models) > 0
        
        for model in models:
            assert isinstance(model, ModelData)
            assert model.provider == ScraperClass.PROVIDER_NAME
            assert model.model_id
            assert model.display_name


class TestRegistry:
    def test_get_all_scrapers(self):
        scrapers = get_all_scrapers()
        assert len(scrapers) == 14
        providers = {s.PROVIDER_NAME for s in scrapers}
        assert "Groq" in providers
        assert "Google AI Studio" in providers
        assert "OpenRouter" in providers

    def test_get_scraper_by_name(self):
        scraper = get_scraper_by_name("groq")
        assert scraper is not None
        assert scraper.PROVIDER_NAME == "Groq"

    def test_get_scraper_by_name_unknown(self):
        scraper = get_scraper_by_name("nonexistent")
        assert scraper is None
