"""Cloudflare Workers AI free models scraper."""
import logging
from typing import List

from app.scrapers.base import BaseScraper, ModelData

logger = logging.getLogger(__name__)

CLOUDFLARE_MODELS = [
    {
        "id": "@cf/meta/llama-3.3-70b-instruct-fp8-fast",
        "name": "Llama 3.3 70B Instruct (CF)",
        "context": 24000,
        "rpm": 120,
        "rpd": 10000,
        "tool_calling": True,
        "code_gen": True,
    },
    {
        "id": "@cf/meta/llama-3.1-8b-instruct-fp8",
        "name": "Llama 3.1 8B Instruct (CF)",
        "context": 24000,
        "rpm": 120,
        "rpd": 10000,
        "tool_calling": True,
    },
    {
        "id": "@cf/meta/llama-3.1-70b-instruct-fp8",
        "name": "Llama 3.1 70B Instruct (CF)",
        "context": 24000,
        "rpm": 60,
        "rpd": 5000,
        "tool_calling": True,
        "code_gen": True,
    },
    {
        "id": "@cf/mistral/mistral-7b-instruct-v0.2",
        "name": "Mistral 7B Instruct v0.2 (CF)",
        "context": 32768,
        "rpm": 120,
        "rpd": 10000,
        "tool_calling": True,
    },
    {
        "id": "@cf/qwen/qwen1.5-14b-chat-awq",
        "name": "Qwen 1.5 14B Chat (CF)",
        "context": 32768,
        "rpm": 120,
        "rpd": 10000,
        "tool_calling": True,
    },
    {
        "id": "@cf/deepseek-ai/deepseek-math-7b-instruct",
        "name": "DeepSeek Math 7B (CF)",
        "context": 4096,
        "rpm": 120,
        "rpd": 10000,
        "tool_calling": False,
        "reasoning": True,
    },
    {
        "id": "@hf/thebloke/deepseek-coder-6.7b-instruct-awq",
        "name": "DeepSeek Coder 6.7B (CF)",
        "context": 16384,
        "rpm": 120,
        "rpd": 10000,
        "tool_calling": False,
        "code_gen": True,
    },
    {
        "id": "@cf/microsoft/phi-2",
        "name": "Phi 2 (CF)",
        "context": 2048,
        "rpm": 120,
        "rpd": 10000,
        "tool_calling": False,
        "code_gen": True,
    },
    {
        "id": "@cf/google/gemma-7b-it-lora",
        "name": "Gemma 7B IT (CF)",
        "context": 8192,
        "rpm": 120,
        "rpd": 10000,
        "tool_calling": False,
        "code_gen": True,
    },
    {
        "id": "@cf/meta/llama-3.2-11b-vision-instruct",
        "name": "Llama 3.2 11B Vision (CF)",
        "context": 128000,
        "rpm": 120,
        "rpd": 10000,
        "tool_calling": True,
        "vision": True,
        "multimodal": True,
    },
    {
        "id": "@cf/openchat/openchat-3.5-0106",
        "name": "OpenChat 3.5 (CF)",
        "context": 8192,
        "rpm": 120,
        "rpd": 10000,
        "tool_calling": False,
    },
]


class CloudflareScraper(BaseScraper):
    PROVIDER_NAME = "Cloudflare Workers AI"
    
    async def scrape(self) -> List[ModelData]:
        """Get free models from Cloudflare Workers AI."""
        models = []
        
        try:
            for info in CLOUDFLARE_MODELS:
                model_id = info["id"]
                caps = self._detect_capabilities(model_id)
                
                models.append(ModelData(
                    provider=self.PROVIDER_NAME,
                    model_id=model_id,
                    display_name=info["name"],
                    endpoint=f"https://api.cloudflare.com/client/v4/accounts/ACCOUNT_ID/ai/run/{model_id}",
                    context_window=info["context"],
                    max_output_tokens=2048,
                    rpm=info.get("rpm", 120),
                    tpm=0,
                    rpd=info.get("rpd", 10000),
                    tool_calling=info.get("tool_calling", caps["tool_calling"]),
                    multimodal=info.get("multimodal", caps["multimodal"]),
                    reasoning=info.get("reasoning", caps["reasoning"]),
                    code_gen=info.get("code_gen", caps["code_gen"]),
                    vision=info.get("vision", caps["vision"]),
                    audio=False,
                    json_mode=True,
                    model_url="https://developers.cloudflare.com/workers-ai/",
                    free_tier_status="free_tier",
                    free_tier_conditions="10,000 requests/day free on Workers AI",
                ))
            
            logger.info(f"Cloudflare: Found {len(models)} free models")
            
        except Exception as e:
            logger.error(f"Cloudflare scrape error: {e}")
        
        return models
