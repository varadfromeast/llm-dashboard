"""Together AI free tier scraper."""
import logging
from typing import List

from app.scrapers.base import BaseScraper, ModelData

logger = logging.getLogger(__name__)

TOGETHER_MODELS = [
    {
        "id": "meta-llama/Llama-3.3-70B-Instruct-Turbo-Free",
        "name": "Llama 3.3 70B Instruct Turbo (Free)",
        "context": 131072,
        "rpm": 6,
        "tpm": 60000,
        "rpd": 100,
        "tool_calling": True,
        "code_gen": True,
    },
    {
        "id": "meta-llama/Llama-3.1-8B-Instruct-Turbo-Free",
        "name": "Llama 3.1 8B Instruct Turbo (Free)",
        "context": 131072,
        "rpm": 6,
        "tpm": 60000,
        "rpd": 100,
        "tool_calling": True,
    },
    {
        "id": "meta-llama/Llama-3.2-3B-Instruct-Turbo-Free",
        "name": "Llama 3.2 3B Instruct Turbo (Free)",
        "context": 131072,
        "rpm": 6,
        "tpm": 60000,
        "rpd": 100,
        "tool_calling": False,
    },
    {
        "id": "meta-llama/Meta-Llama-3-8B-Instruct-Turbo-Free",
        "name": "Llama 3 8B Instruct Turbo (Free)",
        "context": 8192,
        "rpm": 6,
        "tpm": 60000,
        "rpd": 100,
        "tool_calling": True,
    },
    {
        "id": "mistralai/Mixtral-8x7B-Instruct-v0.1-Free",
        "name": "Mixtral 8x7B Instruct (Free)",
        "context": 32768,
        "rpm": 6,
        "tpm": 60000,
        "rpd": 100,
        "tool_calling": True,
        "code_gen": True,
    },
]


class TogetherScraper(BaseScraper):
    PROVIDER_NAME = "Together AI"
    
    async def scrape(self) -> List[ModelData]:
        """Get free models from Together AI."""
        models = []
        
        try:
            for info in TOGETHER_MODELS:
                model_id = info["id"]
                caps = self._detect_capabilities(model_id)
                
                models.append(ModelData(
                    provider=self.PROVIDER_NAME,
                    model_id=model_id,
                    display_name=info["name"],
                    endpoint="https://api.together.xyz/v1/chat/completions",
                    context_window=info["context"],
                    max_output_tokens=4096,
                    rpm=info.get("rpm", 6),
                    tpm=info.get("tpm", 60000),
                    rpd=info.get("rpd", 100),
                    tool_calling=info.get("tool_calling", caps["tool_calling"]),
                    multimodal=caps["multimodal"],
                    reasoning=caps["reasoning"],
                    code_gen=info.get("code_gen", caps["code_gen"]),
                    vision=caps["vision"],
                    audio=caps["audio"],
                    json_mode=True,
                    model_url=f"https://api.together.xyz/playground/chat/{model_id}",
                    free_tier_status="free_tier",
                    free_tier_conditions="Free tier models with rate limits, requires API key",
                ))
            
            logger.info(f"Together AI: Found {len(models)} free models")
            
        except Exception as e:
            logger.error(f"Together AI scrape error: {e}")
        
        return models
