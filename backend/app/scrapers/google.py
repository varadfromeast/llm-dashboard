"""Google AI Studio (Gemini) free models scraper."""
import logging
from typing import List

from app.scrapers.base import BaseScraper, ModelData

logger = logging.getLogger(__name__)

# Google AI Studio provides free access to Gemini models
GOOGLE_FREE_MODELS = [
    {
        "id": "gemini-2.0-flash",
        "name": "Gemini 2.0 Flash",
        "context": 1048576,
        "rpm": 15,
        "tpm": 1000000,
        "rpd": 1500,
        "tool_calling": True,
        "multimodal": True,
        "vision": True,
        "audio": True,
        "code_gen": True,
    },
    {
        "id": "gemini-2.0-flash-lite",
        "name": "Gemini 2.0 Flash Lite",
        "context": 1048576,
        "rpm": 30,
        "tpm": 1000000,
        "rpd": 1500,
        "tool_calling": True,
        "multimodal": True,
        "vision": True,
        "code_gen": True,
    },
    {
        "id": "gemini-1.5-flash",
        "name": "Gemini 1.5 Flash",
        "context": 1048576,
        "rpm": 15,
        "tpm": 1000000,
        "rpd": 1500,
        "tool_calling": True,
        "multimodal": True,
        "vision": True,
        "audio": True,
        "code_gen": True,
    },
    {
        "id": "gemini-1.5-flash-8b",
        "name": "Gemini 1.5 Flash 8B",
        "context": 1048576,
        "rpm": 15,
        "tpm": 1000000,
        "rpd": 1500,
        "tool_calling": True,
        "multimodal": True,
        "vision": True,
        "code_gen": True,
    },
    {
        "id": "gemini-1.5-pro",
        "name": "Gemini 1.5 Pro",
        "context": 2097152,
        "rpm": 2,
        "tpm": 32000,
        "rpd": 50,
        "tool_calling": True,
        "multimodal": True,
        "vision": True,
        "audio": True,
        "code_gen": True,
    },
    {
        "id": "gemini-2.0-flash-thinking-exp",
        "name": "Gemini 2.0 Flash Thinking",
        "context": 1048576,
        "rpm": 10,
        "tpm": 500000,
        "rpd": 1500,
        "tool_calling": False,
        "multimodal": True,
        "vision": True,
        "reasoning": True,
        "code_gen": True,
    },
    {
        "id": "gemma-3-27b-it",
        "name": "Gemma 3 27B IT",
        "context": 131072,
        "rpm": 30,
        "tpm": 15000,
        "rpd": 14400,
        "tool_calling": False,
        "vision": True,
        "multimodal": True,
        "code_gen": True,
    },
    {
        "id": "gemma-3-12b-it",
        "name": "Gemma 3 12B IT",
        "context": 131072,
        "rpm": 30,
        "tpm": 15000,
        "rpd": 14400,
        "tool_calling": False,
        "vision": True,
        "multimodal": True,
        "code_gen": True,
    },
    {
        "id": "gemma-3-4b-it",
        "name": "Gemma 3 4B IT",
        "context": 131072,
        "rpm": 30,
        "tpm": 15000,
        "rpd": 14400,
        "tool_calling": False,
        "vision": True,
        "code_gen": True,
    },
    {
        "id": "gemma-3-1b-it",
        "name": "Gemma 3 1B IT",
        "context": 32768,
        "rpm": 30,
        "tpm": 15000,
        "rpd": 14400,
        "tool_calling": False,
        "code_gen": True,
    },
    {
        "id": "learnlm-1.5-pro-experimental",
        "name": "LearnLM 1.5 Pro",
        "context": 32768,
        "rpm": 5,
        "tpm": 64000,
        "rpd": 100,
        "tool_calling": True,
        "multimodal": True,
        "vision": True,
        "code_gen": True,
    },
]


class GoogleScraper(BaseScraper):
    PROVIDER_NAME = "Google AI Studio"
    
    async def scrape(self) -> List[ModelData]:
        """Get free Google Gemini models."""
        models = []
        
        try:
            for info in GOOGLE_FREE_MODELS:
                model_id = info["id"]
                
                models.append(ModelData(
                    provider=self.PROVIDER_NAME,
                    model_id=model_id,
                    display_name=info["name"],
                    endpoint=f"https://generativelanguage.googleapis.com/v1beta/models/{model_id}",
                    context_window=info["context"],
                    max_output_tokens=8192,
                    rpm=info.get("rpm", 15),
                    tpm=info.get("tpm", 1000000),
                    rpd=info.get("rpd", 1500),
                    tool_calling=info.get("tool_calling", False),
                    multimodal=info.get("multimodal", False),
                    reasoning=info.get("reasoning", False),
                    code_gen=info.get("code_gen", True),
                    vision=info.get("vision", False),
                    audio=info.get("audio", False),
                    json_mode=True,
                    model_url=f"https://aistudio.google.com/prompts/new_chat?model={model_id}",
                    free_tier_status="free_tier",
                    free_tier_conditions="Free with rate limits via Google AI Studio API key",
                ))
            
            logger.info(f"Google AI Studio: Found {len(models)} free models")
            
        except Exception as e:
            logger.error(f"Google AI Studio scrape error: {e}")
        
        return models
