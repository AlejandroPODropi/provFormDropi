"""
Servicio de autenticación JWT mejorado
Incluye blacklist de tokens, refresh tokens y validaciones robustas
"""

from datetime import datetime, timedelta
from typing import Optional, Union, Set, Dict, Any
from jose import JWTError, jwt
from passlib.context import CryptContext
from sqlmodel import Session, select
import secrets
import hashlib
import logging

from app.core.config import get_settings
from app.core.database import get_engine
from app.models.submission import DropiUser
from app.models.user import Token, TokenData, UserPublic

# Configure logging
security_logger = logging.getLogger("dropi.security")

# Password hashing - Using bcrypt for better security
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

class AuthService:
    """Servicio de autenticación y autorización mejorado"""
    
    def __init__(self):
        self.settings = get_settings()
        self.engine = get_engine()
        
        # Token blacklist (en memoria - en producción usar Redis)
        self.blacklisted_tokens: Set[str] = set()
        
        # Refresh tokens activos (en memoria - en producción usar DB)
        self.active_refresh_tokens: Dict[str, Dict[str, Any]] = {}
        
        # Failed login attempts tracking
        self.failed_attempts: Dict[str, Dict[str, Any]] = {}
        
        # Token version tracking (para invalidar todos los tokens del usuario)
        self.user_token_versions: Dict[int, int] = {}
    
    def verify_password(self, plain_password: str, hashed_password: str) -> bool:
        """Verificar contraseña contra hash"""
        return pwd_context.verify(plain_password, hashed_password)
    
    def get_password_hash(self, password: str) -> str:
        """Generar hash de contraseña"""
        return pwd_context.hash(password)
    
    def authenticate_user(self, email: str, password: str) -> Optional[DropiUser]:
        """
        Autenticar usuario con protección contra ataques de fuerza bruta
        """
        # Check failed attempts first
        if not self._check_failed_attempts(email):
            return None
        
        with Session(self.engine) as session:
            statement = select(DropiUser).where(
                DropiUser.email == email,
                DropiUser.is_active == True
            )
            user = session.exec(statement).first()
            
            if not user:
                self._record_failed_attempt(email)
                return None
            
            if not self.verify_password(password, user.password_hash):
                self._record_failed_attempt(email)
                return None
            
            # Reset failed attempts on successful login
            self._reset_failed_attempts(email)
            
            return user
    
    def _get_token_hash(self, token: str) -> str:
        """Generar hash del token para blacklist"""
        return hashlib.sha256(token.encode()).hexdigest()
    
    def _is_token_blacklisted(self, token: str) -> bool:
        """Verificar si el token está en blacklist"""
        token_hash = self._get_token_hash(token)
        return token_hash in self.blacklisted_tokens
    
    def blacklist_token(self, token: str) -> None:
        """Añadir token a blacklist (logout)"""
        token_hash = self._get_token_hash(token)
        self.blacklisted_tokens.add(token_hash)
        security_logger.info(f"Token added to blacklist: {token_hash[:16]}...")
    
    def _check_failed_attempts(self, email: str) -> bool:
        """Verificar intentos fallidos de login (rate limiting)"""
        now = datetime.utcnow()
        attempts_data = self.failed_attempts.get(email, {"count": 0, "last_attempt": now})
        
        # Reset counter if last attempt was more than 15 minutes ago
        if (now - attempts_data["last_attempt"]).total_seconds() > 900:  # 15 minutes
            self.failed_attempts[email] = {"count": 0, "last_attempt": now}
            return True
        
        # Block if too many attempts
        if attempts_data["count"] >= 5:
            security_logger.warning(f"Too many failed login attempts for: {email}")
            return False
        
        return True
    
    def _record_failed_attempt(self, email: str) -> None:
        """Registrar intento fallido de login"""
        now = datetime.utcnow()
        if email in self.failed_attempts:
            self.failed_attempts[email]["count"] += 1
            self.failed_attempts[email]["last_attempt"] = now
        else:
            self.failed_attempts[email] = {"count": 1, "last_attempt": now}
        
        security_logger.warning(f"Failed login attempt for: {email}")
    
    def _reset_failed_attempts(self, email: str) -> None:
        """Reset failed attempts after successful login"""
        if email in self.failed_attempts:
            del self.failed_attempts[email]
    
    def _get_user_token_version(self, user_id: int) -> int:
        """Obtener versión actual de tokens del usuario"""
        return self.user_token_versions.get(user_id, 1)
    
    def _increment_user_token_version(self, user_id: int) -> int:
        """Incrementar versión de tokens (invalida tokens existentes)"""
        current_version = self.user_token_versions.get(user_id, 1)
        new_version = current_version + 1
        self.user_token_versions[user_id] = new_version
        security_logger.info(f"Token version incremented for user {user_id}: v{new_version}")
        return new_version
    
    def create_access_token(self, user: DropiUser) -> str:
        """
        Crear JWT access token para un usuario con validaciones mejoradas
        """
        if user.id is None:
            raise ValueError("No se puede crear token para usuario sin ID válido")
        
        expires_delta = timedelta(minutes=self.settings.access_token_expire_minutes)
        expire = datetime.utcnow() + expires_delta
        now = datetime.utcnow()
        
        # Get current token version for user
        token_version = self._get_user_token_version(user.id)
        
        to_encode = {
            "sub": str(user.id),  # Subject (user ID)
            "email": user.email,
            "role": user.role.value,
            "exp": expire,
            "iat": now,
            "nbf": now,  # Not before
            "iss": "dropi-validacion-api",  # Issuer
            "aud": "dropi-validacion-frontend",  # Audience
            "jti": secrets.token_urlsafe(16),  # JWT ID (unique)
            "token_version": token_version,  # Token version
            "user_agent_hash": hashlib.sha256(
                "default".encode()  # En un middleware real obtendríamos el user-agent
            ).hexdigest()[:16]
        }
        
        encoded_jwt = jwt.encode(
            to_encode, 
            self.settings.secret_key, 
            algorithm=self.settings.algorithm
        )
        return encoded_jwt
    
    def verify_token(self, token: str) -> Optional[TokenData]:
        """
        Verificar y decodificar JWT token con validaciones mejoradas
        """
        try:
            # Check if token is blacklisted first
            if self._is_token_blacklisted(token):
                security_logger.warning("Attempted use of blacklisted token")
                return None
            
            payload = jwt.decode(
                token, 
                self.settings.secret_key, 
                algorithms=[self.settings.algorithm],
                audience="dropi-validacion-frontend"
            )
            
            user_id_str = payload.get("sub")
            email = payload.get("email")
            role = payload.get("role")
            exp = payload.get("exp")
            token_version = payload.get("token_version", 1)
            jti = payload.get("jti")
            
            if not user_id_str or not email:
                security_logger.warning("Token missing required fields")
                return None
            
            user_id = int(user_id_str)
            
            # Verificar versión del token
            current_version = self._get_user_token_version(user_id)
            if token_version < current_version:
                security_logger.warning(f"Outdated token version for user {user_id}")
                return None
            
            # Verificar que no haya expirado
            if exp and datetime.fromtimestamp(exp) < datetime.utcnow():
                security_logger.info(f"Expired token for user {user_id}")
                return None
            
            # Verificar nbf (not before) - token no válido aún
            nbf = payload.get("nbf")
            if nbf and datetime.fromtimestamp(nbf) > datetime.utcnow():
                security_logger.warning(f"Token not yet valid for user {user_id}")
                return None
            
            from app.models.submission import UserRole
            
            # Convertir role string a UserRole enum
            user_role = UserRole(role) if role else UserRole.VALIDATOR
            
            return TokenData(
                user_id=user_id,
                email=email,
                role=user_role,
                exp=exp or 0
            )
            
        except JWTError as e:
            security_logger.warning(f"JWT decode error: {str(e)}")
            return None
        except Exception as e:
            security_logger.error(f"Unexpected error in token verification: {str(e)}")
            return None
    
    def get_current_user(self, token: str) -> Optional[DropiUser]:
        """
        Obtener usuario actual desde token JWT
        Para usar como dependency en FastAPI
        """
        token_data = self.verify_token(token)
        if not token_data:
            return None
        
        with Session(self.engine) as session:
            user = session.get(DropiUser, token_data.user_id)
            if not user or not user.is_active:
                return None
            return user
    
    def create_user(self, email: str, password: str, nombre: str, 
                   is_admin: bool = False, role: str = "validator") -> DropiUser:
        """
        Crear nuevo usuario Dropi
        """
        password_hash = self.get_password_hash(password)
        
        with Session(self.engine) as session:
            # Verificar que no exista el email
            existing_user = session.exec(
                select(DropiUser).where(DropiUser.email == email)
            ).first()
            
            if existing_user:
                raise ValueError(f"Usuario con email {email} ya existe")
            
            # Crear nuevo usuario
            from app.models.submission import UserRole
            user_role = UserRole(role) if isinstance(role, str) else role
            
            user = DropiUser(
                email=email,
                password_hash=password_hash,
                nombre=nombre,
                is_admin=is_admin,
                role=user_role
            )
            
            session.add(user)
            session.commit()
            session.refresh(user)
            
            return user
    
    def login(self, email: str, password: str) -> Optional[Token]:
        """
        Proceso completo de login
        Retorna token si las credenciales son válidas
        """
        user = self.authenticate_user(email, password)
        if not user:
            return None
        
        access_token = self.create_access_token(user)
        
        if user.id is None:
            raise ValueError("No se puede crear token para usuario sin ID válido")
        
        return Token(
            access_token=access_token,
            token_type="bearer",
            expires_in=self.settings.access_token_expire_minutes * 60,  # seconds
            user=UserPublic(
                id=user.id,
                nombre=user.nombre,
                email=user.email,
                is_admin=user.is_admin,
                is_active=user.is_active,
                role=user.role,
                fecha_registro=user.fecha_registro
            )
        )
    
    def update_password(self, user_id: int, old_password: str, new_password: str) -> bool:
        """
        Actualizar contraseña de usuario
        """
        with Session(self.engine) as session:
            user = session.get(DropiUser, user_id)
            
            if not user:
                return False
            
            # Verificar contraseña actual
            if not self.verify_password(old_password, user.password_hash):
                return False
            
            # Actualizar con nueva contraseña
            user.password_hash = self.get_password_hash(new_password)
            session.add(user)
            session.commit()
            
            return True
    
    def deactivate_user(self, user_id: int) -> bool:
        """
        Desactivar usuario (soft delete)
        """
        with Session(self.engine) as session:
            user = session.get(DropiUser, user_id)
            
            if not user:
                return False
            
            user.is_active = False
            session.add(user)
            session.commit()
            
            return True
    
    def reset_password(self, user_id: int, new_password: str) -> bool:
        """
        Reset de contraseña por administrador - invalida tokens existentes
        """
        with Session(self.engine) as session:
            user = session.get(DropiUser, user_id)
            
            if not user:
                return False
            
            user.password_hash = self.get_password_hash(new_password)
            session.add(user)
            session.commit()
            
            # Invalidate all existing tokens for this user
            self._increment_user_token_version(user_id)
            
            return True
    
    def logout_user(self, token: str) -> bool:
        """
        Logout individual - añade token a blacklist
        """
        if token:
            self.blacklist_token(token)
            return True
        return False
    
    def logout_all_sessions(self, user_id: int) -> bool:
        """
        Logout de todas las sesiones - incrementa versión de token
        """
        self._increment_user_token_version(user_id)
        security_logger.info(f"All sessions invalidated for user {user_id}")
        return True
    
    def create_refresh_token(self, user: DropiUser) -> str:
        """
        Crear refresh token de larga duración
        """
        refresh_token = secrets.token_urlsafe(32)
        expires = datetime.utcnow() + timedelta(days=7)  # 7 days
        
        self.active_refresh_tokens[refresh_token] = {
            "user_id": user.id,
            "expires": expires,
            "created": datetime.utcnow()
        }
        
        return refresh_token
    
    def verify_refresh_token(self, refresh_token: str) -> Optional[DropiUser]:
        """
        Verificar refresh token y retornar usuario
        """
        token_data = self.active_refresh_tokens.get(refresh_token)
        
        if not token_data:
            return None
        
        if datetime.utcnow() > token_data["expires"]:
            # Remove expired token
            del self.active_refresh_tokens[refresh_token]
            return None
        
        with Session(self.engine) as session:
            user = session.get(DropiUser, token_data["user_id"])
            if user and user.is_active:
                return user
        
        return None
    
    def revoke_refresh_token(self, refresh_token: str) -> bool:
        """
        Revocar refresh token específico
        """
        if refresh_token in self.active_refresh_tokens:
            del self.active_refresh_tokens[refresh_token]
            return True
        return False
    
    def get_security_stats(self) -> Dict[str, Any]:
        """
        Obtener estadísticas de seguridad para monitoreo
        """
        now = datetime.utcnow()
        
        # Clean expired refresh tokens
        expired_refresh = []
        for token, data in self.active_refresh_tokens.items():
            if now > data["expires"]:
                expired_refresh.append(token)
        
        for token in expired_refresh:
            del self.active_refresh_tokens[token]
        
        return {
            "blacklisted_tokens": len(self.blacklisted_tokens),
            "active_refresh_tokens": len(self.active_refresh_tokens),
            "failed_attempts_tracked": len(self.failed_attempts),
            "user_token_versions": len(self.user_token_versions)
        }

# Global auth service instance
_auth_service: Optional[AuthService] = None

def get_auth_service() -> AuthService:
    """Get authentication service (singleton pattern)"""
    global _auth_service
    if _auth_service is None:
        _auth_service = AuthService()
    return _auth_service