"""
Modelos de usuario para autenticación y autorización
"""

from datetime import datetime
from typing import Optional, List
from sqlmodel import SQLModel, Field, Relationship
from pydantic import EmailStr, validator
from .submission import UserRole

class UserBase(SQLModel):
    """Campos base para usuarios del sistema"""
    nombre: str = Field(max_length=150, description="Nombre completo del usuario")
    email: EmailStr = Field(description="Email del usuario")
    is_admin: bool = Field(default=False, description="Es administrador del sistema")
    is_active: bool = Field(default=True, description="Usuario activo")
    role: UserRole = Field(default=UserRole.VALIDATOR, description="Rol del usuario")

class UserCreate(UserBase):
    """Esquema para crear usuarios"""
    password: str = Field(min_length=8, description="Contraseña (mínimo 8 caracteres)")
    
    @validator('email')
    def validate_dropi_email(cls, v, values):
        """Validar email según el rol"""
        role = values.get('role', UserRole.VALIDATOR)
        
        if role in [UserRole.ADMIN, UserRole.VALIDATOR]:
            # Empleados Dropi deben usar @dropi.co
            if not str(v).endswith('@dropi.co'):
                raise ValueError('Empleados Dropi deben usar email del dominio @dropi.co')
        
        return v

class UserUpdate(SQLModel):
    """Esquema para actualizar usuarios"""
    nombre: Optional[str] = None
    email: Optional[EmailStr] = None
    is_admin: Optional[bool] = None
    is_active: Optional[bool] = None
    role: Optional[UserRole] = None
    password: Optional[str] = None

class UserPublic(UserBase):
    """Esquema público de usuarios (sin password)"""
    id: int
    fecha_registro: datetime

class UserLogin(SQLModel):
    """Esquema para login de usuarios"""
    email: EmailStr = Field(description="Email del usuario")
    password: str = Field(description="Contraseña")

class Token(SQLModel):
    """Esquema para tokens de autenticación"""
    access_token: str
    token_type: str = "bearer"
    expires_in: int
    user: UserPublic

class TokenData(SQLModel):
    """Datos contenidos en el token JWT"""
    user_id: int
    email: str
    role: UserRole
    exp: int