from fastapi import APIRouter
from app.api.v1.endpoints import health, incidents

api_v1_router = APIRouter()

# Mount health check endpoint
api_v1_router.include_router(health.router, tags=["Health"])

# Mount Incident endpoints (plural and singular REST conventions)
api_v1_router.include_router(incidents.router, prefix="/incidents", tags=["Incidents"])
api_v1_router.include_router(incidents.router, prefix="/incident", tags=["Incidents (Alias)"], include_in_schema=False)
