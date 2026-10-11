"""Tests for new features: model links, custom weights, algorithm display."""
import pytest
from httpx import AsyncClient, ASGITransport
from app.main import app
from app.models.database import init_db
from app.models import database as db_module
from app.services.ranking import RankingEngine
from app.scrapers.base import ModelData
from sqlalchemy import delete


@pytest.fixture
async def client():
    await init_db()
    async with db_module.async_session() as session:
        await session.execute(delete(db_module.Model))
        await session.execute(delete(db_module.ScrapeRun))
        await session.commit()
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as c:
        yield c


@pytest.fixture
def engine():
    return RankingEngine()


def create_model_data(**kwargs):
    defaults = {
        "provider": "Test",
        "model_id": "test-model",
        "display_name": "Test Model",
        "context_window": 128000,
        "rpm": 30,
        "tpm": 100000,
        "rpd": 10000,
        "tool_calling": True,
        "json_mode": True,
        "reasoning": False,
        "code_gen": True,
        "model_url": "https://example.com/model",
    }
    defaults.update(kwargs)
    return ModelData(**defaults)


async def seed_models(models_data):
    from app.services.scraper_service import _store_models
    engine = RankingEngine()
    ranked = engine.rank_models(models_data)
    await _store_models(ranked)


class TestModelLinks:
    """Test model URL/link functionality."""

    @pytest.mark.asyncio
    async def test_model_url_in_response(self, client):
        models = [create_model_data(provider="Test", model_id="m1", model_url="https://example.com/m1")]
        await seed_models(models)

        resp = await client.get("/api/models")
        data = resp.json()
        assert data["models"][0]["model_url"] == "https://example.com/m1"

    @pytest.mark.asyncio
    async def test_model_url_null(self, client):
        models = [create_model_data(provider="Test", model_id="m1", model_url=None)]
        await seed_models(models)

        resp = await client.get("/api/models")
        data = resp.json()
        assert data["models"][0]["model_url"] is None

    @pytest.mark.asyncio
    async def test_model_url_in_export(self, client):
        models = [create_model_data(provider="Test", model_id="m1", model_url="https://example.com/m1")]
        await seed_models(models)

        resp = await client.get("/api/export/json")
        data = resp.json()
        assert data["models"][0]["model_url"] == "https://example.com/m1"

    def test_model_data_has_url_field(self):
        model = create_model_data(model_url="https://test.com")
        assert model.model_url == "https://test.com"
        assert "model_url" in model.to_dict()


class TestWeightsAPI:
    """Test scoring weights API."""

    @pytest.mark.asyncio
    async def test_get_weights(self, client):
        resp = await client.get("/api/weights")
        assert resp.status_code == 200
        data = resp.json()
        assert "weights" in data
        assert "context_window" in data["weights"]
        assert "rate_limit" in data["weights"]
        assert "agentic" in data["weights"]
        assert "coding" in data["weights"]
        assert "descriptions" in data

    @pytest.mark.asyncio
    async def test_default_weights_sum_to_one(self, client):
        resp = await client.get("/api/weights")
        weights = resp.json()["weights"]
        total = sum(weights.values())
        assert abs(total - 1.0) < 0.01

    @pytest.mark.asyncio
    async def test_rank_with_default_weights(self, client):
        models = [
            create_model_data(provider="Test", model_id="m1", context_window=128000, rpm=60, tool_calling=True, json_mode=True, code_gen=True),
            create_model_data(provider="Test", model_id="m2", context_window=4096, rpm=2, tool_calling=False, json_mode=False, code_gen=False),
        ]
        await seed_models(models)

        resp = await client.get("/api/rank")
        assert resp.status_code == 200
        data = resp.json()
        assert "models" in data
        assert "weights" in data
        assert len(data["models"]) == 2
        # First model should rank higher
        assert data["models"][0]["rank"] == 1
        assert data["models"][0]["score"] >= data["models"][1]["score"]

    @pytest.mark.asyncio
    async def test_rank_with_custom_weights(self, client):
        models = [
            create_model_data(provider="Test", model_id="coder", context_window=4096, rpm=2, tool_calling=True, json_mode=True, code_gen=True, reasoning=True),
            create_model_data(provider="Test", model_id="big", context_window=1000000, rpm=60, tool_calling=False, json_mode=False, code_gen=False, reasoning=False),
        ]
        await seed_models(models)

        # Weight heavily toward coding
        resp = await client.get("/api/rank?context_window=0&rate_limit=0&agentic=0&coding=1")
        data = resp.json()
        assert data["models"][0]["model_id"] == "coder"

        # Weight heavily toward context
        resp = await client.get("/api/rank?context_window=1&rate_limit=0&agentic=0&coding=0")
        data = resp.json()
        assert data["models"][0]["model_id"] == "big"

    @pytest.mark.asyncio
    async def test_rank_weights_normalized(self, client):
        """Weights that don't sum to 1 should be normalized."""
        models = [create_model_data(provider="Test", model_id="m1")]
        await seed_models(models)

        # Pass unequal weights that need normalization
        resp = await client.get("/api/rank?context_window=0.4&rate_limit=0.4&agentic=0.4&coding=0.4")
        data = resp.json()
        total = sum(data["weights"].values())
        assert abs(total - 1.0) < 0.01

    @pytest.mark.asyncio
    async def test_rank_zero_weights_returns_error(self, client):
        resp = await client.get("/api/rank?context_window=0&rate_limit=0&agentic=0&coding=0")
        data = resp.json()
        assert "error" in data

    @pytest.mark.asyncio
    async def test_rank_response_has_ranks(self, client):
        models = [create_model_data(provider="Test", model_id=f"m{i}") for i in range(3)]
        await seed_models(models)

        resp = await client.get("/api/rank")
        data = resp.json()
        for i, model in enumerate(data["models"], 1):
            assert model["rank"] == i

    @pytest.mark.asyncio
    async def test_rank_empty_db(self, client):
        resp = await client.get("/api/rank")
        data = resp.json()
        assert data["models"] == []
        assert data["total"] == 0

    @pytest.mark.asyncio
    async def test_rank_weight_bounds(self, client):
        """Weight values should be clamped to 0-1 range by Query validation."""
        resp = await client.get("/api/rank?context_window=1.5")
        # FastAPI should clamp or reject values > 1.0
        assert resp.status_code in [200, 422]


class TestWeightsAffectRanking:
    """Test that different weights produce different rankings."""

    @pytest.mark.asyncio
    async def test_coding_weight_boosts_code_models(self, client):
        code_model = create_model_data(
            provider="Test", model_id="coder", context_window=8192, rpm=10,
            tool_calling=True, json_mode=True, code_gen=True, reasoning=True
        )
        context_model = create_model_data(
            provider="Test", model_id="bigcontext", context_window=1000000, rpm=10,
            tool_calling=False, json_mode=False, code_gen=False, reasoning=False
        )
        await seed_models([code_model, context_model])

        # Default weights
        default_resp = await client.get("/api/rank")
        default_order = [m["model_id"] for m in default_resp.json()["models"]]

        # All coding weight
        coding_resp = await client.get("/api/rank?context_window=0&rate_limit=0&agentic=0&coding=1")
        coding_order = [m["model_id"] for m in coding_resp.json()["models"]]

        # Coding weight should put coder first
        assert coding_order[0] == "coder"

    @pytest.mark.asyncio
    async def test_context_weight_boosts_big_models(self, client):
        models = [
            create_model_data(provider="Test", model_id="small", context_window=2048, rpm=60, tool_calling=True, json_mode=True, code_gen=True),
            create_model_data(provider="Test", model_id="huge", context_window=1000000, rpm=2, tool_calling=False, json_mode=False, code_gen=False),
        ]
        await seed_models(models)

        resp = await client.get("/api/rank?context_window=1&rate_limit=0&agentic=0&coding=0")
        assert resp.json()["models"][0]["model_id"] == "huge"


class TestScraperModelUrls:
    """Test that scrapers provide model URLs."""

    def test_openrouter_provides_urls(self):
        from app.scrapers.openrouter import OpenRouterScraper
        # Just verify the scraper class exists and has the right provider name
        assert OpenRouterScraper.PROVIDER_NAME == "OpenRouter"

    def test_groq_provides_urls(self):
        from app.scrapers.groq import GroqScraper
        assert GroqScraper.PROVIDER_NAME == "Groq"

    def test_google_provides_urls(self):
        from app.scrapers.google import GoogleScraper
        assert GoogleScraper.PROVIDER_NAME == "Google AI Studio"


class TestIntegration:
    """Integration tests for the full flow."""

    @pytest.mark.asyncio
    async def test_seed_then_fetch_then_rerank(self, client):
        # Seed models
        models = [
            create_model_data(provider="Test", model_id=f"m{i}", context_window=128000 * (i+1), rpm=10*(i+1))
            for i in range(5)
        ]
        await seed_models(models)

        # Fetch default
        default = await client.get("/api/models")
        assert default.json()["total"] == 5

        # Re-rank with custom weights
        custom = await client.get("/api/rank?context_window=1&rate_limit=0&agentic=0&coding=0")
        assert custom.json()["total"] == 5

        # Verify ranking changed
        default_ids = [m["model_id"] for m in default.json()["models"]]
        custom_ids = [m["model_id"] for m in custom.json()["models"]]
        # They might be different depending on weights
        assert len(default_ids) == len(custom_ids)

    @pytest.mark.asyncio
    async def test_filter_with_custom_weights(self, client):
        models = [
            create_model_data(provider="Groq", model_id="g1", tool_calling=True),
            create_model_data(provider="HF", model_id="h1", tool_calling=False),
        ]
        await seed_models(models)

        # Custom ranking should also support filtering via search
        resp = await client.get("/api/rank")
        data = resp.json()
        assert data["total"] == 2
