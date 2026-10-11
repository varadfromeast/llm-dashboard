"""Ranking engine for scoring free LLM models."""
import logging
import math
from typing import List
from app.scrapers.base import ModelData
from app.config import settings

logger = logging.getLogger(__name__)


class RankingEngine:
    """Scores and ranks models based on multiple weighted criteria."""
    
    def __init__(self):
        self.weight_context = settings.WEIGHT_CONTEXT_WINDOW
        self.weight_rate_limit = settings.WEIGHT_RATE_LIMIT
        self.weight_agentic = settings.WEIGHT_AGENTIC
        self.weight_coding = settings.WEIGHT_CODING
        
        # Validate weights sum to 1.0
        total = self.weight_context + self.weight_rate_limit + self.weight_agentic + self.weight_coding
        if abs(total - 1.0) > 0.01:
            logger.warning(f"Scoring weights sum to {total}, not 1.0. Scores may be misleading.")
    
    def rank_models(self, models: List[ModelData]) -> List[ModelData]:
        """Score and sort models by composite score."""
        for model in models:
            model.score_context = self._score_context_window(model.context_window)
            model.score_rate_limit = self._score_rate_limits(model.rpm, model.tpm, model.rpd)
            model.score_agentic = self._score_agentic(model)
            model.score_coding = self._score_coding(model)
            
            model.score = (
                model.score_context * self.weight_context +
                model.score_rate_limit * self.weight_rate_limit +
                model.score_agentic * self.weight_agentic +
                model.score_coding * self.weight_coding
            )
        
        # Sort by score descending
        models.sort(key=lambda m: m.score, reverse=True)
        
        logger.info(f"Ranked {len(models)} models. Top: {models[0].display_name if models else 'N/A'}")
        return models
    
    def _score_context_window(self, context_window: int) -> float:
        """Score context window using logarithmic scale (0-100).
        
        Scale:
        - 1M+ tokens = 100
        - 512K = ~92
        - 128K = ~82
        - 32K = ~70
        - 8K = ~60
        - <2K = low scores
        """
        if context_window <= 0:
            return 0.0
        
        # Log2 scale normalized to 0-100
        # 2^20 = 1,048,576 (1M)
        score = (math.log2(context_window) / 20.0) * 100
        return round(min(100.0, max(0.0, score)), 10)
    
    def _score_rate_limits(self, rpm: int, tpm: int, rpd: int) -> float:
        """Score rate limits (0-100). Higher limits = better score.
        
        RPM is the most important factor, then TPM, then RPD.
        """
        if rpm <= 0 and tpm <= 0 and rpd <= 0:
            return 0.0
        
        # Normalize RPM (0-120 → 0-50 points)
        rpm_score = min(50.0, (rpm / 120.0) * 50) if rpm > 0 else 0
        
        # Normalize TPM (0-1M → 0-30 points)
        tpm_score = min(30.0, (tpm / 1000000.0) * 30) if tpm > 0 else 0  # 0 if unknown
        
        # Normalize RPD (0-15K → 0-20 points)
        rpd_score = min(20.0, (rpd / 15000.0) * 20) if rpd > 0 else 0  # 0 if unknown
        
        return min(100.0, rpm_score + tpm_score + rpd_score)
    
    def _score_agentic(self, model: ModelData) -> float:
        """Score agentic capabilities (0-100).
        
        Tool calling is king for agents, then JSON mode, then other capabilities.
        """
        score = 0.0
        
        # Tool calling is essential for agents (0-50 points)
        if model.tool_calling:
            score += 50.0
        
        # JSON mode for structured outputs (0-20 points)
        if model.json_mode:
            score += 20.0
        
        # Reasoning capability (0-15 points)
        if model.reasoning:
            score += 15.0
        
        # Multimodal (0-10 points)
        if model.multimodal:
            score += 10.0
        
        # Vision (0-5 points)
        if model.vision:
            score += 5.0
        
        return min(100.0, score)
    
    def _score_coding(self, model: ModelData) -> float:
        """Score coding capabilities (0-100)."""
        score = 0.0
        
        # Code generation (0-40 points)
        if model.code_gen:
            score += 40.0
        
        # Tool calling helps with coding agents (0-25 points)
        if model.tool_calling:
            score += 25.0
        
        # JSON mode for structured code output (0-15 points)
        if model.json_mode:
            score += 15.0
        
        # Reasoning for complex code (0-15 points)
        if model.reasoning:
            score += 15.0
        
        # Large context helps with codebases (0-5 points based on context)
        if model.context_window >= 128000:
            score += 5.0
        elif model.context_window >= 32000:
            score += 3.0
        
        return min(100.0, score)
    
    def get_score_color(self, score: float) -> str:
        """Get color indicator for a score."""
        if score >= 70:
            return "green"
        elif score >= 40:
            return "yellow"
        else:
            return "red"
    
    def get_rate_limit_color(self, rpm: int) -> str:
        """Get color indicator for rate limits."""
        if rpm >= 30:
            return "green"
        elif rpm >= 10:
            return "yellow"
        else:
            return "red"
    
    def get_context_color(self, context: int) -> str:
        """Get color indicator for context window."""
        if context >= 128000:
            return "green"
        elif context >= 32000:
            return "yellow"
        else:
            return "red"
