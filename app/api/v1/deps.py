"""
Dependencias específicas para API v1
Siguiendo patrón DROPI-Back
"""

from typing import Generator
from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from sqlmodel import Session

from app.core.database import get_session
from app.services.auth import get_auth_service, AuthService
from app.models.submission import DropiUser, UserRole

# HTTP Bearer token dependency
security = HTTPBearer()

def get_current_user(
    token: HTTPAuthorizationCredentials = Depends(security),
    auth_service: AuthService = Depends(get_auth_service)
) -> DropiUser:
    """Obtener usuario actual desde JWT token"""
    user = auth_service.get_current_user(token.credentials)
    
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid authentication credentials",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    return user

def get_current_active_user(
    current_user: DropiUser = Depends(get_current_user)
) -> DropiUser:
    """Verificar que el usuario esté activo"""
    if not current_user.is_active:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Inactive user"
        )
    return current_user

def get_admin_user(
    current_user: DropiUser = Depends(get_current_active_user)
) -> DropiUser:
    """Verificar que el usuario sea administrador"""
    if not current_user.is_admin or current_user.role != UserRole.ADMIN:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not enough permissions"
        )
    return current_user

def get_validator_user(
    current_user: DropiUser = Depends(get_current_active_user)
) -> DropiUser:
    """Verificar que el usuario sea validador o admin"""
    if current_user.role not in [UserRole.VALIDATOR, UserRole.ADMIN]:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Validator or Admin permissions required"
        )
    return current_user

# Database session dependency
def get_db_session() -> Generator[Session, None, None]:
    """Obtener sesión de base de datos"""
    yield from get_session()