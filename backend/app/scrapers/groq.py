"""Groq free models scraper from public docs."""
import logging
import re
from io import StringIO
from typing import List

import pandas as pd

from app.scrapers.base import BaseScraper, ModelData

logger = logging.getLogger(__name__)


class GroqScraper(BaseScraper):
    PROVIDER_NAME = "Groq"
    MODELS_URL = "https://console.groq.com/docs/models"

    async def scrape(self) -> List[ModelData]:
        """Scrape models from Groq's public models page."""
        models = []

        try:
            response = await self.client.get(
                self.MODELS_URL,
                headers={"User-Agent": "Mozilla/5.0 free-llm-leaderboard scraper"},
            )
            response.raise_for_status()

            tables = pd.read_html(StringIO(response.text))
            seen_ids = set()

            for table in tables:
                normalized_columns = [str(col).strip().lower() for col in table.columns]
                if not any("model" in col for col in normalized_columns):
                    continue

                for _, row in table.iterrows():
                    row_values = ["" if pd.isna(value) else str(value).strip() for value in row.tolist()]
                    row_text = " ".join(row_values)
                    model_id = self._extract_model_id(row_text)
                    if not model_id or model_id in seen_ids:
                        continue

                    seen_ids.add(model_id)
                    display_name = self._extract_display_name(row_text, model_id)
                    context_window = self._extract_first_int(self._find_column_value(table, row, "context"))
                    max_output_tokens = self._extract_first_int(self._find_column_value(table, row, "max"))
                    rpm, tpm = self._extract_rate_limits(self._find_column_value(table, row, "rate"))
                    description = row_text.replace(display_name, "", 1)
                    caps = self._detect_capabilities(f"{model_id} {description}")

                    models.append(ModelData(
                        provider=self.PROVIDER_NAME,
                        model_id=model_id,
                        display_name=display_name,
                        endpoint="https://api.groq.com/openai/v1/chat/completions",
                        context_window=context_window,
                        max_output_tokens=max_output_tokens,
                        rpm=rpm,
                        tpm=tpm,
                        rpd=0,
                        tool_calling=caps["tool_calling"],
                        multimodal=caps["multimodal"],
                        reasoning=caps["reasoning"],
                        code_gen=caps["code_gen"] or "coder" in model_id.lower(),
                        vision=caps["vision"],
                        audio=caps["audio"] or "whisper" in model_id.lower(),
                        json_mode=caps["tool_calling"] or "json" in row_text.lower(),
                        free_tier_status="free_tier",
                        free_tier_conditions="Parsed from Groq public models page",
                        model_url=self.MODELS_URL,
                        raw_data={"source": "groq_docs", "row": row_values},
                    ))

            logger.info("Groq: Found %s live models", len(models))

        except Exception as e:
            logger.error("Groq scrape error: %s", e)

        return models

    def _find_column_value(self, table, row, keyword: str) -> str:
        for column in table.columns:
            if keyword in str(column).strip().lower():
                value = row[column]
                return "" if pd.isna(value) else str(value)
        return ""

    def _extract_model_id(self, text: str) -> str:
        match = re.search(r"\b([a-z0-9][a-z0-9._/-]*[a-z0-9])\b", text)
        return match.group(1) if match else ""

    def _extract_display_name(self, text: str, model_id: str) -> str:
        index = text.find(model_id)
        prefix = text[:index].strip() if index != -1 else ""
        return prefix or model_id

    def _extract_first_int(self, text: str) -> int:
        match = re.search(r"([\d,]+)", text or "")
        return int(match.group(1).replace(",", "")) if match else 0

    def _extract_rate_limits(self, text: str) -> tuple[int, int]:
        rpm_match = re.search(r"([\d,]+)\s*RPM", text or "", re.IGNORECASE)
        tpm_match = re.search(r"([\d,]+)\s*(K)?\s*TPM", text or "", re.IGNORECASE)

        rpm = int(rpm_match.group(1).replace(",", "")) if rpm_match else 0
        tpm = 0
        if tpm_match:
            value = int(tpm_match.group(1).replace(",", ""))
            tpm = value * 1000 if tpm_match.group(2) else value
        return rpm, tpm
