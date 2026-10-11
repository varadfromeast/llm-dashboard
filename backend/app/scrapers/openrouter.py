"""OpenRouter free models scraper."""
import logging
from typing import List

from app.scrapers.base import BaseScraper, ModelData

logger = logging.getLogger(__name__)

# Known free models on OpenRouter (they have a "free" tag)
# We'll also check via API
OPENROUTER_FREE_INDICATORS = ["free", ":free"]


class OpenRouterScraper(BaseScraper):
    PROVIDER_NAME = "OpenRouter"
    
    async def scrape(self) -> List[ModelData]:
        """Scrape free models from OpenRouter API."""
        models = []
        
        try:
            response = await self.client.get("https://openrouter.ai/api/v1/models")
            response.raise_for_status()
            data = response.json()
            
            for model in data.get("data", []):
                model_id = model.get("id", "")
                
                # Check if it's a free model (ends with :free or has free pricing)
                pricing = model.get("pricing", {})
                prompt_price = float(pricing.get("prompt", "1"))
                completion_price = float(pricing.get("completion", "1"))
                
                is_free = (
                    model_id.endswith(":free") or
                    prompt_price == 0 or
                    "free" in model_id.lower()
                )
                
                if not is_free:
                    continue
                
                context_length = model.get("context_length", 0)
                name = model.get("name", model_id)
                description = model.get("description", "")
                
                caps = self._detect_capabilities(model_id, description)
                
                # OpenRouter free tier limits: 20 RPM, varies by model
                models.append(ModelData(
                    provider=self.PROVIDER_NAME,
                    model_id=model_id,
                    display_name=name,
                    endpoint=f"https://openrouter.ai/api/v1/chat/completions",
                    context_window=context_length,
                    max_output_tokens=context_length // 4,
                    rpm=20,  # OpenRouter free tier default
                    tpm=0,   # Not specified
                    rpd=200,  # Approximate
                    free_tier_status="free_tier",
                    free_tier_conditions="Free tier with rate limits, requires API key",
                    tool_calling=caps["tool_calling"] or self._detect_tool_calling(model_id),
                    multimodal=caps["multimodal"],
                    reasoning=caps["reasoning"],
                    code_gen=caps["code_gen"],
                    vision=caps["vision"],
                    audio=caps["audio"],
                    json_mode=True,  # Most OpenRouter models support this
                    raw_data=model,
                    model_url=f"https://openrouter.ai/models/{model_id}",
                ))
            
            logger.info(f"OpenRouter: Found {len(models)} free models")
            
        except Exception as e:
            logger.error(f"OpenRouter scrape error: {e}")
        
        return models
