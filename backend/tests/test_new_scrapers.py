"""Tests for new provider scrapers (NVIDIA NIM, Mistral, Cohere, OpenCode Zen, Vercel)."""
import pytest
from app.scrapers.base import ModelData, BaseScraper
from app.scrapers.nvidia_nim import NvidiaNimScraper
from app.scrapers.mistral import MistralScraper
from app.scrapers.cohere import CohereScraper
from app.scrapers.opencode_zen import OpenCodeZenScraper
from app.scrapers.vercel import VercelScraper
from app.scrapers.registry import get_all_scrapers, get_scraper_by_name


class TestNvidiaNimScraper:
    def test_produces_models(self):
        import asyncio

        async def run():
            scraper = NvidiaNimScraper()
            models = await scraper.scrape()
            await scraper.close()
            return models

        models = asyncio.get_event_loop().run_until_complete(run())
        assert len(models) > 0

        for model in models:
            assert isinstance(model, ModelData)
            assert model.provider == "NVIDIA NIM"
            assert model.model_id
            assert model.display_name
            assert model.context_window > 0
            assert model.rpm == 40

    def test_has_llama_models(self):
        import asyncio

        async def run():
            scraper = NvidiaNimScraper()
            models = await scraper.scrape()
            await scraper.close()
            return models

        models = asyncio.get_event_loop().run_until_complete(run())
        model_ids = [m.model_id for m in models]
        assert "meta/llama-3.3-70b-instruct" in model_ids
        assert "meta/llama-3.1-8b-instruct" in model_ids

    def test_has_nemotron_reasoning(self):
        import asyncio

        async def run():
            scraper = NvidiaNimScraper()
            models = await scraper.scrape()
            await scraper.close()
            return models

        models = asyncio.get_event_loop().run_until_complete(run())
        nemotron = [m for m in models if "nemotron" in m.model_id.lower()]
        assert len(nemotron) > 0
        # Check that ultra 253b has reasoning
        ultra = [m for m in models if "ultra" in m.model_id.lower()]
        assert len(ultra) > 0
        assert ultra[0].reasoning is True

    def test_free_tier_status(self):
        import asyncio

        async def run():
            scraper = NvidiaNimScraper()
            models = await scraper.scrape()
            await scraper.close()
            return models

        models = asyncio.get_event_loop().run_until_complete(run())
        for model in models:
            assert model.free_tier_status in ("free_tier", "fully_free")
            assert "API key" in model.free_tier_conditions


class TestMistralScraper:
    def test_produces_models(self):
        import asyncio

        async def run():
            scraper = MistralScraper()
            models = await scraper.scrape()
            await scraper.close()
            return models

        models = asyncio.get_event_loop().run_until_complete(run())
        assert len(models) > 0

        for model in models:
            assert isinstance(model, ModelData)
            assert model.provider == "Mistral"
            assert model.model_id
            assert model.display_name
            assert model.context_window > 0
            assert model.rpm == 60
            assert model.tpm == 500000

    def test_has_open_models(self):
        import asyncio

        async def run():
            scraper = MistralScraper()
            models = await scraper.scrape()
            await scraper.close()
            return models

        models = asyncio.get_event_loop().run_until_complete(run())
        model_ids = [m.model_id for m in models]
        assert "open-mistral-7b" in model_ids
        assert "open-mixtral-8x7b" in model_ids
        assert "open-mixtral-8x22b" in model_ids

    def test_codestral_mamba_is_code(self):
        import asyncio

        async def run():
            scraper = MistralScraper()
            models = await scraper.scrape()
            await scraper.close()
            return models

        models = asyncio.get_event_loop().run_until_complete(run())
        codestral = [m for m in models if "codestral-mamba" in m.model_id]
        assert len(codestral) > 0
        assert codestral[0].code_gen is True

    def test_endpoint(self):
        import asyncio

        async def run():
            scraper = MistralScraper()
            models = await scraper.scrape()
            await scraper.close()
            return models

        models = asyncio.get_event_loop().run_until_complete(run())
        for model in models:
            assert model.endpoint == "https://api.mistral.ai/v1/chat/completions"


class TestCohereScraper:
    def test_produces_models(self):
        import asyncio

        async def run():
            scraper = CohereScraper()
            models = await scraper.scrape()
            await scraper.close()
            return models

        models = asyncio.get_event_loop().run_until_complete(run())
        assert len(models) > 0

        for model in models:
            assert isinstance(model, ModelData)
            assert model.provider == "Cohere"
            assert model.model_id
            assert model.display_name
            assert model.context_window > 0
            assert model.rpm == 20

    def test_has_command_models(self):
        import asyncio

        async def run():
            scraper = CohereScraper()
            models = await scraper.scrape()
            await scraper.close()
            return models

        models = asyncio.get_event_loop().run_until_complete(run())
        model_ids = [m.model_id for m in models]
        assert "command-a-03-2025" in model_ids
        assert "command-r-plus-08-2024" in model_ids
        assert "command-r-08-2024" in model_ids
        assert "command-r7b-12-2024" in model_ids

    def test_command_a_has_large_context(self):
        import asyncio

        async def run():
            scraper = CohereScraper()
            models = await scraper.scrape()
            await scraper.close()
            return models

        models = asyncio.get_event_loop().run_until_complete(run())
        cmd_a = [m for m in models if "command-a" in m.model_id]
        assert len(cmd_a) > 0
        assert cmd_a[0].context_window == 256000
        assert cmd_a[0].max_output_tokens == 8000
        assert cmd_a[0].tool_calling is True

    def test_all_models_tool_calling(self):
        import asyncio

        async def run():
            scraper = CohereScraper()
            models = await scraper.scrape()
            await scraper.close()
            return models

        models = asyncio.get_event_loop().run_until_complete(run())
        for model in models:
            assert model.tool_calling is True


class TestOpenCodeZenScraper:
    def test_produces_models(self):
        import asyncio

        async def run():
            scraper = OpenCodeZenScraper()
            models = await scraper.scrape()
            await scraper.close()
            return models

        models = asyncio.get_event_loop().run_until_complete(run())
        assert len(models) > 0

        for model in models:
            assert isinstance(model, ModelData)
            assert model.provider == "OpenCode Zen"
            assert model.model_id
            assert model.display_name
            assert model.context_window > 0
            assert model.rpm == 30
            assert model.tpm == 60000
            assert model.rpd == 14400

    def test_has_free_models(self):
        import asyncio

        async def run():
            scraper = OpenCodeZenScraper()
            models = await scraper.scrape()
            await scraper.close()
            return models

        models = asyncio.get_event_loop().run_until_complete(run())
        model_ids = [m.model_id for m in models]
        assert "big-pickle" in model_ids
        assert "mimo-v2-flash-free" in model_ids
        assert "nemotron-3-super-free" in model_ids
        assert "minimax-m2.5-free" in model_ids

    def test_endpoint(self):
        import asyncio

        async def run():
            scraper = OpenCodeZenScraper()
            models = await scraper.scrape()
            await scraper.close()
            return models

        models = asyncio.get_event_loop().run_until_complete(run())
        for model in models:
            assert model.endpoint == "https://opencode.ai/zen/v1/chat/completions"

    def test_free_tier_conditions(self):
        import asyncio

        async def run():
            scraper = OpenCodeZenScraper()
            models = await scraper.scrape()
            await scraper.close()
            return models

        models = asyncio.get_event_loop().run_until_complete(run())
        for model in models:
            assert "free" in model.free_tier_conditions.lower() or "limited" in model.free_tier_conditions.lower()


class TestVercelScraper:
    def test_produces_models(self):
        import asyncio

        async def run():
            scraper = VercelScraper()
            models = await scraper.scrape()
            await scraper.close()
            return models

        models = asyncio.get_event_loop().run_until_complete(run())
        assert len(models) > 0

        for model in models:
            assert isinstance(model, ModelData)
            assert model.provider == "Vercel AI Gateway"
            assert model.model_id
            assert model.display_name
            assert model.context_window > 0

    def test_has_multi_provider_models(self):
        import asyncio

        async def run():
            scraper = VercelScraper()
            models = await scraper.scrape()
            await scraper.close()
            return models

        models = asyncio.get_event_loop().run_until_complete(run())
        model_ids = [m.model_id for m in models]
        # Should have models from multiple providers
        assert any("google" in mid for mid in model_ids)
        assert any("openai" in mid for mid in model_ids)
        assert any("anthropic" in mid for mid in model_ids)

    def test_free_tier_status(self):
        import asyncio

        async def run():
            scraper = VercelScraper()
            models = await scraper.scrape()
            await scraper.close()
            return models

        models = asyncio.get_event_loop().run_until_complete(run())
        for model in models:
            assert model.free_tier_status == "free_tier"
            assert "credits" in model.free_tier_conditions.lower()

    def test_endpoint(self):
        import asyncio

        async def run():
            scraper = VercelScraper()
            models = await scraper.scrape()
            await scraper.close()
            return models

        models = asyncio.get_event_loop().run_until_complete(run())
        for model in models:
            assert model.endpoint == "https://ai-gateway.vercel.sh/v1/chat/completions"

    def test_has_vision_models(self):
        import asyncio

        async def run():
            scraper = VercelScraper()
            models = await scraper.scrape()
            await scraper.close()
            return models

        models = asyncio.get_event_loop().run_until_complete(run())
        vision_models = [m for m in models if m.vision is True]
        assert len(vision_models) > 0


class TestUpdatedRegistry:
    def test_get_all_scrapers_includes_new(self):
        scrapers = get_all_scrapers()
        assert len(scrapers) == 14  # 9 old + 5 new
        providers = {s.PROVIDER_NAME for s in scrapers}
        assert "NVIDIA NIM" in providers
        assert "Mistral" in providers
        assert "Cohere" in providers
        assert "OpenCode Zen" in providers
        assert "Vercel AI Gateway" in providers

    def test_get_scraper_by_name_new(self):
        scraper = get_scraper_by_name("nvidia nim")
        assert scraper is not None
        assert scraper.PROVIDER_NAME == "NVIDIA NIM"

        scraper = get_scraper_by_name("mistral")
        assert scraper is not None
        assert scraper.PROVIDER_NAME == "Mistral"

        scraper = get_scraper_by_name("cohere")
        assert scraper is not None
        assert scraper.PROVIDER_NAME == "Cohere"

        scraper = get_scraper_by_name("opencode zen")
        assert scraper is not None
        assert scraper.PROVIDER_NAME == "OpenCode Zen"

        scraper = get_scraper_by_name("vercel ai gateway")
        assert scraper is not None
        assert scraper.PROVIDER_NAME == "Vercel AI Gateway"
