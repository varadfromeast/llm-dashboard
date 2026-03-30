"""Fireworks AI free tier scraper."""
import logging
from typing import List

from app.scrapers.base import BaseScraper, ModelData

logger = logging.getLogger(__name__)

FIREWORKS_MODELS = [
    {
        "id": "accounts/fireworks/models/llama-v3p3-70b-instruct",
        "name": "Llama 3.3 70B Instruct (Fireworks)",
        "context": 131072,
        "rpm": 60,
        "tpm": 200000,
        "rpd": 1000,
        "tool_calling": True,
        "code_gen": True,
    },
    {
        "id": "accounts/fireworks/models/llama-v3p1-8b-instruct",
        "name": "Llama 3.1 8B Instruct (Fireworks)",
        "context": 131072,
        "rpm": 60,
        "tpm": 200000,
        "rpd": 1000,
        "tool_calling": True,
    },
    {
        "id": "accounts/fireworks/models/qwen2p5-72b-instruct",
        "name": "Qwen 2.5 72B Instruct (Fireworks)",
        "context": 131072,
        "rpm": 60,
        "tpm": 200000,
        "rpd": 1000,
        "tool_calling": True,
        "code_gen": True,
    },
    {
        "id": "accounts/fireworks/models/deepseek-v3",
        "name": "DeepSeek V3 (Fireworks)",
        "context": 128000,
        "rpm": 60,
        "tpm": 200000,
        "rpd": 1000,
        "tool_calling": True,
        "code_gen": True,
    },
    {
        "id": "accounts/fireworks/models/deepseek-r1",
        "name": "DeepSeek R1 (Fireworks)",
        "context": 128000,
        "rpm": 10,
        "tpm": 50000,
        "rpd": 200,
        "tool_calling": False,
        "reasoning": True,
        "code_gen": True,
    },
    {
        "id": "accounts/fireworks/models/deepseek-r1-basic",
        "name": "DeepSeek R1 Basic (Fireworks)",
        "context": 64000,
        "rpm": 60,
        "tpm": 200000,
        "rpd": 1000,
        "tool_calling": False,
        "reasoning": True,
        "code_gen": True,
    },
    {
        "id": "accounts/fireworks/models/mixtral-8x7b-instruct",
        "name": "Mixtral 8x7B Instruct (Fireworks)",
        "context": 32768,
        "rpm": 60,
        "tpm": 200000,
        "rpd": 1000,
        "tool_calling": True,
        "code_gen": True,
    },
    {
        "id": "accounts/fireworks/models/mixtral-8x22b-instruct",
        "name": "Mixtral 8x22B Instruct (Fireworks)",
        "context": 65536,
        "rpm": 60,
        "tpm": 200000,
        "rpd": 1000,
        "tool_calling": True,
        "code_gen": True,
    },
    {
        "id": "accounts/fireworks/models/qwen2p5-coder-32b-instruct",
        "name": "Qwen 2.5 Coder 32B (Fireworks)",
        "context": 131072,
        "rpm": 60,
        "tpm": 200000,
        "rpd": 1000,
        "tool_calling": True,
        "code_gen": True,
    },
    {
        "id": "accounts/fireworks/models/firefunction-v2",
        "name": "Firefunction V2",
        "context": 8192,
        "rpm": 60,
        "tpm": 200000,
        "rpd": 1000,
        "tool_calling": True,
        "code_gen": True,
    },
    {
        "id": "accounts/fireworks/models/phi-3-vision-128k-instruct",
        "name": "Phi 3 Vision 128K (Fireworks)",
        "context": 131072,
        "rpm": 60,
        "tpm": 200000,
        "rpd": 1000,
        "tool_calling": False,
        "vision": True,
        "multimodal": True,
        "code_gen": True,
    },
]


class FireworksScraper(BaseScraper):
    PROVIDER_NAME = "Fireworks AI"
    
    async def scrape(self) -> List[ModelData]:
        """Get free models from Fireworks AI."""
        models = []
        
        try:
            for info in FIREWORKS_MODELS:
                model_id = info["id"]
                caps = self._detect_capabilities(model_id)
                
                models.append(ModelData(
                    provider=self.PROVIDER_NAME,
                    model_id=model_id,
                    display_name=info["name"],
                    endpoint="https://api.fireworks.ai/inference/v1/chat/completions",
                    context_window=info["context"],
                    max_output_tokens=4096,
                    rpm=info.get("rpm", 60),
                    tpm=info.get("tpm", 200000),
                    rpd=info.get("rpd", 1000),
                    tool_calling=info.get("tool_calling", caps["tool_calling"]),
                    multimodal=info.get("multimodal", caps["multimodal"]),
                    reasoning=info.get("reasoning", caps["reasoning"]),
                    code_gen=info.get("code_gen", caps["code_gen"]),
                    vision=info.get("vision", caps["vision"]),
                    audio=caps["audio"],
                    json_mode=True,
                    model_url=f"https://fireworks.ai/models/{model_id}",
                    free_tier_status="free_tier",
                    free_tier_conditions="Free credits on signup, ongoing free tier with rate limits",
                ))
            
            logger.info(f"Fireworks AI: Found {len(models)} free models")
            
        except Exception as e:
            logger.error(f"Fireworks AI scrape error: {e}")
        
        return models
