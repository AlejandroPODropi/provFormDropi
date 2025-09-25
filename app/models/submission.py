"""
Modelos de datos para el sistema de validación
Modern type-safe models with SQLModel and Pydantic validation
"""

from datetime import datetime
from enum import Enum
from typing import Optional, List
from sqlmodel import SQLModel, Field, Relationship
from pydantic import EmailStr, validator

class ProviderType(str, Enum):
    """Tipo de proveedor - Natural o Jurídico"""
    NATURAL = "Natural"
    JURIDICO = "Jurídico"

class SubmissionStatus(str, Enum):
    """Estado de la validación del proveedor"""
    PENDIENTE = "pendiente"
    APROBADO = "aprobado" 
    RECHAZADO = "rechazado"

class UserRole(str, Enum):
    """Roles de usuario en el sistema"""
    ADMIN = "admin"
    VALIDATOR = "validator"  # Empleados Dropi que validan
    PROVIDER = "provider"    # Proveedores externos (futuro)

# Modelos base para respuestas API
class DropiUserBase(SQLModel):
    """Campos base para usuarios del sistema"""
    nombre: str = Field(max_length=150, description="Nombre completo del usuario")
    email: EmailStr = Field(description="Email del usuario")
    is_admin: bool = Field(default=False, description="Es administrador del sistema")
    is_active: bool = Field(default=True, description="Usuario activo")
    role: UserRole = Field(default=UserRole.VALIDATOR, description="Rol del usuario")
    
    @validator('email')
    def validate_email_by_role(cls, v, values):
        """Validar email según el rol del usuario"""
        from app.validators.user_validators import validate_email_for_role
        
        role = values.get('role', UserRole.VALIDATOR)
        email_str = str(v)
        
        if not validate_email_for_role(email_str, role.value):
            if role in [UserRole.ADMIN, UserRole.VALIDATOR]:
                raise ValueError('Empleados DROPI deben usar email @dropi.co')
            elif role == UserRole.PROVIDER:
                raise ValueError('Proveedores no pueden usar email @dropi.co')
        
        return v

class DropiUserCreate(DropiUserBase):
    """Esquema para crear usuarios Dropi"""
    password: str = Field(min_length=8, description="Contraseña (mínimo 8 caracteres)")

class DropiUserUpdate(SQLModel):
    """Esquema para actualizar usuarios Dropi"""
    nombre: Optional[str] = None
    email: Optional[EmailStr] = None
    is_admin: Optional[bool] = None
    is_active: Optional[bool] = None
    role: Optional[UserRole] = None
    password: Optional[str] = None

class DropiUserPublic(DropiUserBase):
    """Esquema público de usuarios (sin password)"""
    id: int
    fecha_registro: datetime

# Modelo de tabla para usuarios
class DropiUser(DropiUserBase, table=True):
    """
    Empleados de Dropi encargados de validar proveedores
    Tabla: dropi_user
    """
    __tablename__ = 'dropi_user'  # type: ignore
    
    id: Optional[int] = Field(default=None, primary_key=True)
    password_hash: str = Field(description="Hash de la contraseña")
    fecha_registro: datetime = Field(default_factory=datetime.utcnow, description="Fecha de registro")
    
    # Relaciones
    submissions: List["Submission"] = Relationship(back_populates="dropi_user")
    
    def __repr__(self):
        return f"<DropiUser {self.nombre}>"

# Modelos para submissions
class SubmissionBase(SQLModel):
    """Campos base para validaciones de proveedores"""
    proveedor_nombre: str = Field(max_length=150, description="Nombre del proveedor")
    proveedor_tipo: ProviderType = Field(description="Tipo de proveedor")
    proveedor_identificacion: str = Field(max_length=50, description="Identificación del proveedor")
    proveedor_email: EmailStr = Field(description="Email del proveedor")
    proveedor_pais: str = Field(max_length=50, description="País del proveedor")
    drive_folder_id: str = Field(max_length=100, description="ID de carpeta en Google Drive")
    status: SubmissionStatus = Field(default=SubmissionStatus.PENDIENTE, description="Estado de la validación")

class SubmissionCreate(SubmissionBase):
    """Esquema para crear validaciones"""
    dropi_user_id: int = Field(description="ID del usuario Dropi que realiza la validación")

class SubmissionUpdate(SQLModel):
    """Esquema para actualizar validaciones"""
    status: Optional[SubmissionStatus] = None
    proveedor_nombre: Optional[str] = None
    proveedor_email: Optional[EmailStr] = None
    proveedor_pais: Optional[str] = None

class SubmissionPublic(SubmissionBase):
    """Esquema público de validaciones"""
    id: int
    dropi_user_id: int
    timestamp: datetime
    dropi_user: Optional[DropiUserPublic] = None

# Modelo de tabla para submissions
class Submission(SubmissionBase, table=True):
    """
    Validación de un proveedor realizada por un empleado de Dropi
    Tabla: submission
    """
    __tablename__ = 'submission'  # type: ignore
    
    id: Optional[int] = Field(default=None, primary_key=True)
    dropi_user_id: int = Field(foreign_key="dropi_user.id", description="ID del usuario Dropi")
    timestamp: datetime = Field(default_factory=datetime.utcnow, description="Fecha de creación")
    
    # Relaciones
    dropi_user: Optional[DropiUser] = Relationship(back_populates="submissions")
    field_responses: List["FieldResponse"] = Relationship(back_populates="submission")
    
    def __repr__(self):
        return f"<Submission {self.id} - {self.proveedor_nombre}>"

# Modelos para respuestas de campos
class FieldResponseBase(SQLModel):
    """Campos base para respuestas de formulario"""
    field_key: str = Field(max_length=100, description="Clave del campo")
    field_label: str = Field(max_length=200, description="Etiqueta del campo")
    value_text: Optional[str] = Field(default=None, description="Valor de texto")
    file_drive_id: Optional[str] = Field(default=None, max_length=100, description="ID de archivo en Drive")
    file_name: Optional[str] = Field(default=None, max_length=200, description="Nombre del archivo")

class FieldResponseCreate(FieldResponseBase):
    """Esquema para crear respuestas de campo"""
    submission_id: int = Field(description="ID de la validación")

class FieldResponseUpdate(SQLModel):
    """Esquema para actualizar respuestas de campo"""
    value_text: Optional[str] = None
    file_drive_id: Optional[str] = None
    file_name: Optional[str] = None

class FieldResponsePublic(FieldResponseBase):
    """Esquema público de respuestas de campo"""
    id: int
    submission_id: int

# Modelo de tabla para field responses
class FieldResponse(FieldResponseBase, table=True):
    """
    Respuesta individual a un campo del formulario de validación
    Tabla: field_response
    """
    __tablename__ = 'field_response'  # type: ignore
    
    id: Optional[int] = Field(default=None, primary_key=True)
    submission_id: int = Field(foreign_key="submission.id", description="ID de la validación")
    
    # Relaciones
    submission: Optional[Submission] = Relationship(back_populates="field_responses")
    
    def __repr__(self):
        return f"<FieldResponse {self.field_key} for Submission {self.submission_id}>"

# Esquemas extendidos para respuestas completas
class SubmissionWithResponses(SubmissionPublic):
    """Validación con todas sus respuestas de campo"""
    field_responses: List[FieldResponsePublic] = []

class SubmissionSummary(SQLModel):
    """Resumen de validación para listados"""
    id: int
    proveedor_nombre: str
    proveedor_tipo: ProviderType
    status: SubmissionStatus
    timestamp: datetime
    dropi_user_nombre: str
    responses_count: int