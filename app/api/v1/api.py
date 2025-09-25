"""
API Router Principal - Versión 1
Siguiendo el patrón DROPI-Back para organización de endpoints
"""

from fastapi import APIRouter

from app.api.v1.endpoints.auth import router as auth_router
from app.api.v1.endpoints.submissions import router as submissions_router

api_router = APIRouter()

# Include all endpoint routers
api_router.include_router(auth_router, tags=["Authentication"])
api_router.include_router(submissions_router, tags=["Submissions"])