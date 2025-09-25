"""
FastAPI Dependencies for authentication and authorization
"""

from typing import Optional, Annotated
from fastapi import Depends, HTTPException, status, Security
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from sqlmodel import Session

from app.core.database import get_session
from app.models.submission import DropiUser
from app.models.user import TokenData, UserRole
from app.services.auth import get_auth_service, AuthService

# Security scheme for JWT Bearer tokens
security = HTTPBearer(auto_error=False)

def get_current_user(
    credentials: Optional[HTTPAuthorizationCredentials] = Security(security),
    auth_service: AuthService = Depends(get_auth_service)
) -> DropiUser:
    """
    Dependency para obtener el usuario actual desde el token JWT
    Levanta 401 si el token es inválido o no está presente
    """
    if not credentials:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Token de autenticación requerido",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    user = auth_service.get_current_user(credentials.credentials)
    
    if user is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Token inválido o expirado",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    return user

def get_current_active_user(
    current_user: DropiUser = Depends(get_current_user)
) -> DropiUser:
    """
    Dependency para obtener usuario actual activo
    Levanta 400 si el usuario está desactivado
    """
    if not current_user.is_active:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Usuario desactivado"
        )
    return current_user

def get_admin_user(
    current_user: DropiUser = Depends(get_current_active_user)
) -> DropiUser:
    """
    Dependency para requerir permisos de administrador
    Levanta 403 si el usuario no es admin
    """
    if not current_user.is_admin:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Permisos de administrador requeridos"
        )
    return current_user

def get_validator_or_admin(
    current_user: DropiUser = Depends(get_current_active_user)
) -> DropiUser:
    """
    Dependency para requerir rol de validador o admin
    """
    if current_user.role not in [UserRole.VALIDATOR, UserRole.ADMIN]:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Permisos de validador o administrador requeridos"
        )
    return current_user

# Aliases para mayor claridad en los endpoints
CurrentUser = Annotated[DropiUser, Depends(get_current_active_user)]
AdminUser = Annotated[DropiUser, Depends(get_admin_user)]
ValidatorUser = Annotated[DropiUser, Depends(get_validator_or_admin)]
DatabaseSession = Annotated[Session, Depends(get_session)]

# Optional authentication (for public endpoints that can work with or without auth)
def get_optional_current_user(
    credentials: Optional[HTTPAuthorizationCredentials] = Security(security),
    auth_service: AuthService = Depends(get_auth_service)
) -> Optional[DropiUser]:
    """
    Dependency para autenticación opcional
    Retorna None si no hay token, usuario si el token es válido
    Levanta 401 solo si hay token pero es inválido
    """
    if not credentials:
        return None
    
    user = auth_service.get_current_user(credentials.credentials)
    
    if user is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Token inválido",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    return user

OptionalCurrentUser = Annotated[Optional[DropiUser], Depends(get_optional_current_user)]