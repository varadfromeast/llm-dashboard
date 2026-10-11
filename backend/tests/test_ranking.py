"""Tests for the ranking engine."""
import pytest
from app.services.ranking import RankingEngine
from app.scrapers.base import ModelData


@pytest.fixture
def engine():
    return RankingEngine()


def create_model(**kwargs):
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


class TestContextWindowScoring:
    def test_large_context_scores_high(self, engine):
        model = create_model(context_window=1048576)  # 1M
        score = engine._score_context_window(model.context_window)
        assert score >= 95

    def test_small_context_scores_low(self, engine):
        model = create_model(context_window=2048)
        score = engine._score_context_window(model.context_window)
        assert score < 56  # 2048 = 2^11 → 11/20*100 = 55, allow FP tolerance

    def test_zero_context(self, engine):
        score = engine._score_context_window(0)
        assert score == 0.0

    def test_128k_context(self, engine):
        score = engine._score_context_window(128000)
        assert 75 < score < 90


class TestRateLimitScoring:
    def test_high_rpm_scores_well(self, engine):
        score = engine._score_rate_limits(rpm=120, tpm=1000000, rpd=15000)
        assert score >= 90

    def test_low_rpm_scores_poorly(self, engine):
        score = engine._score_rate_limits(rpm=2, tpm=0, rpd=0)
        assert score < 20

    def test_all_zeros(self, engine):
        score = engine._score_rate_limits(rpm=0, tpm=0, rpd=0)
        assert score == 0.0


class TestAgenticScoring:
    def test_tool_calling_boosts_score(self, engine):
        model_with = create_model(tool_calling=True)
        model_without = create_model(tool_calling=False)
        
        score_with = engine._score_agentic(model_with)
        score_without = engine._score_agentic(model_without)
        
        assert score_with > score_without
        assert score_with - score_without == 50  # Tool calling adds 50pts

    def test_reasoning_adds_points(self, engine):
        model_with = create_model(reasoning=True, tool_calling=False)
        model_without = create_model(reasoning=False, tool_calling=False)
        
        score_with = engine._score_agentic(model_with)
        score_without = engine._score_agentic(model_without)
        
        assert score_with > score_without


class TestCodingScoring:
    def test_code_gen_model_scores_well(self, engine):
        model = create_model(code_gen=True, tool_calling=True, json_mode=True, reasoning=True)
        score = engine._score_coding(model)
        assert score >= 85

    def test_no_coding_capability(self, engine):
        model = create_model(code_gen=False, tool_calling=False, json_mode=False, reasoning=False)
        score = engine._score_coding(model)
        assert score < 20


class TestRanking:
    def test_models_are_sorted_by_score(self, engine):
        models = [
            create_model(model_id="weak", context_window=4096, rpm=2, code_gen=False, tool_calling=False, json_mode=False),
            create_model(model_id="strong", context_window=128000, rpm=60, code_gen=True, tool_calling=True, json_mode=True, reasoning=True),
        ]
        
        ranked = engine.rank_models(models)
        assert ranked[0].model_id == "strong"
        assert ranked[0].score > ranked[1].score

    def test_score_components_are_set(self, engine):
        model = create_model()
        ranked = engine.rank_models([model])
        
        assert ranked[0].score_context > 0
        assert ranked[0].score_rate_limit > 0
        assert ranked[0].score_agentic > 0
        assert ranked[0].score_coding > 0


class TestColorIndicators:
    def test_green_score(self, engine):
        assert engine.get_score_color(80) == "green"

    def test_yellow_score(self, engine):
        assert engine.get_score_color(50) == "yellow"

    def test_red_score(self, engine):
        assert engine.get_score_color(20) == "red"

    def test_green_rpm(self, engine):
        assert engine.get_rate_limit_color(60) == "green"

    def test_yellow_rpm(self, engine):
        assert engine.get_rate_limit_color(15) == "yellow"

    def test_red_rpm(self, engine):
        assert engine.get_rate_limit_color(2) == "red"

    def test_green_context(self, engine):
        assert engine.get_context_color(200000) == "green"

    def test_yellow_context(self, engine):
        assert engine.get_context_color(64000) == "yellow"

    def test_red_context(self, engine):
        assert engine.get_context_color(4096) == "red"
