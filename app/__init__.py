"""
DROPI Backend API - Sistema de Validación de Proveedores
Pure FastAPI Backend - No Frontend Components
"""

__version__ = "2.0.0"
__title__ = "DROPI Backend API"
__description__ = "Sistema de validación de proveedores - Backend FastAPI puro"
__author__ = "DROPI Team"
__license__ = "Private"

# API Information
API_VERSION = "v1"
API_TITLE = "DROPI Validación API"
API_DESCRIPTION = """
🚀 **DROPI Backend API**

Sistema moderno para validación de proveedores construido con FastAPI.

## Características:
- 🔐 **JWT Authentication** con roles RBAC
- 🗄️ **PostgreSQL + SQLModel** para persistencia
- ☁️ **Google Cloud Storage** para archivos
- 📊 **Auto-documentación** OpenAPI/Swagger
- 🛡️ **Security middlewares** avanzados
- 🔍 **Health checks** integrados

## Endpoints Principales:
- **Auth**: `/api/v1/auth/*` - Autenticación JWT
- **Submissions**: `/api/v1/submissions/*` - CRUD validaciones
- **Files**: Upload/download de documentos
- **Admin**: Gestión de usuarios y configuración
"""

# Export core components
from app.core.config import get_settings
from app.core.database import get_engine, init_db

__all__ = [
    "__version__",
    "__title__", 
    "__description__",
    "API_VERSION",
    "API_TITLE", 
    "API_DESCRIPTION",
    "get_settings",
    "get_engine",
    "init_db"
] 