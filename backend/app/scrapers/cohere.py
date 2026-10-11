"""Cohere free models scraper from public docs."""
import logging
import re
from typing import List

from app.scrapers.base import BaseScraper, ModelData

logger = logging.getLogger(__name__)


class CohereScraper(BaseScraper):
    PROVIDER_NAME = "Cohere"
    MODELS_URL = "https://docs.cohere.com/docs/models"

    async def scrape(self) -> List[ModelData]:
        """Scrape live Cohere chat models from public docs."""
        models = []

        try:
            response = await self.client.get(
                self.MODELS_URL,
                headers={"User-Agent": "Mozilla/5.0 free-llm-leaderboard scraper"},
            )
            response.raise_for_status()

            current_section = None
            for line in response.text.splitlines():
                stripped = line.strip()

                if stripped.startswith("## Command"):
                    current_section = "command"
                    continue
                if stripped.startswith("## Aya"):
                    current_section = "aya"
                    continue
                if stripped.startswith("## ") and not stripped.startswith("## Command") and not stripped.startswith("## Aya"):
                    current_section = None

                if current_section not in {"command", "aya"}:
                    continue

                match = re.match(
                    r"^`([^`]+)`\s+\|\s+([^|]+)\|\s+([^|]+)\|\s+([^|]+)\|\s+([^|]+)\|\s+([^|]+)\|\s+([^|]+)$",
                    stripped,
                )
                if not match:
                    continue

                model_id = match.group(1).strip()
                status = match.group(2).strip().lower()
                description = match.group(3).strip()
                modality = match.group(4).strip().lower()
                context_window = self._parse_k_units(match.group(5))
                max_output_tokens = self._parse_k_units(match.group(6))
                endpoints = match.group(7).strip().lower()

                if "deprecated" in status or "chat" not in endpoints:
                    continue

                caps = self._detect_capabilities(f"{model_id} {description}")
                vision = "image" in modality

                models.append(ModelData(
                    provider=self.PROVIDER_NAME,
                    model_id=model_id,
                    display_name=self._humanize_model_name(model_id),
                    endpoint="https://api.cohere.ai/v1/chat",
                    context_window=context_window,
                    max_output_tokens=max_output_tokens,
                    rpm=20,
                    tpm=0,
                    rpd=0,
                    tool_calling=caps["tool_calling"] or "tool" in description.lower() or "agent" in description.lower(),
                    multimodal=vision,
                    reasoning=caps["reasoning"] or "reasoning" in description.lower(),
                    code_gen=caps["code_gen"] or "code" in description.lower(),
                    vision=vision,
                    audio=False,
                    json_mode=True,
                    free_tier_status="free_tier",
                    free_tier_conditions="Parsed from Cohere public model docs; available on Cohere free evaluation tier",
                    model_url=self.MODELS_URL,
                    raw_data={"status": status, "description": description},
                ))

            logger.info("Cohere: Found %s live models", len(models))

        except Exception as e:
            logger.error("Cohere scrape error: %s", e)

        return models

    def _parse_k_units(self, value: str) -> int:
        match = re.search(r"([\d.]+)\s*([kK]?)", value)
        if not match:
            return 0
        number = float(match.group(1))
        if match.group(2):
            number *= 1000
        return int(number)

    def _humanize_model_name(self, model_id: str) -> str:
        return model_id.replace("-", " ").title()
