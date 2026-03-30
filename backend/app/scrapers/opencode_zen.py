"""OpenCode Zen free models scraper."""
import logging
from typing import List

from app.scrapers.base import BaseScraper, ModelData

logger = logging.getLogger(__name__)

# OpenCode Zen offers free models (pay-per-request with $0 cost for select models)
# Free tier: 30 RPM, 60K tokens/min, 900 req/hour, 14400 req/day
# The free models are listed with $0 pricing on their docs
OPENCODE_ZEN_FREE_MODELS = [
    {
        "id": "big-pickle",
        "name": "Big Pickle",
        "context": 131072,
        "max_output": 4096,
        "tool_calling": True,
    },
    {
        "id": "mimo-v2-flash-free",
        "name": "MiMo V2 Flash Free",
        "context": 131072,
        "max_output": 4096,
        "tool_calling": False,
    },
    {
        "id": "nemotron-3-super-free",
        "name": "Nemotron 3 Super Free",
        "context": 131072,
        "max_output": 4096,
        "tool_calling": True,
    },
    {
        "id": "minimax-m2.5-free",
        "name": "MiniMax M2.5 Free",
        "context": 131072,
        "max_output": 4096,
        "tool_calling": True,
    },
]


class OpenCodeZenScraper(BaseScraper):
    PROVIDER_NAME = "OpenCode Zen"
    
    async def scrape(self) -> List[ModelData]:
        """Scrape free models from OpenCode Zen."""
        models = []
        
        try:
            for info in OPENCODE_ZEN_FREE_MODELS:
                model_id = info["id"]
                caps = self._detect_capabilities(model_id)
                
                models.append(ModelData(
                    provider=self.PROVIDER_NAME,
                    model_id=model_id,
                    display_name=info["name"],
                    endpoint="https://opencode.ai/zen/v1/chat/completions",
                    context_window=info["context"],
                    max_output_tokens=info["max_output"],
                    rpm=30,
                    tpm=60000,
                    rpd=14400,
                    tool_calling=info.get("tool_calling", caps["tool_calling"]),
                    multimodal=caps["multimodal"],
                    reasoning=caps["reasoning"],
                    code_gen=caps["code_gen"],
                    vision=caps["vision"],
                    audio=caps["audio"],
                    json_mode=True,
                    free_tier_status="free_tier",
                    free_tier_conditions="Free models: 30 RPM, 60K tokens/min, 900 req/hour, 14400 req/day, requires API key. Limited-time availability.",
                    model_url="https://opencode.ai/docs/zen",
                ))
            
            logger.info(f"OpenCode Zen: Found {len(models)} free models")
            
        except Exception as e:
            logger.error(f"OpenCode Zen scrape error: {e}")
        
        return models
