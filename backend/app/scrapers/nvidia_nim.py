"""NVIDIA NIM free models scraper."""
import logging
from typing import List

from app.scrapers.base import BaseScraper, ModelData

logger = logging.getLogger(__name__)

# NVIDIA NIM offers free API access to various open models
# Free tier: 40 RPM, requires opt-in to data training
# API endpoint: https://integrate.api.nvidia.com/v1
NVIDIA_NIM_FREE_MODELS = [
    {
        "id": "meta/llama-3.3-70b-instruct",
        "name": "Llama 3.3 70B Instruct",
        "context": 131072,
        "max_output": 4096,
        "tool_calling": True,
    },
    {
        "id": "meta/llama-3.1-8b-instruct",
        "name": "Llama 3.1 8B Instruct",
        "context": 131072,
        "max_output": 4096,
        "tool_calling": True,
    },
    {
        "id": "meta/llama-3.1-70b-instruct",
        "name": "Llama 3.1 70B Instruct",
        "context": 131072,
        "max_output": 4096,
        "tool_calling": True,
    },
    {
        "id": "meta/llama-3.1-405b-instruct",
        "name": "Llama 3.1 405B Instruct",
        "context": 131072,
        "max_output": 4096,
        "tool_calling": True,
    },
    {
        "id": "meta/llama-3.2-1b-instruct",
        "name": "Llama 3.2 1B Instruct",
        "context": 131072,
        "max_output": 4096,
        "tool_calling": False,
    },
    {
        "id": "meta/llama-3.2-3b-instruct",
        "name": "Llama 3.2 3B Instruct",
        "context": 131072,
        "max_output": 4096,
        "tool_calling": False,
    },
    {
        "id": "meta/llama-3.2-11b-vision-instruct",
        "name": "Llama 3.2 11B Vision Instruct",
        "context": 131072,
        "max_output": 4096,
        "tool_calling": True,
        "vision": True,
        "multimodal": True,
    },
    {
        "id": "meta/llama-3.2-90b-vision-instruct",
        "name": "Llama 3.2 90B Vision Instruct",
        "context": 131072,
        "max_output": 4096,
        "tool_calling": True,
        "vision": True,
        "multimodal": True,
    },
    {
        "id": "mistralai/mistral-large-2-instruct",
        "name": "Mistral Large 2 Instruct",
        "context": 131072,
        "max_output": 4096,
        "tool_calling": True,
    },
    {
        "id": "mistralai/mixtral-8x22b-instruct-v0.1",
        "name": "Mixtral 8x22B Instruct v0.1",
        "context": 65536,
        "max_output": 4096,
        "tool_calling": True,
    },
    {
        "id": "mistralai/mixtral-8x7b-instruct-v0.1",
        "name": "Mixtral 8x7B Instruct v0.1",
        "context": 32768,
        "max_output": 4096,
        "tool_calling": True,
    },
    {
        "id": "nvidia/llama-3.1-nemotron-70b-instruct",
        "name": "Llama 3.1 Nemotron 70B Instruct",
        "context": 131072,
        "max_output": 4096,
        "tool_calling": True,
    },
    {
        "id": "nvidia/llama-3.1-nemotron-51b-instruct",
        "name": "Llama 3.1 Nemotron 51B Instruct",
        "context": 131072,
        "max_output": 4096,
        "tool_calling": True,
    },
    {
        "id": "nvidia/llama-3.1-nemotron-ultra-253b-v1",
        "name": "Llama 3.1 Nemotron Ultra 253B",
        "context": 131072,
        "max_output": 4096,
        "tool_calling": True,
        "reasoning": True,
    },
    {
        "id": "google/gemma-2-9b-it",
        "name": "Gemma 2 9B IT",
        "context": 8192,
        "max_output": 4096,
        "tool_calling": False,
    },
    {
        "id": "google/gemma-2-27b-it",
        "name": "Gemma 2 27B IT",
        "context": 8192,
        "max_output": 4096,
        "tool_calling": False,
    },
    {
        "id": "deepseek-ai/deepseek-r1",
        "name": "DeepSeek R1",
        "context": 131072,
        "max_output": 4096,
        "tool_calling": False,
        "reasoning": True,
    },
    {
        "id": "deepseek-ai/deepseek-coder-v2",
        "name": "DeepSeek Coder V2",
        "context": 131072,
        "max_output": 4096,
        "tool_calling": False,
        "code_gen": True,
    },
    {
        "id": "qwen/qwen2.5-72b-instruct",
        "name": "Qwen 2.5 72B Instruct",
        "context": 131072,
        "max_output": 4096,
        "tool_calling": True,
    },
    {
        "id": "qwen/qwen2.5-coder-32b-instruct",
        "name": "Qwen 2.5 Coder 32B Instruct",
        "context": 131072,
        "max_output": 4096,
        "tool_calling": True,
        "code_gen": True,
    },
    {
        "id": "01-ai/yi-large",
        "name": "Yi Large",
        "context": 32768,
        "max_output": 4096,
        "tool_calling": True,
    },
    {
        "id": "microsoft/phi-3.5-mini-instruct",
        "name": "Phi 3.5 Mini Instruct",
        "context": 131072,
        "max_output": 4096,
        "tool_calling": False,
    },
    {
        "id": "microsoft/phi-3.5-moe-instruct",
        "name": "Phi 3.5 MoE Instruct",
        "context": 131072,
        "max_output": 4096,
        "tool_calling": False,
    },
    {
        "id": "ibm/granite-3.0-8b-instruct",
        "name": "Granite 3.0 8B Instruct",
        "context": 131072,
        "max_output": 4096,
        "tool_calling": True,
    },
]


class NvidiaNimScraper(BaseScraper):
    PROVIDER_NAME = "NVIDIA NIM"
    
    async def scrape(self) -> List[ModelData]:
        """Scrape free models from NVIDIA NIM."""
        models = []
        
        try:
            for info in NVIDIA_NIM_FREE_MODELS:
                model_id = info["id"]
                caps = self._detect_capabilities(model_id)
                
                models.append(ModelData(
                    provider=self.PROVIDER_NAME,
                    model_id=model_id,
                    display_name=info["name"],
                    endpoint="https://integrate.api.nvidia.com/v1/chat/completions",
                    context_window=info["context"],
                    max_output_tokens=info["max_output"],
                    rpm=40,
                    tpm=0,
                    rpd=0,
                    tool_calling=info.get("tool_calling", caps["tool_calling"]),
                    multimodal=info.get("multimodal", caps["multimodal"]),
                    reasoning=info.get("reasoning", caps["reasoning"]),
                    code_gen=info.get("code_gen", caps["code_gen"]),
                    vision=info.get("vision", caps["vision"]),
                    audio=caps["audio"],
                    json_mode=True,
                    free_tier_status="free_tier",
                    free_tier_conditions="Free tier with 40 RPM, requires API key and data training opt-in",
                    model_url=f"https://build.nvidia.com/{model_id.split('/')[0]}/{model_id.split('/', 1)[1].replace('/', '_')}",
                ))
            
            logger.info(f"NVIDIA NIM: Found {len(models)} free models")
            
        except Exception as e:
            logger.error(f"NVIDIA NIM scrape error: {e}")
        
        return models
