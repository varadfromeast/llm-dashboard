"""Mistral La Plateforme scraper for free/open models."""
import logging
from typing import List

from app.scrapers.base import BaseScraper, ModelData

logger = logging.getLogger(__name__)

# Mistral offers free access to their "open" prefixed models
# Free tier: 1 RPS (60 RPM), 500K tokens/min
# The "open-" models are available for free on La Plateforme
MISTRAL_FREE_MODELS = [
    {
        "id": "open-mistral-7b",
        "name": "Mistral 7B (Open)",
        "context": 32768,
        "max_output": 8192,
        "tool_calling": False,
    },
    {
        "id": "open-mixtral-8x7b",
        "name": "Mixtral 8x7B (Open)",
        "context": 32768,
        "max_output": 8192,
        "tool_calling": True,
    },
    {
        "id": "open-mixtral-8x22b",
        "name": "Mixtral 8x22B (Open)",
        "context": 65536,
        "max_output": 8192,
        "tool_calling": True,
    },
    {
        "id": "open-mistral-nemo",
        "name": "Mistral Nemo (Open)",
        "context": 131072,
        "max_output": 4096,
        "tool_calling": True,
        "code_gen": True,
    },
    {
        "id": "open-codestral-mamba",
        "name": "Codestral Mamba (Open)",
        "context": 256000,
        "max_output": 8192,
        "tool_calling": False,
        "code_gen": True,
    },
    {
        "id": "open-mistral-7b-v2",
        "name": "Mistral 7B v0.2 (Open)",
        "context": 32768,
        "max_output": 8192,
        "tool_calling": False,
    },
    {
        "id": "mistral-tiny",
        "name": "Mistral Tiny",
        "context": 32768,
        "max_output": 4096,
        "tool_calling": False,
    },
    {
        "id": "mistral-small-latest",
        "name": "Mistral Small",
        "context": 32768,
        "max_output": 4096,
        "tool_calling": True,
    },
]


class MistralScraper(BaseScraper):
    PROVIDER_NAME = "Mistral"
    
    async def scrape(self) -> List[ModelData]:
        """Scrape free models from Mistral La Plateforme."""
        models = []
        
        try:
            for info in MISTRAL_FREE_MODELS:
                model_id = info["id"]
                caps = self._detect_capabilities(model_id)
                
                models.append(ModelData(
                    provider=self.PROVIDER_NAME,
                    model_id=model_id,
                    display_name=info["name"],
                    endpoint="https://api.mistral.ai/v1/chat/completions",
                    context_window=info["context"],
                    max_output_tokens=info["max_output"],
                    rpm=60,
                    tpm=500000,
                    rpd=0,
                    tool_calling=info.get("tool_calling", caps["tool_calling"]),
                    multimodal=caps["multimodal"],
                    reasoning=info.get("reasoning", caps["reasoning"]),
                    code_gen=info.get("code_gen", caps["code_gen"]),
                    vision=info.get("vision", caps["vision"]),
                    audio=caps["audio"],
                    json_mode=True,
                    free_tier_status="free_tier",
                    free_tier_conditions="Free tier with 1 RPS (60 RPM), 500K tokens/min, requires API key",
                    model_url=f"https://docs.mistral.ai/getting-started/models/",
                ))
            
            logger.info(f"Mistral: Found {len(models)} free models")
            
        except Exception as e:
            logger.error(f"Mistral scrape error: {e}")
        
        return models
