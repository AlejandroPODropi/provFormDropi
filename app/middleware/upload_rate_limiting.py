"""
Rate Limiting Específico para File Uploads
Middleware para controlar la velocidad de subida de archivos
"""

import time
import logging
from collections import defaultdict
from typing import Dict, Optional
from datetime import datetime, timedelta
from fastapi import Request, Response, HTTPException
from fastapi.responses import JSONResponse

logger = logging.getLogger(__name__)

class UploadRateLimiter:
    """
    Rate limiter específico para operaciones de subida de archivos
    """
    
    def __init__(self):
        # Almacén en memoria para tracking
        self._client_uploads: Dict[str, Dict] = defaultdict(dict)
        self._global_stats = {
            'total_uploads_today': 0,
            'last_reset': datetime.now().date(),
            'concurrent_uploads': 0,
            'bandwidth_usage_mb': 0
        }
        
        # Configuraciones de límites
        self.LIMITS = {
            # Por cliente/IP
            'files_per_minute': 5,      # 5 archivos por minuto por IP
            'files_per_hour': 50,       # 50 archivos por hora por IP  
            'files_per_day': 200,       # 200 archivos por día por IP
            'mb_per_minute': 100,       # 100MB por minuto por IP
            'mb_per_hour': 500,         # 500MB por hora por IP
            
            # Globales  
            'max_concurrent_uploads': 10,  # Máximo uploads simultáneos
            'global_mb_per_minute': 1000,  # 1GB por minuto global
            'global_files_per_minute': 100  # 100 archivos por minuto global
        }
    
    def get_client_id(self, request: Request) -> str:
        """
        Obtiene identificador único del cliente
        Prioriza user_id autenticado, fallback a IP
        """
        # Si hay usuario autenticado, usar su ID
        if hasattr(request.state, 'user') and request.state.user:
            return f"user_{request.state.user.id}"
        
        # Fallback a IP del cliente
        client_ip = getattr(request.client, 'host', 'unknown') if request.client else 'unknown'
        
        # Considerar headers de proxy si están presentes
        forwarded_for = request.headers.get('X-Forwarded-For')
        if forwarded_for:
            client_ip = forwarded_for.split(',')[0].strip()
        
        return f"ip_{client_ip}"
    
    def check_upload_allowed(self, request: Request, file_size_mb: float) -> tuple[bool, Optional[str]]:
        """
        Verifica si el upload está permitido según los límites
        
        Returns:
            Tuple[bool, Optional[str]]: (permitido, mensaje_error)
        """
        client_id = self.get_client_id(request)
        now = datetime.now()
        
        # 1. Verificar límites globales
        global_check = self._check_global_limits(file_size_mb)
        if not global_check[0]:
            return global_check
        
        # 2. Verificar límites por cliente
        client_check = self._check_client_limits(client_id, file_size_mb, now)
        if not client_check[0]:
            return client_check
        
        # 3. Registrar el upload
        self._register_upload(client_id, file_size_mb, now)
        
        logger.info(f"Upload permitido para {client_id}: {file_size_mb:.2f}MB")
        return True, None
    
    def _check_global_limits(self, file_size_mb: float) -> tuple[bool, Optional[str]]:
        """Verifica límites globales del sistema"""
        
        # Verificar uploads concurrentes
        if self._global_stats['concurrent_uploads'] >= self.LIMITS['max_concurrent_uploads']:
            return False, f"Demasiados uploads simultáneos. Máximo: {self.LIMITS['max_concurrent_uploads']}"
        
        # Reset estadísticas diarias
        today = datetime.now().date()
        if self._global_stats['last_reset'] < today:
            self._global_stats['total_uploads_today'] = 0
            self._global_stats['last_reset'] = today
            logger.info("Estadísticas globales reseteadas para nuevo día")
        
        return True, None
    
    def _check_client_limits(self, client_id: str, file_size_mb: float, now: datetime) -> tuple[bool, Optional[str]]:
        """Verifica límites específicos del cliente"""
        
        if client_id not in self._client_uploads:
            self._client_uploads[client_id] = {
                'uploads_minute': [],
                'uploads_hour': [],  
                'uploads_day': [],
                'mb_minute': 0,
                'mb_hour': 0,
                'last_cleanup': now
            }
        
        client_data = self._client_uploads[client_id]
        
        # Limpiar datos antiguos
        self._cleanup_old_data(client_data, now)
        
        # Verificar límites de archivos
        files_minute = len(client_data['uploads_minute'])
        files_hour = len(client_data['uploads_hour'])  
        files_day = len(client_data['uploads_day'])
        
        if files_minute >= self.LIMITS['files_per_minute']:
            return False, f"Límite de archivos por minuto excedido: {files_minute}/{self.LIMITS['files_per_minute']}"
        
        if files_hour >= self.LIMITS['files_per_hour']:
            return False, f"Límite de archivos por hora excedido: {files_hour}/{self.LIMITS['files_per_hour']}"
        
        if files_day >= self.LIMITS['files_per_day']:
            return False, f"Límite de archivos por día excedido: {files_day}/{self.LIMITS['files_per_day']}"
        
        # Verificar límites de tamaño
        if client_data['mb_minute'] + file_size_mb > self.LIMITS['mb_per_minute']:
            return False, f"Límite de MB por minuto excedido: {client_data['mb_minute']:.1f}MB/{self.LIMITS['mb_per_minute']}MB"
        
        if client_data['mb_hour'] + file_size_mb > self.LIMITS['mb_per_hour']:
            return False, f"Límite de MB por hora excedido: {client_data['mb_hour']:.1f}MB/{self.LIMITS['mb_per_hour']}MB"
        
        return True, None
    
    def _cleanup_old_data(self, client_data: Dict, now: datetime):
        """Limpia datos antiguos para mantener ventanas de tiempo"""
        
        # Filtrar uploads por ventana de tiempo
        minute_ago = now - timedelta(minutes=1)
        hour_ago = now - timedelta(hours=1)
        day_ago = now - timedelta(days=1)
        
        # Limpiar minute
        client_data['uploads_minute'] = [
            upload for upload in client_data['uploads_minute'] 
            if upload > minute_ago
        ]
        
        # Limpiar hour  
        client_data['uploads_hour'] = [
            upload for upload in client_data['uploads_hour']
            if upload > hour_ago
        ]
        
        # Limpiar day
        client_data['uploads_day'] = [
            upload for upload in client_data['uploads_day']
            if upload > day_ago
        ]
        
        # Recalcular MB para minute y hour
        client_data['mb_minute'] = sum(
            upload.get('size_mb', 0) for upload in client_data['uploads_minute']
            if hasattr(upload, 'get')
        ) if any(hasattr(upload, 'get') for upload in client_data['uploads_minute']) else 0
        
        client_data['mb_hour'] = sum(
            upload.get('size_mb', 0) for upload in client_data['uploads_hour'] 
            if hasattr(upload, 'get')
        ) if any(hasattr(upload, 'get') for upload in client_data['uploads_hour']) else 0
    
    def _register_upload(self, client_id: str, file_size_mb: float, now: datetime):
        """Registra un upload exitoso"""
        
        client_data = self._client_uploads[client_id]
        
        # Crear objeto de upload con timestamp y tamaño
        upload_record = {
            'timestamp': now,
            'size_mb': file_size_mb
        }
        
        # Añadir a todas las ventanas
        client_data['uploads_minute'].append(now)
        client_data['uploads_hour'].append(now)
        client_data['uploads_day'].append(now)
        
        # Actualizar contadores de MB
        client_data['mb_minute'] += file_size_mb
        client_data['mb_hour'] += file_size_mb
        
        # Actualizar estadísticas globales
        self._global_stats['total_uploads_today'] += 1
        self._global_stats['bandwidth_usage_mb'] += file_size_mb
    
    def start_upload(self):
        """Marca inicio de upload (para concurrencia)"""
        self._global_stats['concurrent_uploads'] += 1
    
    def finish_upload(self):
        """Marca fin de upload (para concurrencia)"""
        self._global_stats['concurrent_uploads'] = max(0, self._global_stats['concurrent_uploads'] - 1)
    
    def get_client_stats(self, request: Request) -> Dict:
        """Obtiene estadísticas del cliente"""
        client_id = self.get_client_id(request)
        now = datetime.now()
        
        if client_id not in self._client_uploads:
            return {
                'files_uploaded_today': 0,
                'mb_uploaded_today': 0,
                'remaining_files_hour': self.LIMITS['files_per_hour'],
                'remaining_mb_hour': self.LIMITS['mb_per_hour']
            }
        
        client_data = self._client_uploads[client_id]
        self._cleanup_old_data(client_data, now)
        
        return {
            'files_uploaded_today': len(client_data['uploads_day']),
            'mb_uploaded_today': sum(
                getattr(upload, 'size_mb', 0) for upload in client_data['uploads_day']
                if hasattr(upload, 'size_mb')
            ),
            'remaining_files_hour': max(0, self.LIMITS['files_per_hour'] - len(client_data['uploads_hour'])),
            'remaining_mb_hour': max(0, self.LIMITS['mb_per_hour'] - client_data['mb_hour'])
        }
    
    def get_global_stats(self) -> Dict:
        """Obtiene estadísticas globales"""
        return {
            'total_uploads_today': self._global_stats['total_uploads_today'],
            'concurrent_uploads': self._global_stats['concurrent_uploads'],
            'bandwidth_usage_mb': self._global_stats['bandwidth_usage_mb'],
            'max_concurrent_uploads': self.LIMITS['max_concurrent_uploads']
        }

# Instancia global del rate limiter
upload_rate_limiter = UploadRateLimiter()

class UploadRateLimitMiddleware:
    """
    Middleware FastAPI para rate limiting de uploads
    """
    
    def __init__(self, app):
        self.app = app
        self.rate_limiter = upload_rate_limiter
    
    async def __call__(self, scope, receive, send):
        if scope["type"] != "http":
            await self.app(scope, receive, send)
            return
        
        request = Request(scope, receive)
        
        # Solo aplicar a endpoints de upload
        if self._is_upload_endpoint(request):
            # Obtener tamaño estimado del archivo
            content_length = request.headers.get('content-length')
            file_size_mb = 0
            
            if content_length:
                file_size_mb = int(content_length) / (1024 * 1024)  # Convertir a MB
            
            # Verificar rate limit
            allowed, error_message = self.rate_limiter.check_upload_allowed(request, file_size_mb)
            
            if not allowed:
                logger.warning(f"Upload bloqueado por rate limit: {error_message}")
                
                response = JSONResponse(
                    status_code=429,
                    content={
                        "error": "Rate limit exceeded",
                        "message": error_message,
                        "retry_after": 60  # Sugerir reintento en 60 segundos
                    }
                )
                await response(scope, receive, send)
                return
            
            # Marcar inicio de upload
            self.rate_limiter.start_upload()
            
            try:
                await self.app(scope, receive, send)
            finally:
                # Marcar fin de upload
                self.rate_limiter.finish_upload()
        else:
            await self.app(scope, receive, send)
    
    def _is_upload_endpoint(self, request: Request) -> bool:
        """Determina si el endpoint maneja uploads de archivos"""
        upload_paths = [
            '/upload',
            '/validacion',
            '/submission',
            '/admin/submission'
        ]
        
        return (
            request.method in ['POST', 'PUT'] and
            any(path in str(request.url.path) for path in upload_paths) and
            'multipart/form-data' in request.headers.get('content-type', '')
        )