"""Cohere free tier models scraper."""
import logging
from typing import List

from app.scrapers.base import BaseScraper, ModelData

logger = logging.getLogger(__name__)

# Cohere offers free evaluation/trial keys with limited usage
# Free tier: 20 RPM, 1000 API calls per month
# All chat models are available on the free trial tier
COHERE_FREE_MODELS = [
    {
        "id": "command-a-03-2025",
        "name": "Command A",
        "context": 256000,
        "max_output": 8000,
        "tool_calling": True,
    },
    {
        "id": "command-r-plus-08-2024",
        "name": "Command R+",
        "context": 128000,
        "max_output": 4000,
        "tool_calling": True,
    },
    {
        "id": "command-r-08-2024",
        "name": "Command R",
        "context": 128000,
        "max_output": 4000,
        "tool_calling": True,
    },
    {
        "id": "command-r7b-12-2024",
        "name": "Command R7B",
        "context": 128000,
        "max_output": 4000,
        "tool_calling": True,
    },
]


class CohereScraper(BaseScraper):
    PROVIDER_NAME = "Cohere"
    
    async def scrape(self) -> List[ModelData]:
        """Scrape free models from Cohere."""
        models = []
        
        try:
            for info in COHERE_FREE_MODELS:
                model_id = info["id"]
                caps = self._detect_capabilities(model_id)
                
                models.append(ModelData(
                    provider=self.PROVIDER_NAME,
                    model_id=model_id,
                    display_name=info["name"],
                    endpoint="https://api.cohere.ai/v1/chat",
                    context_window=info["context"],
                    max_output_tokens=info["max_output"],
                    rpm=20,
                    tpm=0,
                    rpd=0,
                    tool_calling=info.get("tool_calling", caps["tool_calling"]),
                    multimodal=caps["multimodal"],
                    reasoning=caps["reasoning"],
                    code_gen=caps["code_gen"],
                    vision=caps["vision"],
                    audio=caps["audio"],
                    json_mode=True,
                    free_tier_status="free_tier",
                    free_tier_conditions="Free evaluation/trial keys: 20 RPM, 1000 API calls/month, requires API key",
                    model_url="https://cohere.com/models",
                ))
            
            logger.info(f"Cohere: Found {len(models)} free models")
            
        except Exception as e:
            logger.error(f"Cohere scrape error: {e}")
        
        return models
