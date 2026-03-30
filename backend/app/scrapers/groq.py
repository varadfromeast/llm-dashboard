"""Groq free models scraper."""
import logging
from typing import List

from app.scrapers.base import BaseScraper, ModelData

logger = logging.getLogger(__name__)

# Groq provides free access with rate limits
GROQ_FREE_MODELS = [
    {
        "id": "llama-3.3-70b-versatile",
        "name": "Llama 3.3 70B Versatile",
        "context": 131072,
        "rpm": 30,
        "tpm": 100000,
        "rpd": 14400,
        "tool_calling": True,
    },
    {
        "id": "llama-3.1-8b-instant",
        "name": "Llama 3.1 8B Instant",
        "context": 131072,
        "rpm": 30,
        "tpm": 100000,
        "rpd": 14400,
        "tool_calling": True,
    },
    {
        "id": "llama3-70b-8192",
        "name": "Llama 3 70B",
        "context": 8192,
        "rpm": 30,
        "tpm": 100000,
        "rpd": 14400,
        "tool_calling": True,
    },
    {
        "id": "llama3-8b-8192",
        "name": "Llama 3 8B",
        "context": 8192,
        "rpm": 30,
        "tpm": 100000,
        "rpd": 14400,
        "tool_calling": True,
    },
    {
        "id": "mixtral-8x7b-32768",
        "name": "Mixtral 8x7B",
        "context": 32768,
        "rpm": 30,
        "tpm": 100000,
        "rpd": 14400,
        "tool_calling": True,
    },
    {
        "id": "gemma2-9b-it",
        "name": "Gemma 2 9B IT",
        "context": 8192,
        "rpm": 30,
        "tpm": 15000,
        "rpd": 14400,
        "tool_calling": False,
    },
    {
        "id": "gemma-7b-it",
        "name": "Gemma 7B IT",
        "context": 8192,
        "rpm": 30,
        "tpm": 15000,
        "rpd": 14400,
        "tool_calling": False,
    },
    {
        "id": "deepseek-r1-distill-llama-70b",
        "name": "DeepSeek R1 Distill Llama 70B",
        "context": 131072,
        "rpm": 30,
        "tpm": 6000,
        "rpd": 1000,
        "tool_calling": False,
        "reasoning": True,
    },
    {
        "id": "qwen-2.5-32b",
        "name": "Qwen 2.5 32B",
        "context": 131072,
        "rpm": 30,
        "tpm": 6000,
        "rpd": 1000,
        "tool_calling": True,
    },
    {
        "id": "qwen-2.5-coder-32b",
        "name": "Qwen 2.5 Coder 32B",
        "context": 131072,
        "rpm": 30,
        "tpm": 6000,
        "rpd": 1000,
        "tool_calling": True,
        "code_gen": True,
    },
    {
        "id": "llama-3.2-11b-vision-preview",
        "name": "Llama 3.2 11B Vision",
        "context": 131072,
        "rpm": 30,
        "tpm": 7000,
        "rpd": 14400,
        "tool_calling": True,
        "vision": True,
        "multimodal": True,
    },
    {
        "id": "llama-3.2-90b-vision-preview",
        "name": "Llama 3.2 90B Vision",
        "context": 131072,
        "rpm": 15,
        "tpm": 7000,
        "rpd": 7000,
        "tool_calling": True,
        "vision": True,
        "multimodal": True,
    },
    {
        "id": "llama-3.2-1b-preview",
        "name": "Llama 3.2 1B",
        "context": 131072,
        "rpm": 30,
        "tpm": 7000,
        "rpd": 14400,
        "tool_calling": False,
    },
    {
        "id": "llama-3.2-3b-preview",
        "name": "Llama 3.2 3B",
        "context": 131072,
        "rpm": 30,
        "tpm": 7000,
        "rpd": 14400,
        "tool_calling": False,
    },
    {
        "id": "llama-guard-3-8b",
        "name": "Llama Guard 3 8B",
        "context": 131072,
        "rpm": 30,
        "tpm": 15000,
        "rpd": 14400,
        "tool_calling": False,
    },
]


class GroqScraper(BaseScraper):
    PROVIDER_NAME = "Groq"
    
    async def scrape(self) -> List[ModelData]:
        """Scrape free models from Groq."""
        models = []
        
        try:
            # Use known models directly (API requires auth for listing)
            # If GROQ_API_KEY is set, we could try the API, but for scraping
            # the free tier info, our curated list is more reliable
            
            # Fall back to known models
            if not models:
                for model_info in GROQ_FREE_MODELS:
                    models.append(self._create_model(model_info))
            
            logger.info(f"Groq: Found {len(models)} free models")
            
        except Exception as e:
            logger.error(f"Groq scrape error: {e}")
        
        return models
    
    def _create_model(self, info: dict) -> ModelData:
        model_id = info["id"]
        caps = self._detect_capabilities(model_id)
        
        return ModelData(
            provider=self.PROVIDER_NAME,
            model_id=model_id,
            display_name=info["name"],
            endpoint="https://api.groq.com/openai/v1/chat/completions",
            context_window=info["context"],
            max_output_tokens=info["context"] // 4,
            rpm=info.get("rpm", 30),
            tpm=info.get("tpm", 100000),
            rpd=info.get("rpd", 14400),
            tool_calling=info.get("tool_calling", caps["tool_calling"]),
            multimodal=caps["multimodal"] or info.get("multimodal", False),
            reasoning=info.get("reasoning", caps["reasoning"]),
            code_gen=info.get("code_gen", caps["code_gen"]) or "coder" in model_id.lower(),
            vision=info.get("vision", caps["vision"]),
            audio=caps["audio"],
            json_mode=True,
            free_tier_status="fully_free",
            free_tier_conditions="Free with rate limits, requires API key",
            model_url=f"https://groq.com/models",
        )
