"""
Middlewares de Seguridad Específicos para DROPI Backend
Implementa el orden específico de middlewares de seguridad siguiendo las mejores prácticas
"""

from typing import Dict, List, Optional, Any
from fastapi import Request, Response
from starlette.middleware.base import BaseHTTPMiddleware
from starlette.responses import Response as StarletteResponse
from datetime import datetime
import logging

from app.core.config import get_settings

# Configure logging
security_logger = logging.getLogger("dropi.security")


class XDownloadOptionsMiddleware(BaseHTTPMiddleware):
    """
    1. XDownloadOptions - Previene la ejecución automática de descargas
    """
    
    def __init__(self, app, **kwargs):
        super().__init__(app)
        self.settings = get_settings()
        
    async def dispatch(self, request: Request, call_next):
        response = await call_next(request)
        response.headers["X-Download-Options"] = self.settings.x_download_options
        return response


class XContentTypeOptionsMiddleware(BaseHTTPMiddleware):
    """
    2. XContentTypeOptions - Previene MIME type sniffing
    """
    
    def __init__(self, app, **kwargs):
        super().__init__(app)
        self.settings = get_settings()
        
    async def dispatch(self, request: Request, call_next):
        response = await call_next(request)
        response.headers["X-Content-Type-Options"] = self.settings.x_content_type_options
        return response


class ContentSecurityPolicyMiddleware(BaseHTTPMiddleware):
    """
    3. ContentSecurityPolicy - Configuración detallada de CSP segura
    """
    
    def __init__(self, app, **kwargs):
        super().__init__(app)
        self.settings = get_settings()
        
    async def dispatch(self, request: Request, call_next):
        response = await call_next(request)
        
        # Usar CSP segura en lugar de la configuración actual
        try:
            from app.security.csp_config import get_csp_for_environment, SecureCSPConfig
            
            # Obtener CSP segura según el entorno
            secure_csp = get_csp_for_environment()
            csp_header = SecureCSPConfig.generate_csp_header(secure_csp)
            
            # Aplicar CSP principal
            response.headers["Content-Security-Policy"] = csp_header
            
            # En desarrollo, también agregar report-only para monitoreo
            if self.settings.is_development:
                response.headers["Content-Security-Policy-Report-Only"] = csp_header
            
            # Log de advertencias de seguridad
            warnings = SecureCSPConfig.validate_csp_config(secure_csp)
            if warnings:
                security_logger.warning(f"CSP warnings: {', '.join(warnings)}")
        
        except ImportError:
            # Fallback a configuración original si hay problemas
            csp_policy = self.settings.csp_policy
            csp_directives = []
            
            for directive, sources in csp_policy.items():
                if sources:
                    sources_str = " ".join(sources)
                    csp_directives.append(f"{directive} {sources_str}")
            
            if csp_directives:
                csp_header = "; ".join(csp_directives)
                response.headers["Content-Security-Policy"] = csp_header
                
                # Also add report-only version for monitoring in development
                if self.settings.is_development:
                    response.headers["Content-Security-Policy-Report-Only"] = csp_header
        
        return response


class XFrameOptionsMiddleware(BaseHTTPMiddleware):
    """
    4. XFrame - Previene clickjacking
    """
    
    def __init__(self, app, **kwargs):
        super().__init__(app)
        self.settings = get_settings()
        
    async def dispatch(self, request: Request, call_next):
        response = await call_next(request)
        response.headers["X-Frame-Options"] = self.settings.x_frame_options
        return response


class HSTSMiddleware(BaseHTTPMiddleware):
    """
    5. HSTS - HTTP Strict Transport Security
    """
    
    def __init__(self, app, **kwargs):
        super().__init__(app)
        self.settings = get_settings()
        
    async def dispatch(self, request: Request, call_next):
        response = await call_next(request)
        
        # Only add HSTS in production or if explicitly enabled
        if self.settings.is_production or self.settings.secure_ssl_redirect:
            hsts_parts = [f"max-age={self.settings.secure_hsts_seconds}"]
            
            if self.settings.secure_hsts_include_subdomains:
                hsts_parts.append("includeSubDomains")
            
            if self.settings.secure_hsts_preload:
                hsts_parts.append("preload")
            
            hsts_value = "; ".join(hsts_parts)
            response.headers["Strict-Transport-Security"] = hsts_value
        
        return response


class XXSSProtectionMiddleware(BaseHTTPMiddleware):
    """
    6. xXSSProtection - Protección XSS legacy browsers
    """
    
    def __init__(self, app, **kwargs):
        super().__init__(app)
        self.settings = get_settings()
        
    async def dispatch(self, request: Request, call_next):
        response = await call_next(request)
        response.headers["X-XSS-Protection"] = self.settings.x_xss_protection
        return response


class XDNSPrefetchControlMiddleware(BaseHTTPMiddleware):
    """
    7. XDNSPrefetchControl - Control de DNS prefetch
    """
    
    def __init__(self, app, **kwargs):
        super().__init__(app)
        self.settings = get_settings()
        
    async def dispatch(self, request: Request, call_next):
        response = await call_next(request)
        response.headers["X-DNS-Prefetch-Control"] = self.settings.x_dns_prefetch_control
        return response


class ReferrerPolicyMiddleware(BaseHTTPMiddleware):
    """
    8. ReferrerPolicy - Control de información de referrer
    """
    
    def __init__(self, app, **kwargs):
        super().__init__(app)
        self.settings = get_settings()
        
    async def dispatch(self, request: Request, call_next):
        response = await call_next(request)
        response.headers["Referrer-Policy"] = self.settings.referrer_policy
        return response


class XPermittedCrossDomainPoliciesMiddleware(BaseHTTPMiddleware):
    """
    9. XPermittedCrossDomainPolicies - Control de políticas cross-domain
    """
    
    def __init__(self, app, **kwargs):
        super().__init__(app)
        self.settings = get_settings()
        
    async def dispatch(self, request: Request, call_next):
        response = await call_next(request)
        response.headers["X-Permitted-Cross-Domain-Policies"] = self.settings.x_permitted_cross_domain_policies
        return response


class OriginAgentClusterMiddleware(BaseHTTPMiddleware):
    """
    10. OriginAgentCluster - Control de clustering de agentes por origen
    """
    
    def __init__(self, app, **kwargs):
        super().__init__(app)
        self.settings = get_settings()
        
    async def dispatch(self, request: Request, call_next):
        response = await call_next(request)
        response.headers["Origin-Agent-Cluster"] = self.settings.origin_agent_cluster
        return response


# Lista de todos los middlewares de seguridad en orden (sin WebSocket)
SECURITY_MIDDLEWARES = [
    XDownloadOptionsMiddleware,       # 1  
    XContentTypeOptionsMiddleware,    # 2
    ContentSecurityPolicyMiddleware,  # 3
    XFrameOptionsMiddleware,          # 4
    HSTSMiddleware,                   # 5
    XXSSProtectionMiddleware,         # 6
    XDNSPrefetchControlMiddleware,    # 7
    ReferrerPolicyMiddleware,         # 8
    XPermittedCrossDomainPoliciesMiddleware,  # 9
    OriginAgentClusterMiddleware,     # 10
    # TrustedHostMiddleware será añadido como #11 en main.py
    # CORSMiddleware será añadido como #12 en main.py
]


def get_security_headers_info() -> Dict[str, Any]:
    """Get information about all security headers for monitoring"""
    settings = get_settings()
    
    return {
        "websocket_security": "enabled",
        "x_download_options": settings.x_download_options,
        "x_content_type_options": settings.x_content_type_options,
        "content_security_policy": "enabled",
        "x_frame_options": settings.x_frame_options,
        "hsts": "enabled" if settings.is_production else "disabled",
        "x_xss_protection": settings.x_xss_protection,
        "x_dns_prefetch_control": settings.x_dns_prefetch_control,
        "referrer_policy": settings.referrer_policy,
        "x_permitted_cross_domain_policies": settings.x_permitted_cross_domain_policies,
        "origin_agent_cluster": settings.origin_agent_cluster,
        "middleware_count": len(SECURITY_MIDDLEWARES) + 2,  # +2 for TrustedHost and CORS
        "order": [
            "XDownloadOptionsMiddleware", 
            "XContentTypeOptionsMiddleware",
            "ContentSecurityPolicyMiddleware",
            "XFrameOptionsMiddleware",
            "HSTSMiddleware",
            "XXSSProtectionMiddleware",
            "XDNSPrefetchControlMiddleware",
            "ReferrerPolicyMiddleware",
            "XPermittedCrossDomainPoliciesMiddleware",
            "OriginAgentClusterMiddleware",
            "TrustedHostMiddleware",
            "CORSMiddleware"
        ]
    }