"""
Core Authentication Module - Simplified and Secure
Based on best practices for JWT + BCrypt authentication
"""

from datetime import datetime, timedelta
from typing import Any

from jose import JWTError, jwt
from passlib.context import CryptContext

from app.core.config import get_settings

settings = get_settings()

# BCrypt password context
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")


def create_access_token(
    data: dict[str, Any], expires_delta: timedelta | None = None
) -> str:
    """
    Genera un JWT partiendo de un *payload* dict.
    
    El dict `data` se copia para no mutar el original y se le añade la fecha de
    expiración (`exp`).
    """
    to_encode = data.copy()
    expire = datetime.utcnow() + (
        expires_delta
        if expires_delta is not None
        else timedelta(minutes=settings.access_token_expire_minutes)
    )
    to_encode["exp"] = expire
    encoded_jwt = jwt.encode(
        to_encode, settings.secret_key, algorithm=settings.algorithm
    )
    return encoded_jwt


def verify_password(plain_password: str, hashed_password: str) -> bool:
    """Verifica que una contraseña en texto plano coincida con el hash"""
    return pwd_context.verify(plain_password, hashed_password)


def get_password_hash(password: str) -> str:
    """Genera un hash BCrypt de la contraseña"""
    return pwd_context.hash(password)


def decode_token(token: str) -> dict[str, Any]:
    """
    Decodifica un JWT y retorna el payload
    
    Raises:
        ValueError: Si el token es inválido o ha expirado
    """
    try:
        payload = jwt.decode(
            token, settings.secret_key, algorithms=[settings.algorithm]
        )
        return payload
    except JWTError as e:
        raise ValueError("Invalid token") from e


def verify_access_token(token: str) -> dict[str, Any] | None:
    """
    Verifica un token de acceso y retorna el payload si es válido
    
    Returns:
        dict: Payload del token si es válido
        None: Si el token es inválido
    """
    try:
        return decode_token(token)
    except ValueError:
        return None