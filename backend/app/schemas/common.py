from typing import Generic, Optional, TypeVar, Any, Dict
from pydantic import BaseModel, Field

T = TypeVar("T")


class ErrorDetails(BaseModel):
    """Details section of an error response."""
    code: str = Field(..., description="Machine-readable error identifier code")
    message: str = Field(..., description="Human-readable error explanation")
    details: Optional[Dict[str, Any]] = Field(default_factory=dict, description="Additional context or validation metadata")


class ErrorResponse(BaseModel):
    """Standardized API Error Envelope."""
    success: bool = Field(default=False, description="Always False for error responses")
    error: ErrorDetails


class ResponseEnvelope(BaseModel, Generic[T]):
    """Standardized API Data Response Envelope."""
    success: bool = Field(default=True, description="Indicates request processing success")
    data: Optional[T] = Field(default=None, description="Response payload")
    meta: Optional[Dict[str, Any]] = Field(default_factory=dict, description="Pagination or system metadata")


class HealthResponse(BaseModel):
    """Health check endpoint status response payload."""
    status: str = Field(..., description="System overall health status ('healthy' / 'unhealthy')")
    service: str = Field(..., description="Name of the backend service")
    environment: str = Field(..., description="Deployment environment")
    database_connected: bool = Field(..., description="True if database ping succeeded")
