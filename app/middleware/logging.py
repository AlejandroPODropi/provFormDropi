"""
Logging Middleware para FastAPI
Implementa logging detallado de requests/responses para auditoría y monitoreo
"""

import time
import json
import uuid
from typing import Dict, Any, Optional
from fastapi import Request, Response
from starlette.middleware.base import BaseHTTPMiddleware
from datetime import datetime
import logging
import asyncio
from urllib.parse import parse_qs

from app.core.config import get_settings

# Configure logging for production
logging.basicConfig(
    level=logging.WARNING,  # Only warnings and errors in production
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)
security_logger = logging.getLogger("dropi.security")
api_logger = logging.getLogger("dropi.api")
performance_logger = logging.getLogger("dropi.performance")


class LoggingMiddleware(BaseHTTPMiddleware):
    """
    Middleware de logging con:
    - Request/Response logging detallado
    - Performance monitoring
    - Security event logging
    - Error tracking
    - User activity audit trail
    """
    
    def __init__(self, app, **kwargs):
        super().__init__(app)
        self.settings = get_settings()
        
        # Logging configuration - Production mode (minimal logging)
        self.log_requests = kwargs.get('log_requests', False)
        self.log_responses = kwargs.get('log_responses', False) 
        self.log_performance = kwargs.get('log_performance', True)
        self.log_security_events = kwargs.get('log_security_events', True)
        
        # Sensitive data patterns (don't log these)
        self.sensitive_headers = {
            'authorization', 'cookie', 'x-api-key', 
            'x-auth-token', 'x-csrf-token'
        }
        self.sensitive_fields = {
            'password', 'token', 'secret', 'key', 
            'authorization', 'auth', 'credential'
        }
        
        # Paths to exclude from detailed logging
        self.excluded_paths = {'/health', '/docs', '/openapi.json', '/favicon.ico'}
        
    async def dispatch(self, request: Request, call_next):
        """Main middleware logic"""
        start_time = time.time()
        
        # Generate request ID for tracing
        request_id = str(uuid.uuid4())
        
        # Extract request info
        client_ip = self._get_client_ip(request)
        user_agent = request.headers.get("user-agent", "")
        
        # Log request if enabled
        if self.log_requests and request.url.path not in self.excluded_paths:
            await self._log_request(request, request_id, client_ip, user_agent)
        
        # Process request
        try:
            response = await call_next(request)
            
            # Calculate processing time
            process_time = time.time() - start_time
            
            # Log response if enabled
            if self.log_responses and request.url.path not in self.excluded_paths:
                await self._log_response(
                    request, response, request_id, 
                    process_time, client_ip
                )
            
            # Log performance metrics
            if self.log_performance:
                self._log_performance(request, process_time, response.status_code)
            
            # Add request ID to response headers
            response.headers["X-Request-ID"] = request_id
            
            return response
            
        except Exception as e:
            # Log error
            process_time = time.time() - start_time
            self._log_error(request, e, request_id, process_time, client_ip)
            raise
    
    def _get_client_ip(self, request: Request) -> str:
        """Extract client IP from request"""
        forwarded_for = request.headers.get("X-Forwarded-For")
        if forwarded_for:
            return forwarded_for.split(",")[0].strip()
        
        real_ip = request.headers.get("X-Real-IP")
        if real_ip:
            return real_ip
        
        return request.client.host if request.client else "unknown"
    
    async def _log_request(
        self, 
        request: Request, 
        request_id: str, 
        client_ip: str, 
        user_agent: str
    ):
        """Log incoming request details"""
        
        # Basic request info
        request_info = {
            "request_id": request_id,
            "timestamp": datetime.utcnow().isoformat(),
            "method": request.method,
            "url": str(request.url),
            "path": request.url.path,
            "client_ip": client_ip,
            "user_agent": user_agent,
            "headers": self._sanitize_headers(dict(request.headers)),
            "query_params": dict(request.query_params) if request.query_params else {}
        }
        
        # Log request body for POST/PUT/PATCH (with size limit)
        if request.method in ["POST", "PUT", "PATCH"]:
            try:
                body = await request.body()
                if body and len(body) < 10000:  # Log only if < 10KB
                    content_type = request.headers.get("content-type", "")
                    if "application/json" in content_type:
                        try:
                            body_json = json.loads(body.decode())
                            request_info["body"] = self._sanitize_json(body_json)
                        except json.JSONDecodeError:
                            request_info["body"] = body.decode()[:1000] + "..." if len(body) > 1000 else body.decode()
                    else:
                        request_info["body_size"] = len(body)
                        request_info["content_type"] = content_type
            except Exception as e:
                request_info["body_error"] = str(e)
        
        api_logger.debug(
            "Incoming request",
            extra={
                "event_type": "request",
                "request_data": request_info
            }
        )
    
    async def _log_response(
        self, 
        request: Request, 
        response: Response, 
        request_id: str, 
        process_time: float, 
        client_ip: str
    ):
        """Log response details"""
        
        response_info = {
            "request_id": request_id,
            "timestamp": datetime.utcnow().isoformat(),
            "method": request.method,
            "path": request.url.path,
            "status_code": response.status_code,
            "process_time": round(process_time, 4),
            "client_ip": client_ip,
            "response_headers": self._sanitize_headers(dict(response.headers))
        }
        
        # Log security events
        if self.log_security_events:
            if response.status_code == 401:
                security_logger.warning(
                    f"UNAUTHORIZED ACCESS: {request.method} {request.url.path}",
                    extra={"security_event": response_info}
                )
            elif response.status_code == 403:
                security_logger.warning(
                    f"FORBIDDEN ACCESS: {request.method} {request.url.path}",
                    extra={"security_event": response_info}
                )
            elif response.status_code == 429:
                security_logger.warning(
                    f"RATE LIMIT EXCEEDED: {client_ip}",
                    extra={"security_event": response_info}
                )
        
        # Determine log level based on status code (only log errors in production)
        if 200 <= response.status_code < 300:
            # Success responses - only debug level in production
            pass
        elif 400 <= response.status_code < 500:
            api_logger.warning(
                f"CLIENT ERROR {response.status_code} {request.method} {request.url.path}",
                extra={"response_data": response_info}
            )
        else:
            api_logger.error(
                f"SERVER ERROR {response.status_code} {request.method} {request.url.path}",
                extra={"response_data": response_info}
            )
    
    def _log_performance(self, request: Request, process_time: float, status_code: int):
        """Log performance metrics"""
        
        performance_info = {
            "timestamp": datetime.utcnow().isoformat(),
            "method": request.method,
            "path": request.url.path,
            "process_time": round(process_time, 4),
            "status_code": status_code
        }
        
        # Log slow requests (>2 seconds)
        if process_time > 2.0:
            performance_logger.warning(
                f"SLOW REQUEST: {request.method} {request.url.path} took {process_time:.2f}s",
                extra={"performance_data": performance_info}
            )
        # Only log very slow requests in production
        # Removed moderate request logging for production
    
    def _log_error(
        self, 
        request: Request, 
        error: Exception, 
        request_id: str, 
        process_time: float, 
        client_ip: str
    ):
        """Log error details"""
        
        error_info = {
            "request_id": request_id,
            "timestamp": datetime.utcnow().isoformat(),
            "method": request.method,
            "path": request.url.path,
            "client_ip": client_ip,
            "error_type": type(error).__name__,
            "error_message": str(error),
            "process_time": round(process_time, 4)
        }
        
        logger.error(
            f"REQUEST ERROR: {request.method} {request.url.path} - {type(error).__name__}: {error}",
            extra={"error_data": error_info}
        )
    
    def _sanitize_headers(self, headers: Dict[str, Any]) -> Dict[str, Any]:
        """Remove sensitive information from headers"""
        sanitized = {}
        for key, value in headers.items():
            if key.lower() in self.sensitive_headers:
                sanitized[key] = "[REDACTED]"
            else:
                sanitized[key] = value
        return sanitized
    
    def _sanitize_json(self, data: Any) -> Any:
        """Remove sensitive information from JSON data"""
        if isinstance(data, dict):
            sanitized = {}
            for key, value in data.items():
                if any(sensitive in key.lower() for sensitive in self.sensitive_fields):
                    sanitized[key] = "[REDACTED]"
                elif isinstance(value, (dict, list)):
                    sanitized[key] = self._sanitize_json(value)
                else:
                    sanitized[key] = value
            return sanitized
        elif isinstance(data, list):
            return [self._sanitize_json(item) for item in data]
        else:
            return data
    
    def get_stats(self) -> Dict[str, Any]:
        """Get middleware statistics (for monitoring endpoint)"""
        return {
            "middleware": "LoggingMiddleware",
            "log_requests": self.log_requests,
            "log_responses": self.log_responses,
            "log_performance": self.log_performance,
            "log_security_events": self.log_security_events,
            "excluded_paths": list(self.excluded_paths)
        }