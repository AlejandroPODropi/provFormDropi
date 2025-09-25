"""
Security Middleware para FastAPI
Implementa rate limiting,        # Security headers (CSP dinámico se maneja en _add_security_headers)
        self.security_headers = {
            "X-Content-Type-Options": "nosniff",
            "X-Frame-Op        # Dynamic CSP - ajustado para Swagger UI
        if request_path in ["/docs", "/redoc"] or request_path.startswith("/docs"):
            # CSP específico para documentación (permite inline styles para Swagger)
            response.headers["Content-Security-Policy"] = (
                "default-src 'self'; "
                "script-src 'self' 'unsafe-inline' https://cdn.jsdelivr.net https://unpkg.com; "
                "style-src 'self' 'unsafe-inline' https://fonts.googleapis.com https://cdn.jsdelivr.net; "
                "img-src 'self' data: https: blob:; "
                "font-src 'self' https://fonts.gstatic.com; "
                "connect-src 'self'; "
                "worker-src 'self' blob:; "
                "frame-ancestors 'none'; "
                "object-src 'none'; "
                "base-uri 'self';"
            ), 
            "X-XSS-Protection": "1; mode=block",
            "Strict-Transport-Security": "max-age=31536000; includeSubDomains; preload",
            "Referrer-Policy": "strict-origin-when-cross-origin",
            "Permissions-Policy": "geolocation=(), microphone=(), camera=()",
            "X-Permitted-Cross-Domain-Policies": "none",
            "Cross-Origin-Embedder-Policy": "require-corp",
            "Cross-Origin-Opener-Policy": "same-origin",
            "Cross-Origin-Resource-Policy": "cross-origin"
        }e requests y security headers mejorados
"""

import time
import json
from typing import Dict, Optional, Set
from collections import defaultdict, deque
from fastapi import Request, Response, HTTPException, status
from fastapi.security import HTTPBearer
from starlette.middleware.base import BaseHTTPMiddleware
from starlette.responses import JSONResponse
from datetime import datetime, timedelta
import re
import asyncio

from app.core.config import get_settings


class RateLimitData:
    """Datos para rate limiting por IP"""
    def __init__(self, requests_per_minute: int = 60):
        self.requests_per_minute = requests_per_minute
        self.requests: deque = deque()
        self.blocked_until: Optional[datetime] = None


class SecurityMiddleware(BaseHTTPMiddleware):
    """
    Middleware de seguridad avanzado con:
    - Rate limiting por IP
    - Validación de requests maliciosos  
    - Security headers mejorados
    - Protección contra ataques comunes
    """
    
    def __init__(self, app, **kwargs):
        super().__init__(app)
        self.settings = get_settings()
        
        # Rate limiting configuration
        self.rate_limit_requests = kwargs.get('rate_limit_requests', 100)
        self.rate_limit_window = kwargs.get('rate_limit_window', 3600)  # 1 hour
        self.rate_limit_data: Dict[str, RateLimitData] = defaultdict(
            lambda: RateLimitData(self.rate_limit_requests)
        )
        
        # Security patterns
        self.suspicious_patterns = [
            r'<script[^>]*>.*?</script>',  # XSS
            r'union\s+select',  # SQL Injection
            r'drop\s+table',   # SQL Injection
            r'\.\./.*\.\./.*', # Directory traversal
            r'eval\s*\(',      # Code injection
            r'exec\s*\(',      # Code execution
        ]
        self.compiled_patterns = [re.compile(pattern, re.IGNORECASE) for pattern in self.suspicious_patterns]
        
        # Blocked IPs (en memoria, en producción usar Redis/DB)
        self.blocked_ips: Set[str] = set()
        
        # Security headers (CSP is handled dynamically)
        self.security_headers = {
            "X-Content-Type-Options": "nosniff",
            "X-Frame-Options": "DENY", 
            "X-XSS-Protection": "1; mode=block",
            "Strict-Transport-Security": "max-age=31536000; includeSubDomains; preload",
            "Referrer-Policy": "strict-origin-when-cross-origin",
            "Permissions-Policy": "geolocation=(), microphone=(), camera=()",
            "X-Permitted-Cross-Domain-Policies": "none",
            "Cross-Origin-Embedder-Policy": "require-corp",
            "Cross-Origin-Opener-Policy": "same-origin",
            "Cross-Origin-Resource-Policy": "cross-origin"
        }
        
        # Trusted paths (no rate limit)
        self.trusted_paths = {"/health", "/", "/docs", "/openapi.json"}
        
    async def dispatch(self, request: Request, call_next):
        """Main middleware logic"""
        start_time = time.time()
        
        # Get client IP
        client_ip = self._get_client_ip(request)
        
        # Check if IP is blocked
        if client_ip in self.blocked_ips:
            return JSONResponse(
                status_code=status.HTTP_429_TOO_MANY_REQUESTS,
                content={"error": "IP blocked due to suspicious activity"}
            )
        
        # Skip rate limiting for trusted paths
        if request.url.path not in self.trusted_paths:
            # Check rate limit
            if not self._check_rate_limit(client_ip):
                return JSONResponse(
                    status_code=status.HTTP_429_TOO_MANY_REQUESTS,
                    content={
                        "error": "Rate limit exceeded",
                        "retry_after": 60,
                        "limit": self.rate_limit_requests
                    }
                )
        
        # Security validation
        security_check = await self._security_validation(request)
        if security_check:
            return security_check
        
        # Process request
        try:
            response = await call_next(request)
        except Exception as e:
            # Log error but don't expose internals
            return JSONResponse(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                content={"error": "Internal server error"}
            )
        
        # Add security headers with dynamic CSP
        self._add_security_headers(response, request.url.path)
        
        # Add performance headers
        process_time = time.time() - start_time
        response.headers["X-Process-Time"] = str(process_time)
        
        return response
    
    def _get_client_ip(self, request: Request) -> str:
        """Extract client IP from request"""
        # Check for forwarded headers (proxy/load balancer)
        forwarded_for = request.headers.get("X-Forwarded-For")
        if forwarded_for:
            return forwarded_for.split(",")[0].strip()
        
        real_ip = request.headers.get("X-Real-IP")
        if real_ip:
            return real_ip
        
        # Fallback to direct connection
        return request.client.host if request.client else "unknown"
    
    def _check_rate_limit(self, client_ip: str) -> bool:
        """Check if client IP exceeds rate limit"""
        now = datetime.utcnow()
        rate_data = self.rate_limit_data[client_ip]
        
        # Check if currently blocked
        if rate_data.blocked_until and now < rate_data.blocked_until:
            return False
        
        # Clean old requests (older than 1 minute)
        cutoff_time = now - timedelta(minutes=1)
        while rate_data.requests and rate_data.requests[0] < cutoff_time:
            rate_data.requests.popleft()
        
        # Check current request count
        if len(rate_data.requests) >= self.rate_limit_requests:
            # Block IP for 5 minutes
            rate_data.blocked_until = now + timedelta(minutes=5)
            return False
        
        # Add current request
        rate_data.requests.append(now)
        return True
    
    async def _security_validation(self, request: Request) -> Optional[JSONResponse]:
        """Validate request for security threats"""
        
        # Check request size (prevent large payload attacks)
        content_length = request.headers.get("content-length")
        if content_length and int(content_length) > 16 * 1024 * 1024:  # 16MB limit
            return JSONResponse(
                status_code=status.HTTP_413_REQUEST_ENTITY_TOO_LARGE,
                content={"error": "Request too large"}
            )
        
        # Validate URL and query parameters
        full_url = str(request.url)
        for pattern in self.compiled_patterns:
            if pattern.search(full_url):
                client_ip = self._get_client_ip(request)
                self.blocked_ips.add(client_ip)  # Block suspicious IPs
                return JSONResponse(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    content={"error": "Malicious request detected"}
                )
        
        # Validate headers
        user_agent = request.headers.get("user-agent", "")
        if not user_agent or len(user_agent) < 3:
            return JSONResponse(
                status_code=status.HTTP_400_BAD_REQUEST,
                content={"error": "Invalid user agent"}
            )
        
        # Check for common attack headers
        dangerous_headers = ["x-forwarded-host", "x-original-url", "x-rewrite-url"]
        for header in dangerous_headers:
            if header in request.headers:
                return JSONResponse(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    content={"error": "Dangerous header detected"}
                )
        
        # Validate body if present (for POST/PUT requests)
        if request.method in ["POST", "PUT", "PATCH"]:
            try:
                # Read body safely
                body = await request.body()
                if body:
                    body_str = body.decode('utf-8', errors='ignore')
                    for pattern in self.compiled_patterns:
                        if pattern.search(body_str):
                            client_ip = self._get_client_ip(request)
                            self.blocked_ips.add(client_ip)
                            return JSONResponse(
                                status_code=status.HTTP_400_BAD_REQUEST,
                                content={"error": "Malicious content detected"}
                            )
            except Exception:
                # If can't decode body, it might be binary (file upload)
                pass
        
        return None
    
    def _add_security_headers(self, response: Response, request_path: str = ""):
        """Add security headers to response with secure CSP"""
        for header, value in self.security_headers.items():
            response.headers[header] = value
        
        # Dynamic CSP based on environment configuration
        settings = get_settings()  # Get fresh settings with dynamic config
        csp_parts = []
        
        # Build CSP from settings
        csp_parts.append(f"default-src {' '.join(settings.csp_default_src)}")
        csp_parts.append(f"script-src {' '.join(settings.csp_script_src)}")
        csp_parts.append(f"style-src {' '.join(settings.csp_style_src)}")
        csp_parts.append(f"img-src {' '.join(settings.csp_img_src)}")
        csp_parts.append(f"font-src {' '.join(settings.csp_font_src)}")
        csp_parts.append(f"connect-src {' '.join(settings.csp_connect_src)}")
        csp_parts.append(f"frame-src {' '.join(settings.csp_frame_src)}")
        csp_parts.append(f"frame-ancestors {' '.join(settings.csp_frame_ancestors)}")
        csp_parts.append(f"form-action {' '.join(settings.csp_form_action)}")
        csp_parts.append("object-src 'none'")
        csp_parts.append("base-uri 'self'")
        
        response.headers["Content-Security-Policy"] = "; ".join(csp_parts) + ";"
        
        # Add API-specific headers
        response.headers["X-API-Version"] = "2.0.0"
        response.headers["X-Powered-By"] = ""  # Hide server info
        
        # CORS headers (will be overridden by CORSMiddleware if present)
        if self.settings.environment == "development":
            response.headers["Access-Control-Allow-Origin"] = "*"
        
    def get_blocked_ips(self) -> Set[str]:
        """Get currently blocked IPs (for monitoring)"""
        return self.blocked_ips.copy()
    
    def unblock_ip(self, ip: str) -> bool:
        """Manually unblock an IP (for admin)"""
        if ip in self.blocked_ips:
            self.blocked_ips.remove(ip)
            return True
        return False
    
    def get_rate_limit_status(self, ip: str) -> Dict:
        """Get rate limit status for IP (for monitoring)"""
        rate_data = self.rate_limit_data.get(ip)
        if not rate_data:
            return {"requests": 0, "blocked": False}
        
        now = datetime.utcnow()
        return {
            "requests": len(rate_data.requests),
            "blocked": rate_data.blocked_until is not None and now < rate_data.blocked_until,
            "blocked_until": rate_data.blocked_until.isoformat() if rate_data.blocked_until else None
        }