from typing import Any, Dict, Optional
from fastapi import Request, status
from fastapi.responses import JSONResponse
import logging

logger = logging.getLogger(__name__)


class BaseAppException(Exception):
    """Base exception class for all domain and application errors."""

    def __init__(
        self,
        message: str,
        status_code: int = status.HTTP_500_INTERNAL_SERVER_ERROR,
        error_code: str = "INTERNAL_ERROR",
        details: Optional[Dict[str, Any]] = None,
    ):
        super().__init__(message)
        self.message = message
        self.status_code = status_code
        self.error_code = error_code
        self.details = details or {}


class EntityNotFoundException(BaseAppException):
    """Raised when a requested domain entity is not found in the database."""

    def __init__(self, entity_name: str, entity_id: Any):
        message = f"{entity_name} with id '{entity_id}' was not found."
        super().__init__(
            message=message,
            status_code=status.HTTP_404_NOT_FOUND,
            error_code="ENTITY_NOT_FOUND",
            details={"entity_name": entity_name, "entity_id": str(entity_id)},
        )


class DatabaseException(BaseAppException):
    """Raised when a database operation fails."""

    def __init__(self, message: str = "A database error occurred.", details: Optional[Dict[str, Any]] = None):
        super().__init__(
            message=message,
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            error_code="DATABASE_ERROR",
            details=details,
        )


class ValidationException(BaseAppException):
    """Raised when domain rule validation fails."""

    def __init__(self, message: str, details: Optional[Dict[str, Any]] = None):
        super().__init__(
            message=message,
            status_code=status.HTTP_400_BAD_REQUEST,
            error_code="VALIDATION_ERROR",
            details=details,
        )


# --- AI / Gemini Specific Exceptions ---

class GeminiServiceError(BaseAppException):
    """Raised when communication with Gemini AI service fails."""

    def __init__(self, message: str = "Gemini AI processing failed.", details: Optional[Dict[str, Any]] = None):
        super().__init__(
            message=message,
            status_code=status.HTTP_502_BAD_GATEWAY,
            error_code="GEMINI_SERVICE_ERROR",
            details=details,
        )


class GeminiParsingError(BaseAppException):
    """Raised when Gemini response fails JSON parsing or Pydantic validation."""

    def __init__(self, message: str = "Failed to parse Gemini response payload.", details: Optional[Dict[str, Any]] = None):
        super().__init__(
            message=message,
            status_code=status.HTTP_502_BAD_GATEWAY,
            error_code="GEMINI_PARSING_ERROR",
            details=details,
        )


class GeminiTimeoutError(BaseAppException):
    """Raised when Gemini AI request times out."""

    def __init__(self, message: str = "Gemini AI processing timed out.", details: Optional[Dict[str, Any]] = None):
        super().__init__(
            message=message,
            status_code=status.HTTP_504_GATEWAY_TIMEOUT,
            error_code="GEMINI_TIMEOUT_ERROR",
            details=details,
        )


# Global FastAPI Exception Handlers

async def app_exception_handler(request: Request, exc: BaseAppException) -> JSONResponse:
    """Handles custom domain and application exceptions globally."""
    logger.warning(
        f"Domain Exception [{exc.error_code}]: {exc.message} | Path: {request.url.path}"
    )
    return JSONResponse(
        status_code=exc.status_code,
        content={
            "success": False,
            "error": {
                "code": exc.error_code,
                "message": exc.message,
                "details": exc.details,
            },
        },
    )


async def global_unhandled_exception_handler(request: Request, exc: Exception) -> JSONResponse:
    """Fallback handler for unhandled framework/python exceptions."""
    logger.error(
        f"Unhandled Server Error: {str(exc)} | Path: {request.url.path}",
        exc_info=True,
    )
    return JSONResponse(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        content={
            "success": False,
            "error": {
                "code": "INTERNAL_SERVER_ERROR",
                "message": "An unexpected error occurred. Please try again later.",
                "details": {},
            },
        },
    )
