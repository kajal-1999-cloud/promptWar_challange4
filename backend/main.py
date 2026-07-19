from contextlib import asynccontextmanager
import logging
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.v1.router import api_v1_router
from app.core.config import settings
from app.core.exceptions import (
    BaseAppException,
    app_exception_handler,
    global_unhandled_exception_handler,
)
from app.core.logging import setup_logging
from app.db.session import engine
from app.middleware.correlation_id import CorrelationIDMiddleware
from app.middleware.request_logging import RequestLoggingMiddleware

logger = logging.getLogger("app.main")


@asynccontextmanager
async def lifespan(app: FastAPI):
    """
    FastAPI Lifespan context manager handling application startup and shutdown events.
    """
    # --- STARTUP EVENT ---
    setup_logging()
    logger.info(
        f"Starting {settings.PROJECT_NAME} backend in '{settings.ENVIRONMENT}' environment..."
    )
    
    yield  # Application executes requests
    
    # --- SHUTDOWN EVENT ---
    logger.info("Shutting down backend... Closing database connection pools.")
    await engine.dispose()
    logger.info("Database engine connections successfully disposed.")


def create_application() -> FastAPI:
    """
    Application Factory configuring FastAPI middleware, error handlers, and routers.
    """
    application = FastAPI(
        title=settings.PROJECT_NAME,
        openapi_url=f"{settings.API_V1_STR}/openapi.json",
        docs_url=f"{settings.API_V1_STR}/docs",
        redoc_url=f"{settings.API_V1_STR}/redoc",
        lifespan=lifespan,
    )

    # --- CUSTOM MIDDLEWARES (Executed after CORS) ---
    application.add_middleware(RequestLoggingMiddleware)
    application.add_middleware(CorrelationIDMiddleware)

    # --- CORS MIDDLEWARE (Added last so it wraps all responses and handles preflight OPTIONS requests) ---
    cors_origins = settings.CORS_ORIGINS
    if isinstance(cors_origins, str):
        origins = [cors_origins]
    else:
        origins = list(cors_origins)
    if "*" not in origins:
        origins.append("*")

    application.add_middleware(
        CORSMiddleware,
        allow_origins=["*"],  # Allow all dev origins for localhost testing
        allow_credentials=False,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    # --- GLOBAL EXCEPTION HANDLERS ---
    application.add_exception_handler(BaseAppException, app_exception_handler)
    application.add_exception_handler(Exception, global_unhandled_exception_handler)

    # --- ROUTE MOUNTING ---
    application.include_router(api_v1_router, prefix=settings.API_V1_STR)

    return application


app = create_application()


if __name__ == "__main__":
    import uvicorn

    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)
