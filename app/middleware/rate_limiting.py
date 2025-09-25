"""
Rate Limiting Middleware Específico para Endpoints Críticos - DROPI Backend
Implementa límites de tasa granulares para prevenir ataques de fuerza bruta
"""

import time
from typing import Dict, Any, Optional
from fastapi import Request, Response, HTTPException, status
from starlette.middleware.base import BaseHTTPMiddleware
from starlette.responses import JSONResponse
import asyncio
import hashlib
import json
import logging

from app.core.config import get_settings

# Importación opcional de Redis
try:
    import redis
    REDIS_AVAILABLE = True
except ImportError:
    REDIS_AVAILABLE = False

# Configure logging
rate_limit_logger = logging.getLogger("dropi.rate_limit")

class AdvancedRateLimitMiddleware(BaseHTTPMiddleware):
    """
    Middleware de rate limiting avanzado con límites específicos por endpoint
    """
    
    def __init__(self, app, **kwargs):
        super().__init__(app)
        self.settings = get_settings()
        
        # Configuración de límites por endpoint
        self.endpoint_limits = {
            # Endpoints de autenticación (más estrictos)
            "/api/v1/auth/login": {
                "requests": 5,      # 5 intentos
                "window": 300,      # en 5 minutos
                "block_duration": 900  # bloquear por 15 minutos
            },
            "/api/v1/auth/users": {
                "requests": 10,     # 10 creaciones
                "window": 3600,     # en 1 hora
                "block_duration": 3600
            },
            
            # Endpoints de upload (prevenir spam)
            "/api/v1/submissions/*/upload": {
                "requests": 20,     # 20 uploads
                "window": 3600,     # en 1 hora
                "block_duration": 1800
            },
            
            # Endpoint de búsqueda (prevenir scraping)
            "/api/v1/submissions": {
                "requests": 100,    # 100 búsquedas
                "window": 3600,     # en 1 hora  
                "block_duration": 300
            },
            
            # Límite general para otros endpoints
            "default": {
                "requests": 60,     # 60 requests
                "window": 60,       # en 1 minuto
                "block_duration": 60
            }
        }
        
        # Usar memoria interna si Redis no está disponible
        self.use_redis = False
        self.memory_store: Dict[str, Dict[str, Any]] = {}
        
        if REDIS_AVAILABLE:
            try:
                # Intentar conectar con Redis
                self.redis_client = redis.Redis(  # type: ignore
                    host='localhost', 
                    port=6379, 
                    db=0, 
                    decode_responses=True,
                    socket_timeout=1
                )
                self.redis_client.ping()
                self.use_redis = True
                rate_limit_logger.info("✅ Rate limiting usando Redis")
            except Exception as e:
                rate_limit_logger.warning(f"Redis no disponible, usando memoria: {e}")
                self.use_redis = False
        else:
            rate_limit_logger.info("Redis no instalado, usando memoria para rate limiting")
    
    def get_client_id(self, request: Request) -> str:
        """
        Obtener identificador único del cliente
        """
        # Obtener IP real considerando proxies
        forwarded_for = request.headers.get("X-Forwarded-For")
        real_ip = request.headers.get("X-Real-IP")
        client_ip = forwarded_for or real_ip or (request.client.host if request.client else "unknown")
        
        # Incluir User-Agent para mayor unicidad
        user_agent = request.headers.get("User-Agent", "")
        
        # Hash para privacidad
        client_data = f"{client_ip}:{user_agent}"
        return hashlib.md5(client_data.encode()).hexdigest()[:16]
    
    def get_endpoint_pattern(self, path: str) -> str:
        """
        Obtener patrón de endpoint para rate limiting
        """
        # Normalizar IDs numéricos a wildcards
        import re
        normalized_path = re.sub(r'/\d+', '/*', path)
        
        # Buscar coincidencia exacta primero
        if normalized_path in self.endpoint_limits:
            return normalized_path
        
        # Buscar coincidencias parciales
        for pattern in self.endpoint_limits.keys():
            if pattern != "default" and pattern in normalized_path:
                return pattern
        
        return "default"
    
    async def check_rate_limit(self, client_id: str, endpoint: str) -> Dict[str, Any]:
        """
        Verificar límite de tasa para cliente y endpoint
        """
        limits = self.endpoint_limits.get(endpoint, self.endpoint_limits["default"])
        current_time = int(time.time())
        
        if self.use_redis:
            return await self._check_redis_limit(client_id, endpoint, limits, current_time)
        else:
            return self._check_memory_limit(client_id, endpoint, limits, current_time)
    
    async def _check_redis_limit(self, client_id: str, endpoint: str, limits: Dict, current_time: int) -> Dict[str, Any]:
        """
        Verificar límite usando Redis
        """
        key = f"rate_limit:{client_id}:{endpoint}"
        window = limits["window"]
        max_requests = limits["requests"]
        
        try:
            # Usar pipeline para operaciones atómicas
            pipe = self.redis_client.pipeline()
            
            # Obtener número actual de requests en la ventana
            pipe.zremrangebyscore(key, 0, current_time - window)
            pipe.zcard(key)
            pipe.zadd(key, {str(current_time): current_time})
            pipe.expire(key, window)
            
            results = pipe.execute()
            current_requests = results[1] + 1  # +1 por el request actual
            
            if current_requests > max_requests:
                # Cliente excedió límite
                block_key = f"rate_limit_block:{client_id}:{endpoint}"
                self.redis_client.setex(block_key, limits["block_duration"], "blocked")
                
                return {
                    "allowed": False,
                    "current_requests": current_requests,
                    "limit": max_requests,
                    "window": window,
                    "retry_after": limits["block_duration"]
                }
            
            return {
                "allowed": True,
                "current_requests": current_requests,
                "limit": max_requests,
                "window": window,
                "retry_after": 0
            }
            
        except Exception as e:
            rate_limit_logger.error(f"Error en Redis rate limiting: {e}")
            # Fallback a permitir el request
            return {"allowed": True, "current_requests": 0, "limit": max_requests, "window": window, "retry_after": 0}
    
    def _check_memory_limit(self, client_id: str, endpoint: str, limits: Dict, current_time: int) -> Dict[str, Any]:
        """
        Verificar límite usando memoria interna
        """
        key = f"{client_id}:{endpoint}"
        window = limits["window"]
        max_requests = limits["requests"]
        
        # Limpiar requests antiguos
        if key in self.memory_store:
            self.memory_store[key]["requests"] = [
                req_time for req_time in self.memory_store[key]["requests"]
                if current_time - req_time < window
            ]
        else:
            self.memory_store[key] = {"requests": [], "blocked_until": 0}
        
        # Verificar si está bloqueado
        if current_time < self.memory_store[key]["blocked_until"]:
            return {
                "allowed": False,
                "current_requests": len(self.memory_store[key]["requests"]),
                "limit": max_requests,
                "window": window,
                "retry_after": self.memory_store[key]["blocked_until"] - current_time
            }
        
        # Agregar request actual
        self.memory_store[key]["requests"].append(current_time)
        current_requests = len(self.memory_store[key]["requests"])
        
        if current_requests > max_requests:
            # Bloquear cliente
            self.memory_store[key]["blocked_until"] = current_time + limits["block_duration"]
            
            return {
                "allowed": False,
                "current_requests": current_requests,
                "limit": max_requests,
                "window": window,
                "retry_after": limits["block_duration"]
            }
        
        return {
            "allowed": True,
            "current_requests": current_requests,
            "limit": max_requests,
            "window": window,
            "retry_after": 0
        }
    
    async def dispatch(self, request: Request, call_next):
        """
        Procesar request con rate limiting
        """
        # Obtener identificadores
        client_id = self.get_client_id(request)
        endpoint_pattern = self.get_endpoint_pattern(request.url.path)
        
        # Verificar límite de tasa
        rate_check = await self.check_rate_limit(client_id, endpoint_pattern)
        
        if not rate_check["allowed"]:
            # Log del intento bloqueado
            rate_limit_logger.warning(
                f"Rate limit exceeded - Client: {client_id[:8]}..., "
                f"Endpoint: {endpoint_pattern}, "
                f"Requests: {rate_check['current_requests']}/{rate_check['limit']}, "
                f"Retry after: {rate_check['retry_after']}s"
            )
            
            # Retornar error 429
            return JSONResponse(
                status_code=status.HTTP_429_TOO_MANY_REQUESTS,
                content={
                    "error": "Rate limit exceeded",
                    "message": "Too many requests. Please try again later.",
                    "retry_after": rate_check["retry_after"],
                    "limit": rate_check["limit"],
                    "window": rate_check["window"]
                },
                headers={
                    "Retry-After": str(rate_check["retry_after"]),
                    "X-RateLimit-Limit": str(rate_check["limit"]),
                    "X-RateLimit-Remaining": str(max(0, rate_check["limit"] - rate_check["current_requests"])),
                    "X-RateLimit-Reset": str(int(time.time()) + rate_check["window"])
                }
            )
        
        # Procesar request
        response = await call_next(request)
        
        # Agregar headers informativos
        response.headers["X-RateLimit-Limit"] = str(rate_check["limit"])
        response.headers["X-RateLimit-Remaining"] = str(max(0, rate_check["limit"] - rate_check["current_requests"]))
        response.headers["X-RateLimit-Reset"] = str(int(time.time()) + rate_check["window"])
        
        return response
    
    def get_stats(self) -> Dict[str, Any]:
        """
        Obtener estadísticas de rate limiting
        """
        if self.use_redis:
            try:
                # Contar keys activos en Redis
                active_clients = len(list(self.redis_client.keys("rate_limit:*")))  # type: ignore
                blocked_clients = len(list(self.redis_client.keys("rate_limit_block:*")))  # type: ignore
                
                return {
                    "storage": "redis",
                    "active_clients": active_clients,
                    "blocked_clients": blocked_clients,
                    "endpoints_monitored": len(self.endpoint_limits)
                }
            except:
                pass
        
        # Stats de memoria
        active_clients = len(self.memory_store)
        blocked_clients = sum(1 for data in self.memory_store.values() 
                             if data.get("blocked_until", 0) > time.time())
        
        return {
            "storage": "memory",
            "active_clients": active_clients,
            "blocked_clients": blocked_clients,
            "endpoints_monitored": len(self.endpoint_limits)
        }