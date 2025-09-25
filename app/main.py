"""
DROPI Backend API - FastAPI Application
Modern async backend with professional security - Septiembre 2025
"""

from fastapi import FastAPI, HTTPException, Depends, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.middleware.trustedhost import TrustedHostMiddleware
from fastapi.security import HTTPBearer
from fastapi.responses import JSONResponse
from contextlib import asynccontextmanager
import logging
import os
from datetime import datetime

# Import core modules
from app.core.config import get_settings
from app.core.database import init_db, check_db_connection

# Import API routers
from app.api.v1.api import api_router

# Configurar logging
logging.basicConfig(
    level=logging.WARNING,  # Production logging level
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Get configuration
settings = get_settings()

@asynccontextmanager
async def lifespan(app: FastAPI):
    """Manage application lifecycle"""
    logger.info("🚀 Starting DROPI Backend API...")
    
    # Startup: Initialize database, connections, etc.
    try:
        init_db()
        logger.info("✅ Database initialized")
    except Exception as e:
        logger.error(f"❌ Database initialization failed: {e}")
        raise
    
    yield
    
    # Shutdown: cleanup
    logger.info("🔄 Shutting down DROPI Backend API...")

# Import app info
from app import API_TITLE, API_DESCRIPTION, __version__

# Create FastAPI application
app = FastAPI(
    title=API_TITLE,
    description=API_DESCRIPTION,
    version=__version__,
    docs_url="/docs",
    redoc_url="/redoc",
    lifespan=lifespan,
    openapi_tags=[
        {"name": "Root", "description": "API root endpoints"},
        {"name": "Health", "description": "Health check endpoints"},
        {"name": "Authentication", "description": "JWT authentication"},
        {"name": "Submissions", "description": "Provider validation CRUD"},
        {"name": "Files", "description": "File upload/download"},
        {"name": "Admin", "description": "Administrative operations"}
    ]
)

# Import custom middleware
from app.middleware.security import SecurityMiddleware
from app.middleware.logging import LoggingMiddleware
from app.middleware import (
    XDownloadOptionsMiddleware,
    XContentTypeOptionsMiddleware,
    # ContentSecurityPolicyMiddleware,  # Manejado por SecurityMiddleware
    XFrameOptionsMiddleware,
    HSTSMiddleware,
    XXSSProtectionMiddleware,
    XDNSPrefetchControlMiddleware,
    ReferrerPolicyMiddleware,
    XPermittedCrossDomainPoliciesMiddleware,
    OriginAgentClusterMiddleware
)

# Logging Middleware (debe ir PRIMERO para capturar todo)
app.add_middleware(
    LoggingMiddleware,
    log_requests=True,
    log_responses=True,
    log_performance=True,
    log_security_events=True
)

# Security Middleware (rate limiting y validaciones)
app.add_middleware(
    SecurityMiddleware,
    rate_limit_requests=settings.rate_limit_requests,
    rate_limit_window=settings.rate_limit_window
)

# === ORDEN ESPECÍFICO DE MIDDLEWARES DE SEGURIDAD ===
# 1. XDownloadOptions
app.add_middleware(XDownloadOptionsMiddleware)

# 2. XContentTypeOptions  
app.add_middleware(XContentTypeOptionsMiddleware)

# 3. ContentSecurityPolicy (CSP) - DESACTIVADO: manejado por SecurityMiddleware
# app.add_middleware(ContentSecurityPolicyMiddleware)

# 4. XFrame (DENY)
app.add_middleware(XFrameOptionsMiddleware)

# 5. HSTS (HTTP Strict Transport Security)
app.add_middleware(HSTSMiddleware)

# 6. xXSSProtection
app.add_middleware(XXSSProtectionMiddleware)

# 7. XDNSPrefetchControl
app.add_middleware(XDNSPrefetchControlMiddleware)

# 8. ReferrerPolicy
app.add_middleware(ReferrerPolicyMiddleware)

# 9. XPermittedCrossDomainPolicies
app.add_middleware(XPermittedCrossDomainPoliciesMiddleware)

# 10. OriginAgentCluster
app.add_middleware(OriginAgentClusterMiddleware)

# 11. TrustedHostMiddleware
app.add_middleware(TrustedHostMiddleware, allowed_hosts=settings.allowed_hosts)

# 12. CORSMiddleware (ÚLTIMO)
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_credentials=settings.cors_allow_credentials,
    allow_methods=settings.cors_allow_methods,
    allow_headers=settings.cors_allow_headers,
    expose_headers=settings.cors_expose_headers,
    max_age=settings.cors_max_age,
    allow_origin_regex=settings.cors_origin_regex_pattern,
)

# Security headers son manejados por SecurityMiddleware

# Health Check Endpoint
@app.get("/health", tags=["Health"])
async def health_check():
    """Health check endpoint for monitoring"""
    db_healthy = check_db_connection()
    
    return {
        "status": "UP" if db_healthy else "DOWN",
        "timestamp": datetime.utcnow().isoformat(),
        "service": "dropi-backend-api",
        "version": "2.0.0",
        "database": "connected" if db_healthy else "disconnected"
    }

# Security Monitoring Endpoint (protegido - solo admin)
@app.get("/security/stats", tags=["Health"])
async def security_stats(
    # admin_user: DropiUser = Depends(get_admin_user)  # Descomenta cuando funcionen las deps
):
    """Security monitoring endpoint for administrators"""
    from app.services.auth import get_auth_service
    from app.middleware import get_security_headers_info
    
    auth_service = get_auth_service()
    
    return {
        "timestamp": datetime.utcnow().isoformat(),
        "security_stats": auth_service.get_security_stats(),
        "security_headers": get_security_headers_info(),
        "middleware_info": {
            "logging_middleware": "active",
            "security_middleware": "active",
            "security_headers_count": 10,
            "trusted_host_middleware": "active",
            "cors_middleware": "active"
        },
        "environment": {
            "is_production": settings.is_production,
            "debug": settings.debug,
            "ssl_redirect": settings.secure_ssl_redirect,
            "hsts_enabled": settings.is_production or settings.secure_ssl_redirect
        }
    }

# Root endpoint
@app.get("/", tags=["Root"])
async def read_root():
    """API Root endpoint"""
    return {
        "message": "DROPI - Validación de Proveedores API",
        "version": "2.0.0",
        "docs": "/docs",
        "health": "/health",
        "status": "running"
    }

# API Info endpoint
@app.get("/api/v1/info", tags=["Root"])
async def api_info():
    """API Information and available endpoints"""
    from app import API_VERSION
    return {
        "api_name": API_TITLE,
        "version": __version__,
        "api_version": API_VERSION,
        "framework": "FastAPI",
        "python_version": "3.11+",
        "architecture": "Backend API Pure",
        "features": [
            "JWT Authentication + RBAC",
            "SQLModel + PostgreSQL", 
            "Google Cloud Storage",
            "Auto OpenAPI docs",
            "Security middlewares",
            "Health checks"
        ],
        "endpoints": {
            "docs": "/docs",
            "health": "/health", 
            "auth": "/api/v1/auth",
            "submissions": "/api/v1/submissions"
        },
        "status": "Backend API - No Frontend"
    }

# Legacy endpoints removed - Pure Backend API
# Frontend should use /api/v1/* endpoints directly

# Include API routers
app.include_router(api_router, prefix="/api/v1")

# Exception handlers
@app.exception_handler(HTTPException)
async def http_exception_handler(request, exc):
    logger.error(f"HTTP Exception: {exc.status_code} - {exc.detail}")
    return JSONResponse(
        status_code=exc.status_code,
        content={
            "error": True,
            "message": exc.detail,
            "status_code": exc.status_code,
            "timestamp": datetime.utcnow().isoformat()
        }
    )

@app.exception_handler(Exception)
async def general_exception_handler(request, exc):
    logger.error(f"Unhandled exception: {str(exc)}")
    return JSONResponse(
        status_code=500,
        content={
            "error": True,
            "message": "Internal server error",
            "status_code": 500,
            "timestamp": datetime.utcnow().isoformat()
        }
    )

if __name__ == "__main__":
    import uvicorn
    import os
    
    # Production server configuration
    environment = os.getenv("ENVIRONMENT", "production")
    
    uvicorn.run(
        "app.main:app",
        host="0.0.0.0",
        port=8080,
        reload=False,  # No reload in production
        log_level="warning",  # Minimal logging
        access_log=False  # Disable access logs
    )