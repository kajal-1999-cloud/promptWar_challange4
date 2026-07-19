import logging
from typing import Optional
from google import genai
from app.core.config import settings

logger = logging.getLogger(__name__)


def get_genai_client() -> genai.Client:
    """
    Instantiates and returns the official Google GenAI SDK client.
    
    Uses settings.GEMINI_API_KEY.
    """
    api_key = settings.GEMINI_API_KEY
    if not api_key:
        logger.warning(
            "GEMINI_API_KEY is not configured in settings. "
            "Set GEMINI_API_KEY in backend/.env to execute live requests."
        )

    # Initialize Google GenAI client
    return genai.Client(api_key=api_key if api_key else "DUMMY_KEY_UNCONFIGURED")
