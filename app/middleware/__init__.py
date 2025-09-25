"""
Middleware package for FastAPI application
"""

from .security import SecurityMiddleware
from .logging import LoggingMiddleware
from .security_headers import (
    XDownloadOptionsMiddleware,
    XContentTypeOptionsMiddleware,
    ContentSecurityPolicyMiddleware,
    XFrameOptionsMiddleware,
    HSTSMiddleware,
    XXSSProtectionMiddleware,
    XDNSPrefetchControlMiddleware,
    ReferrerPolicyMiddleware,
    XPermittedCrossDomainPoliciesMiddleware,
    OriginAgentClusterMiddleware,
    SECURITY_MIDDLEWARES,
    get_security_headers_info
)

__all__ = [
    "SecurityMiddleware", 
    "LoggingMiddleware",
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
    "SECURITY_MIDDLEWARES",
    "get_security_headers_info"
]