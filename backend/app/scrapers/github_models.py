"""GitHub Models free tier scraper."""
import logging
from typing import List

from app.scrapers.base import BaseScraper, ModelData

logger = logging.getLogger(__name__)

# GitHub Models provides free access via GitHub
GITHUB_MODELS = [
    {
        "id": "gpt-4o",
        "name": "GPT-4o",
        "context": 128000,
        "rpm": 15,
        "tpm": 8000,
        "rpd": 150,
        "tool_calling": True,
        "multimodal": True,
        "vision": True,
        "code_gen": True,
    },
    {
        "id": "gpt-4o-mini",
        "name": "GPT-4o Mini",
        "context": 128000,
        "rpm": 15,
        "tpm": 8000,
        "rpd": 150,
        "tool_calling": True,
        "multimodal": True,
        "vision": True,
        "code_gen": True,
    },
    {
        "id": "o1",
        "name": "OpenAI o1",
        "context": 200000,
        "rpm": 5,
        "tpm": 4000,
        "rpd": 50,
        "tool_calling": False,
        "reasoning": True,
        "code_gen": True,
    },
    {
        "id": "o3-mini",
        "name": "OpenAI o3-mini",
        "context": 200000,
        "rpm": 10,
        "tpm": 4000,
        "rpd": 100,
        "tool_calling": False,
        "reasoning": True,
        "code_gen": True,
    },
    {
        "id": "Phi-3.5-mini-instruct",
        "name": "Phi 3.5 Mini Instruct",
        "context": 128000,
        "rpm": 15,
        "tpm": 8000,
        "rpd": 150,
        "tool_calling": False,
        "code_gen": True,
    },
    {
        "id": "Phi-3.5-MoE-instruct",
        "name": "Phi 3.5 MoE Instruct",
        "context": 128000,
        "rpm": 15,
        "tpm": 8000,
        "rpd": 150,
        "tool_calling": False,
        "code_gen": True,
    },
    {
        "id": "Phi-3.5-vision-instruct",
        "name": "Phi 3.5 Vision Instruct",
        "context": 128000,
        "rpm": 15,
        "tpm": 8000,
        "rpd": 150,
        "tool_calling": False,
        "vision": True,
        "multimodal": True,
        "code_gen": True,
    },
    {
        "id": "Phi-4",
        "name": "Phi 4",
        "context": 16000,
        "rpm": 15,
        "tpm": 8000,
        "rpd": 150,
        "tool_calling": True,
        "code_gen": True,
    },
    {
        "id": "mistral-large-2411",
        "name": "Mistral Large 2411",
        "context": 128000,
        "rpm": 15,
        "tpm": 8000,
        "rpd": 150,
        "tool_calling": True,
        "code_gen": True,
    },
    {
        "id": "Codestral-2501",
        "name": "Codestral 2501",
        "context": 256000,
        "rpm": 15,
        "tpm": 8000,
        "rpd": 150,
        "tool_calling": True,
        "code_gen": True,
    },
    {
        "id": "Llama-3.3-70B-Instruct",
        "name": "Llama 3.3 70B Instruct",
        "context": 131072,
        "rpm": 15,
        "tpm": 8000,
        "rpd": 150,
        "tool_calling": True,
        "code_gen": True,
    },
    {
        "id": "Llama-3.2-11B-Vision-Instruct",
        "name": "Llama 3.2 11B Vision Instruct",
        "context": 131072,
        "rpm": 15,
        "tpm": 8000,
        "rpd": 150,
        "tool_calling": True,
        "vision": True,
        "multimodal": True,
        "code_gen": True,
    },
    {
        "id": "Ministral-3B",
        "name": "Ministral 3B",
        "context": 128000,
        "rpm": 15,
        "tpm": 8000,
        "rpd": 150,
        "tool_calling": False,
    },
    {
        "id": "AI21-Jamba-1.5-Large",
        "name": "AI21 Jamba 1.5 Large",
        "context": 256000,
        "rpm": 15,
        "tpm": 8000,
        "rpd": 150,
        "tool_calling": False,
        "code_gen": True,
    },
]


class GitHubModelsScraper(BaseScraper):
    PROVIDER_NAME = "GitHub Models"
    
    async def scrape(self) -> List[ModelData]:
        """Get free models from GitHub Models."""
        models = []
        
        try:
            for info in GITHUB_MODELS:
                model_id = info["id"]
                caps = self._detect_capabilities(model_id)
                
                models.append(ModelData(
                    provider=self.PROVIDER_NAME,
                    model_id=model_id,
                    display_name=info["name"],
                    endpoint="https://models.inference.ai.azure.com/chat/completions",
                    context_window=info["context"],
                    max_output_tokens=4096,
                    rpm=info.get("rpm", 15),
                    tpm=info.get("tpm", 8000),
                    rpd=info.get("rpd", 150),
                    tool_calling=info.get("tool_calling", caps["tool_calling"]),
                    multimodal=info.get("multimodal", caps["multimodal"]),
                    reasoning=info.get("reasoning", caps["reasoning"]),
                    code_gen=info.get("code_gen", caps["code_gen"]),
                    vision=info.get("vision", caps["vision"]),
                    audio=caps["audio"],
                    json_mode=True,
                    model_url=f"https://github.com/marketplace/models/{model_id}",
                    free_tier_status="trial",
                    free_tier_conditions="Free via GitHub account with rate limits",
                ))
            
            logger.info(f"GitHub Models: Found {len(models)} free models")
            
        except Exception as e:
            logger.error(f"GitHub Models scrape error: {e}")
        
        return models
