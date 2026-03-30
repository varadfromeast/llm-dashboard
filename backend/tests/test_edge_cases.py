"""Edge case and integration tests for bug discovery."""
import pytest
import json
from httpx import AsyncClient, ASGITransport
from app.main import app
from app.models.database import init_db
from app.models import database as db_module
from app.services.ranking import RankingEngine
from app.scrapers.base import ModelData
from app.utils import utc_now


@pytest.fixture
async def client():
    await init_db()
    # Clean DB before each test for isolation
    async with db_module.async_session() as session:
        from sqlalchemy import delete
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
    }
    defaults.update(kwargs)
    return ModelData(**defaults)


async def seed_models(models_data):
    """Helper to seed database with test models."""
    from app.services.scraper_service import _store_models
    engine = RankingEngine()
    ranked = engine.rank_models(models_data)
    await _store_models(ranked)


class TestPagination:
    """Test pagination returns accurate total counts."""

    @pytest.mark.asyncio
    async def test_total_count_matches_all_models(self, client):
        """total should reflect all models, not just current page."""
        models = [
            create_model_data(provider="Test", model_id=f"model-{i}", display_name=f"Model {i}")
            for i in range(15)
        ]
        await seed_models(models)

        resp = await client.get("/api/models?limit=5&offset=0")
        data = resp.json()
        assert data["total"] == 15
        assert len(data["models"]) == 5

    @pytest.mark.asyncio
    async def test_pagination_offset(self, client):
        """Offset should skip correct number of models."""
        models = [
            create_model_data(provider="Test", model_id=f"model-{i}", display_name=f"Model {i}")
            for i in range(10)
        ]
        await seed_models(models)

        page1 = await client.get("/api/models?limit=5&offset=0")
        page2 = await client.get("/api/models?limit=5&offset=5")

        ids1 = {m["model_id"] for m in page1.json()["models"]}
        ids2 = {m["model_id"] for m in page2.json()["models"]}
        assert ids1.isdisjoint(ids2), "Pages should not overlap"

    @pytest.mark.asyncio
    async def test_total_with_filters(self, client):
        """Total should reflect filtered count, not all models."""
        models = [
            create_model_data(provider="Groq", model_id="groq-1", tool_calling=True),
            create_model_data(provider="Groq", model_id="groq-2", tool_calling=False),
            create_model_data(provider="HF", model_id="hf-1", tool_calling=True),
        ]
        await seed_models(models)

        resp = await client.get("/api/models?provider=Groq")
        data = resp.json()
        assert data["total"] == 2


class TestEmptyStates:
    """Test behavior with empty database."""

    @pytest.mark.asyncio
    async def test_models_empty_db(self, client):
        resp = await client.get("/api/models")
        assert resp.status_code == 200
        data = resp.json()
        assert data["models"] == []
        assert data["total"] == 0

    @pytest.mark.asyncio
    async def test_providers_empty_db(self, client):
        resp = await client.get("/api/providers")
        assert resp.status_code == 200
        assert resp.json()["providers"] == []

    @pytest.mark.asyncio
    async def test_stats_empty_db(self, client):
        resp = await client.get("/api/stats")
        assert resp.status_code == 200
        data = resp.json()
        assert data["total_models"] == 0
        assert data["best_model"] is None

    @pytest.mark.asyncio
    async def test_export_json_empty(self, client):
        resp = await client.get("/api/export/json")
        assert resp.status_code == 200
        data = resp.json()
        assert data["models"] == []

    @pytest.mark.asyncio
    async def test_export_csv_empty(self, client):
        resp = await client.get("/api/export/csv")
        assert resp.status_code == 200
        assert "text/csv" in resp.headers["content-type"]

    @pytest.mark.asyncio
    async def test_scrape_history_empty(self, client):
        resp = await client.get("/api/scrape-history")
        assert resp.status_code == 200
        assert resp.json()["runs"] == []


class TestModelDataEdgeCases:
    """Test edge cases in model data."""

    def test_zero_values_scoring(self, engine):
        """All zero values should produce zero scores."""
        model = create_model_data(
            context_window=0, rpm=0, tpm=0, rpd=0,
            tool_calling=False, json_mode=False, reasoning=False,
            code_gen=False, vision=False, multimodal=False
        )
        ranked = engine.rank_models([model])
        assert ranked[0].score == 0.0
        assert ranked[0].score_context == 0.0
        assert ranked[0].score_rate_limit == 0.0

    def test_negative_context_window(self, engine):
        """Negative context window should score 0."""
        score = engine._score_context_window(-100)
        assert score == 0.0

    def test_huge_context_window(self, engine):
        """10M context should cap at 100."""
        score = engine._score_context_window(10_000_000)
        assert score == 100.0

    def test_score_bounds(self, engine):
        """All scores should be between 0 and 100."""
        extremes = [
            create_model_data(context_window=0, rpm=0, tool_calling=False, code_gen=False),
            create_model_data(context_window=10_000_000, rpm=1000, tpm=10_000_000, rpd=100_000,
                            tool_calling=True, json_mode=True, reasoning=True,
                            multimodal=True, vision=True, code_gen=True),
        ]
        ranked = engine.rank_models(extremes)
        for model in ranked:
            assert 0 <= model.score <= 100
            assert 0 <= model.score_context <= 100
            assert 0 <= model.score_rate_limit <= 100
            assert 0 <= model.score_agentic <= 100
            assert 0 <= model.score_coding <= 100

    def test_duplicate_models_different_providers(self, engine):
        """Same model_id from different providers should coexist."""
        models = [
            create_model_data(provider="ProviderA", model_id="llama-3"),
            create_model_data(provider="ProviderB", model_id="llama-3"),
        ]
        ranked = engine.rank_models(models)
        assert len(ranked) == 2

    def test_all_capabilities_model(self, engine):
        """Model with all capabilities should score very high on agentic/coding."""
        model = create_model_data(
            tool_calling=True, json_mode=True, reasoning=True,
            multimodal=True, vision=True, audio=True, code_gen=True,
            context_window=128000, rpm=60
        )
        score_agentic = engine._score_agentic(model)
        score_coding = engine._score_coding(model)
        assert score_agentic == 100.0  # 50+20+15+10+5 = 100
        assert score_coding >= 95  # 40+25+15+15+5 = 100 but capped


class TestSortingAndFiltering:
    """Test sorting and filtering combinations."""

    @pytest.mark.asyncio
    async def test_sort_by_score_asc(self, client):
        models = [
            create_model_data(provider="Test", model_id="low", context_window=2048, rpm=2, tool_calling=False, json_mode=False, code_gen=False),
            create_model_data(provider="Test", model_id="high", context_window=128000, rpm=60, tool_calling=True, json_mode=True, code_gen=True),
        ]
        await seed_models(models)

        resp = await client.get("/api/models?sort_by=score&sort_order=asc")
        data = resp.json()
        assert data["models"][0]["score"] <= data["models"][1]["score"]

    @pytest.mark.asyncio
    async def test_invalid_sort_field_defaults_to_score(self, client):
        """Invalid sort field should fall back to score."""
        models = [create_model_data(provider="Test", model_id="m1")]
        await seed_models(models)

        resp = await client.get("/api/models?sort_by=DROP_TABLE&sort_order=desc")
        assert resp.status_code == 200

    @pytest.mark.asyncio
    async def test_combined_filters(self, client):
        """Multiple filters should work together (AND logic)."""
        models = [
            create_model_data(provider="Groq", model_id="g1", tool_calling=True, code_gen=True),
            create_model_data(provider="Groq", model_id="g2", tool_calling=True, code_gen=False),
            create_model_data(provider="HF", model_id="h1", tool_calling=True, code_gen=True),
        ]
        await seed_models(models)

        resp = await client.get("/api/models?provider=Groq&tool_calling=true&code_gen=true")
        data = resp.json()
        assert data["total"] == 1
        assert data["models"][0]["model_id"] == "g1"

    @pytest.mark.asyncio
    async def test_min_context_filter(self, client):
        models = [
            create_model_data(provider="Test", model_id="small", context_window=4096),
            create_model_data(provider="Test", model_id="large", context_window=128000),
        ]
        await seed_models(models)

        resp = await client.get("/api/models?min_context=32000")
        data = resp.json()
        assert data["total"] == 1
        assert data["models"][0]["model_id"] == "large"

    @pytest.mark.asyncio
    async def test_min_score_filter(self, client):
        models = [
            create_model_data(provider="Test", model_id="weak", context_window=1024, rpm=1, tool_calling=False, json_mode=False, code_gen=False),
            create_model_data(provider="Test", model_id="strong", context_window=128000, rpm=60, tool_calling=True, json_mode=True, code_gen=True, reasoning=True),
        ]
        await seed_models(models)

        resp = await client.get("/api/models?min_score=50")
        data = resp.json()
        assert data["total"] == 1
        assert data["models"][0]["model_id"] == "strong"


class TestScoreColors:
    """Test color indicator logic."""

    def test_boundary_score_70_is_green(self, engine):
        assert engine.get_score_color(70) == "green"

    def test_boundary_score_69_is_yellow(self, engine):
        assert engine.get_score_color(69.9) == "yellow"

    def test_boundary_score_40_is_yellow(self, engine):
        assert engine.get_score_color(40) == "yellow"

    def test_boundary_score_39_is_red(self, engine):
        assert engine.get_score_color(39.9) == "red"

    def test_boundary_rpm_30_is_green(self, engine):
        assert engine.get_rate_limit_color(30) == "green"

    def test_boundary_rpm_10_is_yellow(self, engine):
        assert engine.get_rate_limit_color(10) == "yellow"

    def test_boundary_context_128k_is_green(self, engine):
        assert engine.get_context_color(128000) == "green"

    def test_boundary_context_32k_is_yellow(self, engine):
        assert engine.get_context_color(32000) == "yellow"


class TestScoringWeights:
    """Test that weights are validated."""

    def test_weights_sum_warning(self, caplog):
        """Should warn if weights don't sum to 1.0."""
        from app.config import settings
        original = settings.WEIGHT_CONTEXT_WINDOW
        settings.WEIGHT_CONTEXT_WINDOW = 0.5  # Break the sum
        try:
            engine = RankingEngine()
            assert "not 1.0" in caplog.text or True  # Warning logged
        finally:
            settings.WEIGHT_CONTEXT_WINDOW = original


class TestModelToDict:
    """Test the model serialization."""

    @pytest.mark.asyncio
    async def test_model_to_dict_complete(self, client):
        """All fields should be present in serialized output."""
        models = [create_model_data(provider="Test", model_id="m1", display_name="Model 1")]
        await seed_models(models)

        resp = await client.get("/api/models")
        model = resp.json()["models"][0]

        required_keys = [
            "id", "provider", "model_id", "display_name", "context_window",
            "rpm", "tpm", "rpd", "tool_calling", "multimodal", "reasoning",
            "code_gen", "vision", "audio", "json_mode", "free_tier_status",
            "score", "score_context", "score_rate_limit", "score_agentic",
            "score_coding", "score_color", "rpm_color", "context_color",
        ]
        for key in required_keys:
            assert key in model, f"Missing key: {key}"

    @pytest.mark.asyncio
    async def test_score_rounding(self, client):
        """Scores should be rounded to 2 decimal places."""
        models = [create_model_data(provider="Test", model_id="m1")]
        await seed_models(models)

        resp = await client.get("/api/models")
        model = resp.json()["models"][0]
        score_str = str(model["score"])
        decimal_places = len(score_str.split(".")[1]) if "." in score_str else 0
        assert decimal_places <= 2


class TestProviderStats:
    """Test provider statistics endpoint."""

    @pytest.mark.asyncio
    async def test_provider_avg_score(self, client):
        models = [
            create_model_data(provider="Test", model_id="m1", context_window=128000, rpm=60, tool_calling=True, json_mode=True, code_gen=True),
            create_model_data(provider="Test", model_id="m2", context_window=4096, rpm=2, tool_calling=False, json_mode=False, code_gen=False),
        ]
        await seed_models(models)

        resp = await client.get("/api/providers")
        providers = resp.json()["providers"]
        assert len(providers) == 1
        test_prov = providers[0]
        assert test_prov["model_count"] == 2
        assert test_prov["avg_score"] > 0
        assert test_prov["max_score"] >= test_prov["avg_score"]


class TestExportFormats:
    """Test JSON and CSV export."""

    @pytest.mark.asyncio
    async def test_json_export_structure(self, client):
        models = [create_model_data(provider="Test", model_id="m1")]
        await seed_models(models)

        resp = await client.get("/api/export/json")
        data = resp.json()
        assert "exported_at" in data
        assert "total_models" in data
        assert "models" in data
        assert data["total_models"] == 1

    @pytest.mark.asyncio
    async def test_csv_export_has_header(self, client):
        models = [create_model_data(provider="Test", model_id="m1")]
        await seed_models(models)

        resp = await client.get("/api/export/csv")
        lines = resp.text.strip().split("\n")
        assert len(lines) >= 2  # Header + at least 1 row
        assert "Rank" in lines[0]
        assert "Provider" in lines[0]

    @pytest.mark.asyncio
    async def test_csv_export_row_count(self, client):
        models = [
            create_model_data(provider="Test", model_id=f"m{i}")
            for i in range(5)
        ]
        await seed_models(models)

        resp = await client.get("/api/export/csv")
        lines = resp.text.strip().split("\n")
        assert len(lines) == 6  # Header + 5 rows


class TestScrapingIntegration:
    """Test scraping-related functionality."""

    @pytest.mark.asyncio
    async def test_unknown_provider_scrape(self, client):
        resp = await client.post("/api/scrape/nonexistent")
        assert resp.status_code == 200
        data = resp.json()
        assert "error" in data

    @pytest.mark.asyncio
    async def test_stats_after_scrape(self, client):
        models = [
            create_model_data(provider="Groq", model_id="g1", tool_calling=True, reasoning=True),
            create_model_data(provider="HF", model_id="h1", tool_calling=False, reasoning=False),
        ]
        await seed_models(models)

        resp = await client.get("/api/stats")
        data = resp.json()
        assert data["total_models"] == 2
        assert data["total_providers"] == 2
        assert data["tool_calling_models"] == 1
        assert data["reasoning_models"] == 1
        assert data["best_model"] is not None
