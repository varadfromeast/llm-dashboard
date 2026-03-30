"""Cerebras free tier scraper."""
import logging
from typing import List

from app.scrapers.base import BaseScraper, ModelData

logger = logging.getLogger(__name__)

CEREBRAS_MODELS = [
    {
        "id": "llama3.3-70b",
        "name": "Llama 3.3 70B (Cerebras)",
        "context": 8192,
        "rpm": 30,
        "tpm": 64000,
        "rpd": 14400,
        "tool_calling": True,
        "code_gen": True,
    },
    {
        "id": "llama3.1-8b",
        "name": "Llama 3.1 8B (Cerebras)",
        "context": 8192,
        "rpm": 30,
        "tpm": 64000,
        "rpd": 14400,
        "tool_calling": True,
    },
    {
        "id": "qwen-3-32b",
        "name": "Qwen 3 32B (Cerebras)",
        "context": 131072,
        "rpm": 30,
        "tpm": 64000,
        "rpd": 14400,
        "tool_calling": True,
        "code_gen": True,
        "reasoning": True,
    },
]


class CerebrasScraper(BaseScraper):
    PROVIDER_NAME = "Cerebras"
    
    async def scrape(self) -> List[ModelData]:
        """Get free models from Cerebras."""
        models = []
        
        try:
            for info in CEREBRAS_MODELS:
                model_id = info["id"]
                caps = self._detect_capabilities(model_id)
                
                models.append(ModelData(
                    provider=self.PROVIDER_NAME,
                    model_id=model_id,
                    display_name=info["name"],
                    endpoint="https://api.cerebras.ai/v1/chat/completions",
                    context_window=info["context"],
                    max_output_tokens=4096,
                    rpm=info.get("rpm", 30),
                    tpm=info.get("tpm", 64000),
                    rpd=info.get("rpd", 14400),
                    tool_calling=info.get("tool_calling", caps["tool_calling"]),
                    multimodal=caps["multimodal"],
                    reasoning=info.get("reasoning", caps["reasoning"]),
                    code_gen=info.get("code_gen", caps["code_gen"]),
                    vision=caps["vision"],
                    audio=caps["audio"],
                    json_mode=True,
                    model_url="https://inference.cerebras.ai/",
                    free_tier_status="free_tier",
                    free_tier_conditions="Free tier with rate limits, requires API key",
                ))
            
            logger.info(f"Cerebras: Found {len(models)} free models")
            
        except Exception as e:
            logger.error(f"Cerebras scrape error: {e}")
        
        return models
