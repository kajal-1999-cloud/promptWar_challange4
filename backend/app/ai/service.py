import asyncio
import json
import logging
import re
from datetime import datetime, timezone
from typing import Optional
from google.genai import types
from tenacity import retry, stop_after_attempt, wait_exponential, retry_if_exception_type

from app.ai.client import get_genai_client
from app.ai.prompts import SYSTEM_INSTRUCTION, INCIDENT_TRIAGE_PROMPT_TEMPLATE
from app.ai.schemas import GeminiIncidentAnalysisSchema, IncidentCategoryEnum, IncidentPriorityEnum
from app.core.config import settings
from app.core.exceptions import GeminiParsingError, GeminiServiceError, GeminiTimeoutError

logger = logging.getLogger(__name__)


class GeminiAIService:
    """
    Production-grade Gemini AI Service providing single-pass incident intelligence reasoning.
    """

    def __init__(self):
        self.model_name = settings.GEMINI_MODEL_NAME
        self.temperature = settings.GEMINI_TEMPERATURE
        self.max_tokens = settings.GEMINI_MAX_OUTPUT_TOKENS
        self.timeout = settings.GEMINI_TIMEOUT_SECONDS

    @retry(
        stop=stop_after_attempt(3),
        wait=wait_exponential(multiplier=1, min=1, max=4),
        retry=retry_if_exception_type(GeminiServiceError),
        reraise=True,
    )
    async def analyze_incident(
        self,
        raw_text: str,
        context: Optional[str] = None,
        timestamp: Optional[str] = None,
    ) -> GeminiIncidentAnalysisSchema:
        """
        Analyzes a raw incident report in ONE request using Gemini 2.5 Flash.
        """
        if not raw_text or not raw_text.strip():
            raise GeminiParsingError("Incident report text cannot be empty.")

        formatted_timestamp = timestamp or datetime.now(timezone.utc).isoformat()
        formatted_context = context or "General Stadium Precinct"

        prompt = INCIDENT_TRIAGE_PROMPT_TEMPLATE.format(
            raw_text=raw_text.strip(),
            timestamp=formatted_timestamp,
            context=formatted_context,
        )

        client = get_genai_client()

        config = types.GenerateContentConfig(
            system_instruction=SYSTEM_INSTRUCTION,
            temperature=self.temperature,
            max_output_tokens=self.max_tokens,
            response_mime_type="application/json",
            response_schema=GeminiIncidentAnalysisSchema,
        )

        try:
            response = await asyncio.wait_for(
                asyncio.to_thread(
                    client.models.generate_content,
                    model=self.model_name,
                    contents=prompt,
                    config=config,
                ),
                timeout=self.timeout,
            )
        except asyncio.TimeoutError:
            logger.error(f"Gemini API request timed out after {self.timeout} seconds.")
            raise GeminiTimeoutError(f"Gemini API request timed out after {self.timeout} seconds.")
        except Exception as exc:
            logger.error(f"Gemini API invocation failure: {str(exc)}")
            raise GeminiServiceError(f"Failed to communicate with Gemini API: {str(exc)}")

        if not response or not response.text:
            raise GeminiServiceError("Received empty response from Gemini API.")

        return self._parse_and_validate_response(response.text, raw_text.strip())

    def _parse_and_validate_response(self, raw_response_text: str, fallback_raw_text: str = "") -> GeminiIncidentAnalysisSchema:
        """
        Parses JSON response string from Gemini and validates against Pydantic model.
        Includes fallback regex key extraction if raw output contains formatting anomalies.
        """
        raw = raw_response_text.strip()
        
        # Substring extraction between '{' and '}'
        first_brace = raw.find("{")
        last_brace = raw.rfind("}")

        if first_brace != -1 and last_brace != -1 and last_brace > first_brace:
            clean_json_str = raw[first_brace : last_brace + 1]
        else:
            clean_json_str = raw

        try:
            parsed_data = json.loads(clean_json_str)
            return GeminiIncidentAnalysisSchema.model_validate(parsed_data)
        except Exception as first_exc:
            logger.warning(f"Standard JSON parsing encountered anomaly: {str(first_exc)}. Executing fallback extraction...")
            return self._fallback_regex_parser(raw, fallback_raw_text)

    def _fallback_regex_parser(self, raw_text: str, fallback_raw_text: str) -> GeminiIncidentAnalysisSchema:
        """
        Fallback parser extracting keys via regex if JSON stream was slightly truncated or wrapped.
        """
        def extract_val(key: str, default: str) -> str:
            match = re.search(rf'"{key}"\s*:\s*"([^"]+)"', raw_text)
            return match.group(1) if match else default

        def extract_int(key: str, default: int) -> int:
            match = re.search(rf'"{key}"\s*:\s*(\d+)', raw_text)
            return int(match.group(1)) if match else default

        lang = extract_val("language_detected", "English")
        inc_type_str = extract_val("incident_type", "OTHER")
        sev = extract_int("severity_score", 5)
        prio_str = extract_val("priority", "Medium")
        team = extract_val("recommended_team", "Stadium Operations Unit")
        action = extract_val("recommended_action", "Dispatch response team to investigate precinct.")
        trans = extract_val("translated_text", fallback_raw_text or "Incident report logged.")
        summary = extract_val("operational_summary", f"Incident reported in stadium precinct: {fallback_raw_text}")

        # Validate category enum
        try:
            inc_type = IncidentCategoryEnum(inc_type_str.upper())
        except Exception:
            inc_type = IncidentCategoryEnum.OTHER

        # Validate priority enum
        try:
            prio = IncidentPriorityEnum(prio_str.capitalize())
        except Exception:
            prio = IncidentPriorityEnum.MEDIUM

        return GeminiIncidentAnalysisSchema(
            language_detected=lang,
            incident_type=inc_type,
            severity_score=max(1, min(10, sev)),
            priority=prio,
            recommended_team=team,
            recommended_action=action,
            translated_text=trans,
            operational_summary=summary,
        )
