"""
Configuración de Content Security Policy (CSP) Segura para DROPI Backend
Elimina vectores de ataque XSS y mejora la postura de seguridad
"""

from typing import Dict, List, Any
from app.core.config import get_settings

class SecureCSPConfig:
    """
    Configuración de CSP segura sin 'unsafe-inline' ni 'unsafe-eval'
    """
    
    @staticmethod
    def get_production_csp() -> Dict[str, List[str]]:
        """
        CSP para producción (más estricta)
        """
        return {
            "default-src": ["'none'"],  # Denegar todo por defecto
            
            # Scripts: Solo desde self, nada inline
            "script-src": [
                "'self'",
                "https://www.googletagmanager.com",
                "https://challenges.cloudflare.com"
            ],
            
            # Estilos: Solo desde self y fuentes confiables
            "style-src": [
                "'self'",
                "https://fonts.googleapis.com",
                "https://cdn.jsdelivr.net"
            ],
            
            # Fuentes: Solo Google Fonts
            "font-src": [
                "'self'",
                "https://fonts.gstatic.com"
            ],
            
            # Imágenes: Self y GCS
            "img-src": [
                "'self'",
                "data:",  # Para iconos base64
                "https://storage.googleapis.com",
                "https://www.googletagmanager.com"
            ],
            
            # Conexiones: Solo DROPI y servicios necesarios
            "connect-src": [
                "'self'",
                "https://storage.googleapis.com",
                "https://www.google-analytics.com",
                "https://www.googletagmanager.com"
            ],
            
            # Multimedia: Solo self
            "media-src": ["'self'"],
            
            # Objetos: Denegar completamente
            "object-src": ["'none'"],
            
            # Frames: Denegar completamente (clickjacking)
            "frame-src": ["'none'"],
            "frame-ancestors": ["'none'"],
            
            # Formularios: Solo a self
            "form-action": ["'self'"],
            
            # Base URI: Solo self
            "base-uri": ["'self'"],
            
            # Web Workers
            "worker-src": ["'self'"],
            
            # Manifest
            "manifest-src": ["'self'"],
            
            # Navegación: Restricciones
            "navigate-to": ["'self'"],
            
            # Upgrade insecure requests en producción
            "upgrade-insecure-requests": []
        }
    
    @staticmethod
    def get_development_csp() -> Dict[str, List[str]]:
        """
        CSP para desarrollo (menos estricta para facilitar debug)
        """
        production_csp = SecureCSPConfig.get_production_csp()
        
        # Agregar localhost para desarrollo
        production_csp["connect-src"].extend([
            "http://localhost:*",
            "https://localhost:*",
            "ws://localhost:*",
            "wss://localhost:*"
        ])
        
        # Mantener seguridad incluso en desarrollo
        # No agregamos unsafe-eval por seguridad
        
        # No upgrade insecure requests en desarrollo
        production_csp.pop("upgrade-insecure-requests", None)
        
        return production_csp
    
    @staticmethod
    def get_nonce_based_csp(nonce: str) -> Dict[str, List[str]]:
        """
        CSP basada en nonces para máxima seguridad
        """
        base_csp = SecureCSPConfig.get_production_csp()
        
        # Usar nonces para scripts y estilos inline
        base_csp["script-src"] = [
            "'self'",
            f"'nonce-{nonce}'",
            "https://www.googletagmanager.com"
        ]
        
        base_csp["style-src"] = [
            "'self'",
            f"'nonce-{nonce}'",
            "https://fonts.googleapis.com"
        ]
        
        return base_csp
    
    @staticmethod
    def generate_csp_header(csp_dict: Dict[str, List[str]]) -> str:
        """
        Generar header CSP desde diccionario
        """
        directives = []
        
        for directive, sources in csp_dict.items():
            if sources:  # Solo agregar si hay fuentes
                sources_str = " ".join(sources)
                directives.append(f"{directive} {sources_str}")
            else:
                # Directiva sin valores (como upgrade-insecure-requests)
                directives.append(directive)
        
        return "; ".join(directives)
    
    @staticmethod
    def validate_csp_config(csp_dict: Dict[str, List[str]]) -> List[str]:
        """
        Validar configuración CSP y retornar warnings
        """
        warnings = []
        
        # Verificar directivas peligrosas
        dangerous_values = ["'unsafe-inline'", "'unsafe-eval'", "'unsafe-hashes'"]
        
        for directive, sources in csp_dict.items():
            for source in sources:
                if source in dangerous_values:
                    warnings.append(f"⚠️ Directiva peligrosa en {directive}: {source}")
        
        # Verificar que existan directivas críticas
        critical_directives = ["default-src", "script-src", "object-src", "frame-ancestors"]
        for directive in critical_directives:
            if directive not in csp_dict:
                warnings.append(f"⚠️ Falta directiva crítica: {directive}")
        
        # Verificar configuraciones específicas
        if csp_dict.get("object-src") != ["'none'"]:
            warnings.append("⚠️ object-src debería ser 'none' para prevenir Flash/plugins")
        
        if csp_dict.get("frame-ancestors") != ["'none'"]:
            warnings.append("⚠️ frame-ancestors debería ser 'none' para prevenir clickjacking")
        
        return warnings

def get_csp_for_environment() -> Dict[str, List[str]]:
    """
    Obtener CSP apropiada según el entorno
    """
    settings = get_settings()
    
    if settings.is_production:
        return SecureCSPConfig.get_production_csp()
    else:
        return SecureCSPConfig.get_development_csp()

def audit_current_csp() -> Dict[str, Any]:
    """
    Auditar la configuración CSP actual
    """
    settings = get_settings()
    current_csp = settings.csp_policy
    warnings = SecureCSPConfig.validate_csp_config(current_csp)
    
    return {
        "current_csp": current_csp,
        "warnings": warnings,
        "recommendation": "Use SecureCSPConfig.get_production_csp() for better security",
        "dangerous_directives": len([w for w in warnings if "'unsafe-" in w])
    }