"""Base scraper class for all providers."""
import logging
import json
from abc import ABC, abstractmethod
from typing import List, Dict, Any, Optional
from datetime import datetime

import httpx

logger = logging.getLogger(__name__)


class ModelData:
    """Normalized model data from any provider."""
    
    def __init__(
        self,
        provider: str,
        model_id: str,
        display_name: str,
        endpoint: Optional[str] = None,
        context_window: int = 0,
        max_output_tokens: int = 0,
        rpm: int = 0,
        tpm: int = 0,
        rpd: int = 0,
        tool_calling: bool = False,
        multimodal: bool = False,
        reasoning: bool = False,
        code_gen: bool = False,
        vision: bool = False,
        audio: bool = False,
        json_mode: bool = False,
        free_tier_status: str = "fully_free",
        free_tier_conditions: Optional[str] = None,
        model_url: Optional[str] = None,
        is_alpha: bool = False,
        raw_data: Optional[Dict] = None,
    ):
        self.provider = provider
        self.model_id = model_id
        self.display_name = display_name
        self.endpoint = endpoint
        self.model_url = model_url
        self.is_alpha = is_alpha
        self.context_window = context_window
        self.max_output_tokens = max_output_tokens
        self.rpm = rpm
        self.tpm = tpm
        self.rpd = rpd
        self.tool_calling = tool_calling
        self.multimodal = multimodal
        self.reasoning = reasoning
        self.code_gen = code_gen
        self.vision = vision
        self.audio = audio
        self.json_mode = json_mode
        self.free_tier_status = free_tier_status
        self.free_tier_conditions = free_tier_conditions
        self.raw_data = raw_data or {}
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            "provider": self.provider,
            "model_id": self.model_id,
            "display_name": self.display_name,
            "endpoint": self.endpoint,
            "context_window": self.context_window,
            "max_output_tokens": self.max_output_tokens,
            "rpm": self.rpm,
            "tpm": self.tpm,
            "rpd": self.rpd,
            "tool_calling": self.tool_calling,
            "multimodal": self.multimodal,
            "reasoning": self.reasoning,
            "code_gen": self.code_gen,
            "vision": self.vision,
            "audio": self.audio,
            "json_mode": self.json_mode,
            "free_tier_status": self.free_tier_status,
            "free_tier_conditions": self.free_tier_conditions,
            "model_url": self.model_url,
        }


class BaseScraper(ABC):
    """Base class for provider scrapers."""
    
    PROVIDER_NAME: str = ""
    TIMEOUT: int = 30
    
    def __init__(self):
        self.client = httpx.AsyncClient(timeout=self.TIMEOUT, follow_redirects=True)
    
    @abstractmethod
    async def scrape(self) -> List[ModelData]:
        """Scrape free models from the provider."""
        pass
    
    async def close(self):
        await self.client.aclose()
    
    def _detect_capabilities(self, model_id: str, description: str = "") -> Dict[str, bool]:
        """Detect model capabilities from name/description."""
        text = f"{model_id} {description}".lower()
        
        capabilities = {
            "tool_calling": any(kw in text for kw in ["tool", "function call", "tool_call"]),
            "multimodal": any(kw in text for kw in ["multimodal", "multi-modal", "vision", "image", "vl"]),
            "reasoning": any(kw in text for kw in ["reasoning", "o1", "o3", "think", "deepseek-r1", "r1"]),
            "code_gen": any(kw in text for kw in ["code", "coder", "coding", "starcoder", "deepseek-coder", "codegemma"]),
            "vision": any(kw in text for kw in ["vision", "image", "vl", "visual"]),
            "audio": any(kw in text for kw in ["audio", "speech", "whisper", "voice"]),
            "json_mode": any(kw in text for kw in ["json", "structured"]),
            "is_alpha": any(kw in text for kw in ["alpha", "preview", "experimental", "beta"]),
        }
        
        return capabilities
    
    def _detect_tool_calling(self, model_id: str) -> bool:
        """Check if model supports tool/function calling based on known model families."""
        known_tool_models = [
            "gpt-4", "gpt-3.5-turbo", "claude", "gemini", "llama-3", "llama3",
            "mistral", "mixtral", "command-r", "qwen", "deepseek-v3", "deepseek-chat",
            "nemotron", "firefunction", "groq-llama", "dbrx",
        ]
        model_lower = model_id.lower()
        return any(kw in model_lower for kw in known_tool_models)
