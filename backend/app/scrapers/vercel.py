"""Vercel AI Gateway scraper for free tier models."""
import logging
from typing import List

from app.scrapers.base import BaseScraper, ModelData

logger = logging.getLogger(__name__)

# Vercel AI Gateway provides a unified API to access hundreds of models
# Free tier: $5/month credits (limited-time promotional credits)
# All models are accessible through the gateway
# The API endpoint returns model list: https://ai-gateway.vercel.sh/v1/models
VERCEL_FREE_MODELS = [
    {
        "id": "google/gemini-2.0-flash",
        "name": "Gemini 2.0 Flash",
        "context": 1048576,
        "max_output": 8192,
        "tool_calling": True,
        "vision": True,
        "multimodal": True,
    },
    {
        "id": "google/gemini-2.5-flash",
        "name": "Gemini 2.5 Flash",
        "context": 1048576,
        "max_output": 65536,
        "tool_calling": True,
        "vision": True,
        "multimodal": True,
        "reasoning": True,
    },
    {
        "id": "google/gemma-3-27b-it",
        "name": "Gemma 3 27B IT",
        "context": 131072,
        "max_output": 8192,
        "tool_calling": True,
    },
    {
        "id": "openai/gpt-4.1-nano",
        "name": "GPT-4.1 Nano",
        "context": 1047576,
        "max_output": 32768,
        "tool_calling": True,
    },
    {
        "id": "anthropic/claude-3.5-haiku",
        "name": "Claude 3.5 Haiku",
        "context": 200000,
        "max_output": 8192,
        "tool_calling": True,
    },
    {
        "id": "meta/llama-3.3-70b",
        "name": "Llama 3.3 70B",
        "context": 131072,
        "max_output": 4096,
        "tool_calling": True,
    },
    {
        "id": "meta/llama-4-maverick",
        "name": "Llama 4 Maverick",
        "context": 131072,
        "max_output": 8192,
        "tool_calling": True,
    },
    {
        "id": "xai/grok-4.1-fast-non-reasoning",
        "name": "Grok 4.1 Fast (Non-Reasoning)",
        "context": 131072,
        "max_output": 16384,
        "tool_calling": True,
    },
]


class VercelScraper(BaseScraper):
    PROVIDER_NAME = "Vercel AI Gateway"
    
    async def scrape(self) -> List[ModelData]:
        """Scrape models from Vercel AI Gateway (using free credits)."""
        models = []
        
        try:
            for info in VERCEL_FREE_MODELS:
                model_id = info["id"]
                caps = self._detect_capabilities(model_id)
                
                models.append(ModelData(
                    provider=self.PROVIDER_NAME,
                    model_id=model_id,
                    display_name=info["name"],
                    endpoint="https://ai-gateway.vercel.sh/v1/chat/completions",
                    context_window=info["context"],
                    max_output_tokens=info["max_output"],
                    rpm=0,
                    tpm=0,
                    rpd=0,
                    tool_calling=info.get("tool_calling", caps["tool_calling"]),
                    multimodal=info.get("multimodal", caps["multimodal"]),
                    reasoning=info.get("reasoning", caps["reasoning"]),
                    code_gen=info.get("code_gen", caps["code_gen"]),
                    vision=info.get("vision", caps["vision"]),
                    audio=caps["audio"],
                    json_mode=True,
                    free_tier_status="free_tier",
                    free_tier_conditions="Free tier: $5/month credits, unified API access to multiple providers, requires Vercel account",
                    model_url="https://vercel.com/ai-gateway/models",
                ))
            
            logger.info(f"Vercel AI Gateway: Found {len(models)} models")
            
        except Exception as e:
            logger.error(f"Vercel scrape error: {e}")
        
        return models
