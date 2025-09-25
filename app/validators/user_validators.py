"""
Funciones de validación específicas por tipo de usuario
"""

from enum import Enum
from typing import Optional

class UserType(str, Enum):
    """Tipo de usuario en el sistema"""
    DROPI_EMPLOYEE = "dropi_employee"  # Admin, Validator
    PROVIDER = "provider"              # Proveedores externos

def validate_email_by_user_type(email: str, user_type: UserType) -> bool:
    """
    Valida email según el tipo de usuario
    
    Args:
        email: Email a validar
        user_type: Tipo de usuario (empleado DROPI o proveedor)
    
    Returns:
        bool: True si el email es válido para el tipo de usuario
    """
    if not email or '@' not in email:
        return False
    
    domain = email.split('@')[1].lower()
    
    if user_type == UserType.DROPI_EMPLOYEE:
        # Empleados DROPI deben tener email @dropi.co
        return domain == 'dropi.co'
    elif user_type == UserType.PROVIDER:
        # Proveedores pueden tener cualquier dominio EXCEPTO @dropi.co
        return domain != 'dropi.co'
    
    return False

def get_user_type_from_role(role: str) -> UserType:
    """
    Determina el tipo de usuario basado en el rol
    
    Args:
        role: Rol del usuario (admin, validator, provider)
    
    Returns:
        UserType: Tipo de usuario correspondiente
    """
    if role.lower() in ['admin', 'validator']:
        return UserType.DROPI_EMPLOYEE
    elif role.lower() == 'provider':
        return UserType.PROVIDER
    else:
        raise ValueError(f"Rol no reconocido: {role}")

def validate_email_for_role(email: str, role: str) -> bool:
    """
    Valida email para un rol específico
    
    Args:
        email: Email a validar
        role: Rol del usuario
    
    Returns:
        bool: True si el email es válido para el rol
    """
    try:
        user_type = get_user_type_from_role(role)
        return validate_email_by_user_type(email, user_type)
    except ValueError:
        return False