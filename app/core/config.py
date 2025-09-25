"""
Configuración principal de la aplicación FastAPI
Gestión centralizada de configuración con Pydantic Settings
"""

from pydantic_settings import BaseSettings
from pydantic import Field, validator, model_validator
from typing import List, Optional
import os
from pathlib import Path

class Settings(BaseSettings):
    """Application settings with Pydantic validation"""
    
    # App Info
    app_name: str = Field(default="DROPI Validación API", description="Application name")
    app_version: str = Field(default="2.0.0", description="Application version")
    debug: bool = Field(default=False, description="Debug mode")
    environment: str = Field(default="production", description="Environment")
    
    # Security
    secret_key: str = Field(default="", description="Secret key for JWT signing")
    access_token_expire_minutes: int = Field(default=480, description="JWT expiration (8 hours)")
    algorithm: str = Field(default="HS256", description="JWT algorithm")
    
    # Database Configuration
    database_url: str = Field(default="", description="PostgreSQL connection string")
    postgres_user: str = Field(default="", description="PostgreSQL username") 
    postgres_password: str = Field(default="", description="PostgreSQL password")
    postgres_host: str = Field(default="localhost", description="PostgreSQL host")
    postgres_port: int = Field(default=5432, description="PostgreSQL port")
    postgres_db: str = Field(default="", description="PostgreSQL database name")
    
    # SQLModel/SQLAlchemy settings
    db_echo: bool = Field(default=False, description="Log SQL queries")
    db_pool_size: int = Field(default=10, description="Database connection pool size")
    db_max_overflow: int = Field(default=20, description="Database max overflow connections")
    
    # Google Cloud Storage
    gcs_bucket_name: str = Field(default="", description="GCS bucket name")
    gcs_project_id: str = Field(default="", description="GCP project ID")
    gcs_use_signed_urls: bool = Field(default=True, description="Use signed URLs")
    gcs_signed_url_expiration: int = Field(default=3600, description="Signed URL expiration in seconds")
    
    # File Upload Settings
    max_file_size: int = Field(default=16 * 1024 * 1024, description="Max file size (16MB)")
    allowed_extensions: List[str] = Field(
        default=["pdf", "jpg", "jpeg", "png", "xlsx"],
        description="Allowed file extensions"
    )
    
    # Security & CORS Configuration
    allowed_hosts: List[str] = Field(
        default=["*"],
        description="Allowed hosts for TrustedHostMiddleware"
    )
    
    # CORS Configuration with dynamic origins
    cors_origins_str: Optional[str] = Field(default=None, description="CORS origins as comma-separated string")
    cors_origins: List[str] = Field(
        default=[
            "http://localhost:3000",
            "http://localhost:3001", 
            "http://127.0.0.1:3000",
            "https://dropi-front-*.run.app",
            "https://dropi-frontend.vercel.app",
            "https://*.dropi.com"
        ],
        description="Allowed CORS origins"
    )
    cors_allow_credentials: bool = Field(default=True, description="Allow CORS credentials")
    cors_allow_methods: List[str] = Field(default=["*"], description="Allowed CORS methods")
    cors_allow_headers: List[str] = Field(default=["*"], description="Allowed CORS headers")
    cors_expose_headers: List[str] = Field(
        default=["X-Total-Count", "X-Process-Time"],
        description="Headers exposed to frontend"
    )
    cors_max_age: int = Field(default=3600, description="CORS preflight cache time")
    cors_origin_regex: Optional[str] = Field(
        default=None,
        description="Regex pattern for dynamic CORS origins"
    )
    
    # JWT Security
    secret_key: str = Field(..., description="Secret key for JWT signing")
    algorithm: str = Field(default="HS256", description="JWT algorithm")
    access_token_expire_minutes: int = Field(default=30, description="JWT expiration")
    
    # Brute Force Protection
    max_failed_login_attempts: int = Field(default=5, description="Max failed login attempts")
    account_lock_minutes: int = Field(default=2, description="Account lock duration in minutes")
    rate_limit_per_minute: int = Field(default=60, description="Rate limit per minute")
    
    # SSL/HTTPS Security
    secure_ssl_redirect: bool = Field(default=False, description="Force SSL redirect")
    secure_hsts_seconds: int = Field(default=31536000, description="HSTS max-age in seconds")
    secure_hsts_preload: bool = Field(default=True, description="HSTS preload")
    secure_hsts_include_subdomains: bool = Field(default=True, description="HSTS include subdomains")
    
    # Content Security Policy
    csp_default_src: List[str] = Field(default=["'self'"], description="CSP default-src")
    csp_form_action: List[str] = Field(default=["'self'"], description="CSP form-action")
    csp_frame_ancestors: List[str] = Field(default=["'none'"], description="CSP frame-ancestors")
    csp_frame_src: List[str] = Field(
        default=["'self'", "challenges.cloudflare.com"],
        description="CSP frame-src"
    )
    csp_connect_src: List[str] = Field(
        default=[
            "'self'",
            "wss://api.dropi.co",
            "ws://localhost:8000",
            "https://www.google-analytics.com",
            "https://stats.g.doubleclick.net",
            "https://www.googletagmanager.com"
        ],
        description="CSP connect-src"
    )
    csp_font_src: List[str] = Field(
        default=["'self'", "fonts.gstatic.com"],
        description="CSP font-src"
    )
    csp_style_src: List[str] = Field(
        default=[
            "'self'",
            "https://fonts.googleapis.com",
            "https://cdn.jsdelivr.net"
        ],
        description="CSP style-src - Secure configuration"
    )
    csp_script_src: List[str] = Field(
        default=[
            "'self'",
            "https://cdn.jsdelivr.net",
            "https://unpkg.com"
        ],
        description="CSP script-src - Secure configuration"
    )
    csp_img_src: List[str] = Field(
        default=["'self'", "www.googletagmanager.com", "storage.googleapis.com"],
        description="CSP img-src"
    )
    
    # Security Headers Configuration
    x_frame_options: str = Field(default="DENY", description="X-Frame-Options header")
    x_xss_protection: str = Field(default="1; mode=block", description="X-XSS-Protection header")
    x_content_type_options: str = Field(default="nosniff", description="X-Content-Type-Options header")
    x_download_options: str = Field(default="noopen", description="X-Download-Options header")
    x_dns_prefetch_control: str = Field(default="on", description="X-DNS-Prefetch-Control header")
    x_permitted_cross_domain_policies: str = Field(default="none", description="X-Permitted-Cross-Domain-Policies header")
    referrer_policy: str = Field(default="strict-origin-when-cross-origin", description="Referrer-Policy header")
    origin_agent_cluster: str = Field(default="?1", description="Origin-Agent-Cluster header")
    
    # Rate Limiting
    rate_limit_requests: int = Field(default=100, description="Rate limit requests per window")
    rate_limit_window: int = Field(default=3600, description="Rate limit window in seconds")
    
    # Logging
    log_level: str = Field(default="WARNING", description="Logging level")
    log_file: Optional[str] = Field(default=None, description="Log file path")
    
    # Server Configuration
    host: str = Field(default="0.0.0.0", description="Server host")
    port: int = Field(default=8000, description="Server port")
    workers: int = Field(default=4, description="Uvicorn workers")
    
    # Firebase (if needed for future auth)
    firebase_project_id: Optional[str] = Field(default=None, description="Firebase project ID")
    firebase_credentials_path: Optional[str] = Field(default=None, description="Firebase credentials JSON path")
    
    # Legacy compatibility
    base_url: str = Field(
        default="https://dropi-prod-452501287657.us-central1.run.app",
        description="Base URL for legacy compatibility"
    )
    
    @validator("environment")
    def validate_environment(cls, v):
        """Validate environment values"""
        allowed_envs = ["development", "staging", "production", "testing"]
        if v not in allowed_envs:
            raise ValueError(f"Environment must be one of: {allowed_envs}")
        return v
    
    @validator("database_url")
    def validate_database_url(cls, v):
        """Validate database URL format"""
        # Allow SQLite for development and PostgreSQL for production
        if not (v.startswith("postgresql://") or v.startswith("sqlite:///")):
            raise ValueError("Database URL must start with 'postgresql://' or 'sqlite:///'")
        return v
    
    @validator("cors_origins", always=True)
    def assemble_cors_origins(cls, v, values):
        """Assemble CORS origins from string if provided"""
        cors_origins_str = values.get("cors_origins_str")
        if cors_origins_str:
            origins = [item.strip() for item in cors_origins_str.split(",") if item.strip()]
            return origins
        return v
    
    @validator("cors_origins")
    def validate_cors_origins(cls, v):
        """Ensure CORS origins are valid URLs"""
        for origin in v:
            if not (origin.startswith("http://") or origin.startswith("https://") or origin == "*"):
                raise ValueError(f"Invalid CORS origin: {origin}")
        return v
    
    @validator("environment")
    def validate_production_settings(cls, v, values):
        """Validate required security settings for production"""
        if v == "production":
            # Force SSL redirect in production
            secure_ssl_redirect = values.get("secure_ssl_redirect", False)
            if not secure_ssl_redirect:
                raise ValueError("SECURE_SSL_REDIRECT must be True in production environment")
            
            # Require strong secret key
            secret_key = values.get("secret_key", "")
            if not secret_key or len(secret_key) < 32:
                raise ValueError("SECRET_KEY must be at least 32 characters in production")
        
        return v
    
    @property
    def is_development(self) -> bool:
        """Check if running in development"""
        return self.environment == "development"
    
    @property
    def is_production(self) -> bool:
        """Check if running in production"""
        return self.environment == "production"
    
    @property
    def csp_policy(self) -> dict:
        """Get Content Security Policy as dictionary"""
        return {
            "default-src": self.csp_default_src,
            "form-action": self.csp_form_action,
            "frame-ancestors": self.csp_frame_ancestors,
            "frame-src": self.csp_frame_src,
            "connect-src": self.csp_connect_src,
            "font-src": self.csp_font_src,
            "style-src": self.csp_style_src,
            "script-src": self.csp_script_src,
            "img-src": self.csp_img_src,
        }
    
    @property
    def cors_origin_regex_pattern(self) -> Optional[str]:
        """Get CORS origin regex pattern for production"""
        if self.is_production and not self.debug:
            return r"^https?://.*\.dropi\.co.*$"
        return self.cors_origin_regex
    
    @model_validator(mode='after')
    def configure_production_settings(self):
        """Configure settings based on environment"""
        if self.environment == "production":
            # Production security: restrictive CORS
            self.cors_origins = [
                "https://dropi-frontend.vercel.app",
                "https://*.dropi.com",
                "https://dropi-front-*.run.app"
            ]
            self.allowed_hosts = ["dropi.com", "*.dropi.com", "*.run.app"]
            
            # Production CSP: strict policy
            self.csp_style_src = ["'self'", "https://fonts.googleapis.com"]
            self.csp_script_src = ["'self'"]
            
        elif self.environment == "development":
            # Development: permissive settings
            self.cors_origins = [
                "http://localhost:3000",
                "http://localhost:3001", 
                "http://127.0.0.1:3000",
                "http://localhost:8000",
                "http://localhost:8080",
                "http://0.0.0.0:8000",
                "http://0.0.0.0:8080",
                "*"  # Allow all in development
            ]
            self.allowed_hosts = ["*"]
            
            # Development CSP: very permissive for Swagger UI
            self.csp_default_src = ["'self'", "'unsafe-inline'", "'unsafe-eval'", "*"]
            self.csp_style_src = ["'self'", "'unsafe-inline'", "https://fonts.googleapis.com", "https://cdn.jsdelivr.net", "*"]
            self.csp_script_src = ["'self'", "'unsafe-inline'", "'unsafe-eval'", "https://cdn.jsdelivr.net", "https://unpkg.com", "*"]
            self.csp_connect_src = ["'self'", "https://cdn.jsdelivr.net", "https://unpkg.com", "*"]
            self.csp_img_src = ["'self'", "data:", "https://fastapi.tiangolo.com", "*"]
            self.csp_font_src = ["'self'", "https://fonts.gstatic.com", "*"]
        
        return self
    
    model_config = {
        "env_file": ".env",
        "env_file_encoding": "utf-8",
        "case_sensitive": False,
        "extra": "ignore"
    }

# Global settings instance
_settings: Optional[Settings] = None

def get_settings() -> Settings:
    """Get application settings (singleton pattern)"""
    global _settings
    if _settings is None:
        _settings = Settings()
    return _settings

# Convenience function for development
def get_database_url() -> str:
    """Get database URL for SQLModel"""
    return get_settings().database_url

# Development helpers
def is_development() -> bool:
    return get_settings().is_development

def is_production() -> bool:
    return get_settings().is_production