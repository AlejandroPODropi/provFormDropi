import os
from datetime import timedelta

class Config:
    # Configuración básica
    SECRET_KEY = os.environ.get('SECRET_KEY') or 'WPL2025'
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    
    # Configuración de base de datos
    SQLALCHEMY_DATABASE_URI = os.environ.get('DATABASE_URL') or 'postgresql://dropi_user:dropi2025@34.121.34.139:5432/dropi_db'
    
    # Configuración de sesión
    PERMANENT_SESSION_LIFETIME = timedelta(hours=8)
    SESSION_COOKIE_HTTPONLY = True
    SESSION_COOKIE_SAMESITE = 'Lax'
    
    # Configuración para Google Cloud Storage
    GCS_BUCKET_NAME = os.environ.get('GCS_BUCKET_NAME', 'dropi-validaciones-dev')
    GCS_PROJECT_ID = os.environ.get('GCS_PROJECT_ID')
    GCS_USE_SIGNED_URLS = os.environ.get('GCS_USE_SIGNED_URLS', 'true').lower() == 'true'
    GCS_SIGNED_URL_EXPIRATION = int(os.environ.get('GCS_SIGNED_URL_EXPIRATION', '3600'))  # segundos
    
    # URL base de la app
    BASE_URL = os.environ.get('BASE_URL') or 'http://localhost:5000'
    
    # Límite de tamaño de archivo (16MB)
    MAX_CONTENT_LENGTH = 16 * 1024 * 1024
    
    # Configuración de logging
    LOG_LEVEL = os.environ.get('LOG_LEVEL', 'INFO')
    
    def __init__(self):
        # Configuración específica por ambiente
        env = os.environ.get('FLASK_ENV', 'development')
        
        if env == 'production':
            # Configuración de producción
            self.DEBUG = False
            self.TESTING = False
            # En producción, siempre usar HTTPS
            self.SESSION_COOKIE_SECURE = True
            # Bucket de producción
            if not self.GCS_BUCKET_NAME.endswith('-prod'):
                self.GCS_BUCKET_NAME = 'dropi-validaciones-prod'
        else:
            # Configuración de desarrollo
            self.DEBUG = True
            self.TESTING = False
            # En desarrollo, permitir HTTP
            self.SESSION_COOKIE_SECURE = False
            # Configuración adicional para desarrollo
            self.SESSION_COOKIE_SAMESITE = None  # Permitir cookies en desarrollo
            # Bucket de desarrollo
            if not self.GCS_BUCKET_NAME.endswith('-dev'):
                self.GCS_BUCKET_NAME = 'dropi-validaciones-dev' 