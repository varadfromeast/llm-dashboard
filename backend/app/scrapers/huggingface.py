"""HuggingFace free models scraper."""
import logging
from typing import List

from app.scrapers.base import BaseScraper, ModelData

logger = logging.getLogger(__name__)


class HuggingFaceScraper(BaseScraper):
    PROVIDER_NAME = "HuggingFace"
    
    # Known popular free models on HF Inference API
    KNOWN_FREE_MODELS = [
        {
            "id": "meta-llama/Llama-3.3-70B-Instruct",
            "name": "Llama 3.3 70B Instruct",
            "context": 131072,
            "tool_calling": True,
            "code_gen": True,
        },
        {
            "id": "meta-llama/Llama-3.1-8B-Instruct",
            "name": "Llama 3.1 8B Instruct",
            "context": 131072,
            "tool_calling": True,
        },
        {
            "id": "meta-llama/Llama-3.1-70B-Instruct",
            "name": "Llama 3.1 70B Instruct",
            "context": 131072,
            "tool_calling": True,
            "code_gen": True,
        },
        {
            "id": "mistralai/Mistral-7B-Instruct-v0.3",
            "name": "Mistral 7B Instruct v0.3",
            "context": 32768,
            "tool_calling": True,
        },
        {
            "id": "mistralai/Mixtral-8x7B-Instruct-v0.1",
            "name": "Mixtral 8x7B Instruct",
            "context": 32768,
            "tool_calling": True,
            "code_gen": True,
        },
        {
            "id": "Qwen/Qwen2.5-72B-Instruct",
            "name": "Qwen 2.5 72B Instruct",
            "context": 131072,
            "tool_calling": True,
            "code_gen": True,
        },
        {
            "id": "Qwen/Qwen2.5-Coder-32B-Instruct",
            "name": "Qwen 2.5 Coder 32B Instruct",
            "context": 131072,
            "tool_calling": True,
            "code_gen": True,
        },
        {
            "id": "deepseek-ai/DeepSeek-V3",
            "name": "DeepSeek V3",
            "context": 128000,
            "tool_calling": True,
            "code_gen": True,
        },
        {
            "id": "deepseek-ai/DeepSeek-R1-Distill-Qwen-32B",
            "name": "DeepSeek R1 Distill Qwen 32B",
            "context": 131072,
            "tool_calling": False,
            "reasoning": True,
            "code_gen": True,
        },
        {
            "id": "google/gemma-2-27b-it",
            "name": "Gemma 2 27B IT",
            "context": 8192,
            "tool_calling": False,
            "code_gen": True,
        },
        {
            "id": "microsoft/Phi-3.5-mini-instruct",
            "name": "Phi 3.5 Mini Instruct",
            "context": 128000,
            "tool_calling": False,
            "code_gen": True,
        },
        {
            "id": "HuggingFaceH4/zephyr-7b-beta",
            "name": "Zephyr 7B Beta",
            "context": 32768,
            "tool_calling": False,
        },
        {
            "id": "NousResearch/Hermes-3-Llama-3.1-8B",
            "name": "Hermes 3 Llama 3.1 8B",
            "context": 131072,
            "tool_calling": True,
        },
    ]
    
    async def scrape(self) -> List[ModelData]:
        """Get free models from HuggingFace Inference API."""
        models = []
        
        try:
            for info in self.KNOWN_FREE_MODELS:
                model_id = info["id"]
                caps = self._detect_capabilities(model_id)
                
                models.append(ModelData(
                    provider=self.PROVIDER_NAME,
                    model_id=model_id,
                    display_name=info["name"],
                    endpoint=f"https://api-inference.huggingface.co/models/{model_id}",
                    context_window=info["context"],
                    max_output_tokens=4096,
                    rpm=10,  # HF free tier
                    tpm=0,
                    rpd=1000,
                    tool_calling=info.get("tool_calling", caps["tool_calling"]),
                    multimodal=caps["multimodal"],
                    reasoning=info.get("reasoning", caps["reasoning"]),
                    code_gen=info.get("code_gen", caps["code_gen"]),
                    vision=caps["vision"],
                    audio=caps["audio"],
                    json_mode=False,
                    model_url=f"https://huggingface.co/{model_id}",
                    free_tier_status="limited_free",
                    free_tier_conditions="Free Inference API with rate limits, queue priority, may have cold starts",
                ))
            
            logger.info(f"HuggingFace: Found {len(models)} free models")
            
        except Exception as e:
            logger.error(f"HuggingFace scrape error: {e}")
        
        return models
