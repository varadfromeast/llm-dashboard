"""Google AI Studio free models scraper from public docs."""
import logging
import re
from typing import Dict, List

from app.scrapers.base import BaseScraper, ModelData

logger = logging.getLogger(__name__)


class GoogleScraper(BaseScraper):
    PROVIDER_NAME = "Google AI Studio"
    RATE_LIMITS_URL = "https://ai.google.dev/gemini-api/docs/rate-limits"
    MODELS_DOC_URL = "https://ai.google.dev/models/gemini"

    async def scrape(self) -> List[ModelData]:
        """Scrape Google model data from public rate-limit and model docs."""
        models = []

        try:
            rate_limits = await self._fetch_rate_limits()
            metadata = await self._fetch_model_metadata()

            for model_id, limits in rate_limits.items():
                model_meta = metadata.get(model_id, {})
                display_name = model_meta.get("display_name") or self._humanize_model_id(model_id)
                caps = model_meta.get("capabilities") or self._detect_capabilities(display_name)

                models.append(ModelData(
                    provider=self.PROVIDER_NAME,
                    model_id=model_id,
                    display_name=display_name,
                    endpoint=f"https://generativelanguage.googleapis.com/v1beta/models/{model_id}",
                    context_window=model_meta.get("context_window", 0),
                    max_output_tokens=model_meta.get("max_output_tokens", 0),
                    rpm=limits.get("rpm", 0),
                    tpm=limits.get("tpm", 0),
                    rpd=limits.get("rpd", 0),
                    tool_calling=bool(caps.get("tool_calling")),
                    multimodal=bool(caps.get("multimodal")),
                    reasoning=bool(caps.get("reasoning")),
                    code_gen=bool(caps.get("code_gen")),
                    vision=bool(caps.get("vision")),
                    audio=bool(caps.get("audio")),
                    json_mode=bool(model_meta.get("json_mode", caps.get("tool_calling", False))),
                    model_url=f"https://ai.google.dev/models/gemini#{model_id}",
                    free_tier_status="free_tier",
                    free_tier_conditions="Parsed from Google AI for Developers public docs",
                    raw_data={"limits": limits, "metadata": model_meta},
                ))

            logger.info("Google AI Studio: Found %s live models", len(models))

        except Exception as e:
            logger.error("Google AI Studio scrape error: %s", e)

        return models

    async def _fetch_rate_limits(self) -> Dict[str, Dict[str, int]]:
        response = await self.client.get(
            self.RATE_LIMITS_URL,
            headers={"User-Agent": "Mozilla/5.0 free-llm-leaderboard scraper"},
        )
        response.raise_for_status()

        rate_limits: Dict[str, Dict[str, int]] = {}
        current_section = None

        for line in response.text.splitlines():
            stripped = line.strip()
            if not stripped:
                continue

            if stripped.startswith("### Free Tier"):
                current_section = "free"
                continue
            if stripped.startswith("### ") and current_section == "free":
                break
            if current_section != "free":
                continue

            match = re.match(r"^\|\s*([^|]+?)\s*\|\s*([\d,*]+)\s*\|\s*([\d,.*]+)\s*\|\s*([\d,*]+)\s*\|?$", stripped)
            if not match:
                continue

            model_label = match.group(1).strip()
            if model_label.lower() in {
                "model", "text-out models", "live api", "other models",
                "deprecated models", "multi-modal generation models"
            }:
                continue
            if "deprecated" in model_label.lower():
                continue

            model_id = self._google_label_to_model_id(model_label)
            if not model_id:
                continue

            rate_limits[model_id] = {
                "rpm": self._parse_limit(match.group(2)),
                "tpm": self._parse_limit(match.group(3)),
                "rpd": self._parse_limit(match.group(4)),
            }

        return rate_limits

    async def _fetch_model_metadata(self) -> Dict[str, Dict]:
        response = await self.client.get(
            self.MODELS_DOC_URL,
            headers={"User-Agent": "Mozilla/5.0 free-llm-leaderboard scraper"},
        )
        response.raise_for_status()

        metadata: Dict[str, Dict] = {}
        current_model_id = None

        for line in response.text.splitlines():
            code_match = re.search(r"`(gemini-[a-z0-9.\-]+|gemma-[a-z0-9.\-]+)`", line, re.IGNORECASE)
            if code_match:
                current_model_id = code_match.group(1).strip().lower()
                metadata.setdefault(current_model_id, {"display_name": self._humanize_model_id(current_model_id)})

            if current_model_id is None:
                continue

            token_match = re.search(r"Input token limit\s*([\d,]+)\s*Output token limit\s*([\d,]+)", line, re.IGNORECASE)
            if token_match:
                metadata[current_model_id]["context_window"] = int(token_match.group(1).replace(",", ""))
                metadata[current_model_id]["max_output_tokens"] = int(token_match.group(2).replace(",", ""))

            if "Capabilities" in line:
                lowered = line.lower()
                metadata[current_model_id]["capabilities"] = {
                    "tool_calling": "function calling supported" in lowered,
                    "multimodal": any(token in lowered for token in ["image", "video", "audio", "pdf"]),
                    "reasoning": "thinking supported" in lowered,
                    "code_gen": "code execution supported" in lowered,
                    "vision": any(token in lowered for token in ["image", "video"]),
                    "audio": "audio" in lowered,
                }
                metadata[current_model_id]["json_mode"] = "structured outputs supported" in lowered

        return metadata

    def _google_label_to_model_id(self, label: str) -> str:
        mapping = {
            "gemini 2.5 pro": "gemini-2.5-pro",
            "gemini 2.5 flash": "gemini-2.5-flash",
            "gemini 2.5 flash preview": "gemini-2.5-flash-preview",
            "gemini 2.5 flash-lite": "gemini-2.5-flash-lite",
            "gemini 2.5 flash-lite preview": "gemini-2.5-flash-lite-preview",
            "gemini 2.0 flash": "gemini-2.0-flash",
            "gemini 2.0 flash-lite": "gemini-2.0-flash-lite",
            "gemma 3 & 3n": "gemma-3",
            "gemini embedding": "gemini-embedding",
        }
        return mapping.get(label.strip().lower(), "")

    def _parse_limit(self, value: str) -> int:
        normalized = value.strip()
        if normalized in {"", "*"}:
            return 0
        return int(normalized.replace(",", ""))

    def _humanize_model_id(self, model_id: str) -> str:
        return model_id.replace("-", " ").replace(".", ". ").title()
