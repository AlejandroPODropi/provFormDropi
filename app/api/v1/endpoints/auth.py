"""
Authentication API endpoints
Login, logout, user management for Dropi employees
"""

from typing import List
from fastapi import APIRouter, Depends, HTTPException, status
from sqlmodel import Session, select

from app.core.database import get_session
from app.models.submission import DropiUser, UserRole
from app.models.user import (
    UserLogin, 
    Token, 
    UserCreate, 
    UserUpdate, 
    UserPublic
)
from app.services.auth import get_auth_service, AuthService
from app.utils.dependencies import (
    CurrentUser, AdminUser, DatabaseSession, get_current_user
)
from app.validators import sanitize_form_input
from fastapi.security import HTTPAuthorizationCredentials
from fastapi import Security
from app.utils.dependencies import security

router = APIRouter(prefix="/auth", tags=["Authentication"])

@router.post("/login", response_model=Token)
async def login(
    user_credentials: UserLogin,
    auth_service: AuthService = Depends(get_auth_service)
):
    """
    Iniciar sesión con email y contraseña
    Retorna JWT token para autenticación
    """
    # Validar entrada antes del procesamiento
    sanitized_email = sanitize_form_input(user_credentials.email, 120)
    
    # Nota: No validamos dominio aquí porque el login debe funcionar 
    # tanto para empleados DROPI (@dropi.co) como para proveedores (otros dominios)
    # La validación de email se hace en la creación de usuarios según su rol
    
    token = auth_service.login(
        email=sanitized_email,
        password=user_credentials.password
    )
    
    if not token:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Email o contraseña incorrectos",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    return token

@router.post("/logout")
async def logout(
    credentials: HTTPAuthorizationCredentials = Security(security),
    auth_service: AuthService = Depends(get_auth_service)
):
    """
    Cerrar sesión con invalidación real del token (blacklist)
    """
    if not credentials:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Token requerido para logout"
        )
    
    # Invalidar el token añadiéndolo a blacklist
    auth_service.logout_user(credentials.credentials)
    
    return {"message": "Sesión cerrada exitosamente"}

@router.post("/logout-all")
async def logout_all_sessions(
    current_user: CurrentUser,
    auth_service: AuthService = Depends(get_auth_service)
):
    """
    Cerrar todas las sesiones del usuario (incrementa versión de token)
    """
    if current_user.id:
        auth_service.logout_all_sessions(current_user.id)
    
    return {"message": "Todas las sesiones cerradas exitosamente"}

@router.get("/me", response_model=UserPublic)
async def get_current_user_info(current_user: CurrentUser):
    """
    Obtener información del usuario actual
    """
    if current_user.id is None:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Error del sistema: usuario sin ID válido"
        )
    
    return UserPublic(
        id=current_user.id,
        nombre=current_user.nombre,
        email=current_user.email,
        is_admin=current_user.is_admin,
        is_active=current_user.is_active,
        role=current_user.role,
        fecha_registro=current_user.fecha_registro
    )

@router.put("/me", response_model=UserPublic)
async def update_current_user(
    user_update: UserUpdate,
    current_user: CurrentUser,
    session: DatabaseSession,
    auth_service: AuthService = Depends(get_auth_service)
):
    """
    Actualizar información del usuario actual
    """
    # Solo permitir actualizar ciertos campos
    update_data = user_update.model_dump(exclude_unset=True)
    
    # No permitir cambio de rol ni admin status a menos que sea admin
    if not current_user.is_admin:
        update_data.pop('role', None)
        update_data.pop('is_admin', None)
    
    # Manejar cambio de contraseña por separado
    new_password = update_data.pop('password', None)
    
    # Actualizar campos básicos
    for field, value in update_data.items():
        if hasattr(current_user, field):
            setattr(current_user, field, value)
    
    # Actualizar contraseña si se proporcionó
    if new_password:
        current_user.password_hash = auth_service.get_password_hash(new_password)
    
    session.add(current_user)
    session.commit()
    session.refresh(current_user)
    
    if current_user.id is None:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Error del sistema: usuario sin ID válido"
        )
    
    return UserPublic(
        id=current_user.id,
        nombre=current_user.nombre,
        email=current_user.email,
        is_admin=current_user.is_admin,
        is_active=current_user.is_active,
        role=current_user.role,
        fecha_registro=current_user.fecha_registro
    )

@router.post("/users", response_model=UserPublic)
async def create_user(
    user_create: UserCreate,
    admin_user: AdminUser,
    session: DatabaseSession,
    auth_service: AuthService = Depends(get_auth_service)
):
    """
    Crear nuevo usuario (solo administradores)
    """
    # Sanitizar entrada
    sanitized_email = sanitize_form_input(user_create.email, 120)
    sanitized_nombre = sanitize_form_input(user_create.nombre, 150)
    
    # Validar email según el rol del usuario
    from app.validators.user_validators import validate_email_for_role
    
    if not validate_email_for_role(sanitized_email, user_create.role.value):
        if user_create.role in ["admin", "validator"]:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Empleados DROPI deben usar email @dropi.co"
            )
        else:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Proveedores no pueden usar email @dropi.co"
            )
    
    # Verificar que el email no existe
    existing_user = session.exec(
        select(DropiUser).where(DropiUser.email == sanitized_email)
    ).first()
    
    if existing_user:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Usuario con este email ya existe"
        )
    
    # Crear hash de contraseña
    password_hash = auth_service.get_password_hash(user_create.password)
    
    # Crear nuevo usuario
    new_user = DropiUser(
        nombre=sanitized_nombre,
        email=sanitized_email,
        password_hash=password_hash,
        is_admin=user_create.is_admin,
        role=user_create.role
    )
    
    session.add(new_user)
    session.commit()
    session.refresh(new_user)
    
    if new_user.id is None:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Error del sistema: usuario no guardado correctamente"
        )
    
    return UserPublic(
        id=new_user.id,
        nombre=new_user.nombre,
        email=new_user.email,
        is_admin=new_user.is_admin,
        is_active=new_user.is_active,
        role=new_user.role,
        fecha_registro=new_user.fecha_registro
    )

@router.get("/users", response_model=List[UserPublic])
async def get_users(
    admin_user: AdminUser,
    session: DatabaseSession,
    skip: int = 0,
    limit: int = 100
):
    """
    Listar todos los usuarios (solo administradores)
    """
    users = session.exec(
        select(DropiUser)
        .offset(skip)
        .limit(limit)
    ).all()
    
    user_list = []
    for user in users:
        if user.id is None:
            continue  # Saltar usuarios con datos corruptos
        user_list.append(UserPublic(
            id=user.id,
            nombre=user.nombre,
            email=user.email,
            is_admin=user.is_admin,
            is_active=user.is_active,
            role=user.role,
            fecha_registro=user.fecha_registro
        ))
    return user_list

@router.get("/users/{user_id}", response_model=UserPublic)
async def get_user(
    user_id: int,
    admin_user: AdminUser,
    session: DatabaseSession
):
    """
    Obtener usuario por ID (solo administradores)
    """
    user = session.get(DropiUser, user_id)
    
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Usuario no encontrado"
        )
    
    if user.id is None:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Error del sistema: usuario con datos corruptos"
        )
    
    return UserPublic(
        id=user.id,
        nombre=user.nombre,
        email=user.email,
        is_admin=user.is_admin,
        is_active=user.is_active,
        role=user.role,
        fecha_registro=user.fecha_registro
    )

@router.put("/users/{user_id}", response_model=UserPublic)
async def update_user(
    user_id: int,
    user_update: UserUpdate,
    admin_user: AdminUser,
    session: DatabaseSession,
    auth_service: AuthService = Depends(get_auth_service)
):
    """
    Actualizar usuario por ID (solo administradores)
    """
    user = session.get(DropiUser, user_id)
    
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Usuario no encontrado"
        )
    
    update_data = user_update.model_dump(exclude_unset=True)
    
    # Manejar cambio de contraseña
    new_password = update_data.pop('password', None)
    
    # Actualizar campos
    for field, value in update_data.items():
        if hasattr(user, field):
            setattr(user, field, value)
    
    # Actualizar contraseña si se proporcionó
    if new_password:
        user.password_hash = auth_service.get_password_hash(new_password)
    
    session.add(user)
    session.commit()
    session.refresh(user)
    
    if user.id is None:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Error del sistema: usuario sin ID válido"
        )
    
    return UserPublic(
        id=user.id,
        nombre=user.nombre,
        email=user.email,
        is_admin=user.is_admin,
        is_active=user.is_active,
        role=user.role,
        fecha_registro=user.fecha_registro
    )

@router.delete("/users/{user_id}")
async def deactivate_user(
    user_id: int,
    admin_user: AdminUser,
    session: DatabaseSession
):
    """
    Desactivar usuario (soft delete, solo administradores)
    """
    user = session.get(DropiUser, user_id)
    
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Usuario no encontrado"
        )
    
    if user.id == admin_user.id:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="No puedes desactivar tu propia cuenta"
        )
    
    user.is_active = False
    session.add(user)
    session.commit()
    
    return {"message": f"Usuario {user.nombre} desactivado exitosamente"}

@router.post("/users/{user_id}/reset-password")
async def reset_user_password(
    user_id: int,
    new_password: str,
    admin_user: AdminUser,
    session: DatabaseSession,
    auth_service: AuthService = Depends(get_auth_service)
):
    """
    Resetear contraseña de usuario (solo administradores)
    """
    user = session.get(DropiUser, user_id)
    
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Usuario no encontrado"
        )
    
    # Actualizar contraseña
    user.password_hash = auth_service.get_password_hash(new_password)
    session.add(user)
    session.commit()
    
    return {"message": f"Contraseña de {user.nombre} actualizada exitosamente"}

@router.post("/providers", response_model=UserPublic)
async def create_provider_user(
    user_create: UserCreate,
    admin_user: AdminUser,
    session: DatabaseSession,
    auth_service: AuthService = Depends(get_auth_service)
):
    """
    Crear nuevo usuario proveedor (solo administradores)
    Los proveedores NO pueden tener email @dropi.co
    """
    # Sanitizar entrada
    sanitized_email = sanitize_form_input(user_create.email, 120)
    sanitized_nombre = sanitize_form_input(user_create.nombre, 150)
    
    # Validar que el proveedor NO use dominio @dropi.co
    if sanitized_email.endswith("@dropi.co"):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Proveedores no pueden usar email @dropi.co. Use un email corporativo del proveedor."
        )
    
    # Verificar que el email no existe
    existing_user = session.exec(
        select(DropiUser).where(DropiUser.email == sanitized_email)
    ).first()
    
    if existing_user:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Usuario con este email ya existe"
        )
    
    # Crear hash de contraseña
    password_hash = auth_service.get_password_hash(user_create.password)
    
    # Crear nuevo usuario proveedor
    new_user = DropiUser(
        nombre=sanitized_nombre,
        email=sanitized_email,
        password_hash=password_hash,
        is_admin=False,  # Proveedores nunca son admin
        role=UserRole.PROVIDER
    )
    
    session.add(new_user)
    session.commit()
    session.refresh(new_user)
    
    if new_user.id is None:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Error del sistema: usuario no guardado correctamente"
        )
    
    return UserPublic(
        id=new_user.id,
        nombre=new_user.nombre,
        email=new_user.email,
        is_admin=new_user.is_admin,
        is_active=new_user.is_active,
        role=new_user.role,
        fecha_registro=new_user.fecha_registro
    )