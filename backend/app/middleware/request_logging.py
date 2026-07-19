import time
import logging
from starlette.middleware.base import BaseHTTPMiddleware, RequestResponseEndpoint
from starlette.requests import Request
from starlette.responses import Response

logger = logging.getLogger("app.middleware.request")


class RequestLoggingMiddleware(BaseHTTPMiddleware):
    """
    Middleware measuring request execution time and logging HTTP status details.
    """

    async def dispatch(self, request: Request, call_next: RequestResponseEndpoint) -> Response:
        start_time = time.perf_counter()
        
        response = await call_next(request)
        
        process_time_ms = round((time.perf_counter() - start_time) * 1000, 2)
        correlation_id = getattr(request.state, "correlation_id", "N/A")

        logger.info(
            f"HTTP {request.method} {request.url.path} -> {response.status_code} "
            f"[{process_time_ms}ms] [Correlation-ID: {correlation_id}]"
        )
        
        response.headers["X-Process-Time-MS"] = str(process_time_ms)
        return response
