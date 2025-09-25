"""
API module - FastAPI routers and endpoints
"""

from .v1.endpoints.auth import router as auth_router
from .v1.endpoints.submissions import router as submissions_router

__all__ = [
    "auth_router",
    "submissions_router"
]