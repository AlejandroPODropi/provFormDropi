"""
Módulo de Sanitización y Validación de Entrada - DROPI Backend
Implementa validaciones robustas contra inyecciones y ataques
"""

import re
import html
import logging
from typing import Any, Dict, List, Optional, Union
from pathlib import Path
from fastapi import HTTPException, UploadFile
from pydantic import validator
import os

logger = logging.getLogger(__name__)

# Importaciones opcionales para funcionalidades avanzadas
try:
    import bleach  # type: ignore
    BLEACH_AVAILABLE = True
except ImportError:
    BLEACH_AVAILABLE = False

try:
    import magic
    MAGIC_AVAILABLE = True
except ImportError:
    MAGIC_AVAILABLE = False

class InputSanitizer:
    """Clase principal para sanitización de todas las entradas"""
    
    # Caracteres peligrosos para SQL y XSS
    DANGEROUS_PATTERNS = [
        r"(\b(SELECT|INSERT|UPDATE|DELETE|DROP|CREATE|ALTER|EXEC|EXECUTE|UNION|SCRIPT|JAVASCRIPT|ONLOAD|ONERROR)\b)",
        r"(<script|<iframe|<object|<embed|<form|javascript:|data:text/html|vbscript:)",
        r"(union\s+select|drop\s+table|--|\s+or\s+1=1|\s+and\s+1=1)",
        r"(\${|<%|%>|<?php|\?>)",
    ]
    
    # Extensiones de archivo permitidas
    ALLOWED_EXTENSIONS = {'.pdf', '.jpg', '.jpeg', '.png', '.xlsx'}
    
    # MIME types válidos
    ALLOWED_MIME_TYPES = {
        'application/pdf',
        'image/jpeg', 
        'image/jpg',
        'image/png',
        'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'
    }
    
    # Tamaño máximo por archivo (16MB)
    MAX_FILE_SIZE = 16 * 1024 * 1024
    
    @staticmethod
    def sanitize_string(input_str: str, max_length: int = 1000) -> str:
        """
        Sanitiza cadenas de texto eliminando caracteres peligrosos
        """
        if not input_str:
            return ""
            
        # Truncar si es demasiado largo
        if len(input_str) > max_length:
            input_str = input_str[:max_length]
        
        # HTML escape básico
        sanitized = html.escape(input_str)
        
        # Remover patrones peligrosos
        for pattern in InputSanitizer.DANGEROUS_PATTERNS:
            sanitized = re.sub(pattern, '', sanitized, flags=re.IGNORECASE)
        
        # Blanquear HTML con bleach (más estricto) si está disponible
        if BLEACH_AVAILABLE:
            sanitized = bleach.clean(  # type: ignore
                sanitized,
                tags=[],  # No permitir tags HTML
                attributes={},  # No permitir atributos
                strip=True
            )
        
        return sanitized.strip()
    
    @staticmethod
    def sanitize_sql_search(search_term: str) -> str:
        """
        Sanitiza términos de búsqueda específicamente para SQL
        """
        if not search_term:
            return ""
        
        # Remover caracteres SQL peligrosos
        dangerous_chars = ["'", '"', ";", "--", "/*", "*/", "xp_", "sp_", "union", "select", "drop", "insert", "update", "delete"]
        
        sanitized = search_term.lower()
        for char in dangerous_chars:
            sanitized = sanitized.replace(char, "")
        
        # Solo permitir alfanuméricos, espacios, guiones y puntos
        sanitized = re.sub(r'[^a-zA-Z0-9\s\-\.]', '', sanitized)
        
        return sanitized.strip()[:100]  # Máximo 100 caracteres
    
    @staticmethod
    def validate_email_domain(email: str, allowed_domains: Optional[List[str]] = None) -> bool:
        """
        Valida que el email pertenezca a dominios permitidos
        """
        if not email or '@' not in email:
            return False
        
        if allowed_domains is None:
            allowed_domains = ['dropi.co']
        
        domain = email.split('@')[1].lower()
        return domain in allowed_domains
    
    @staticmethod
    async def validate_file_upload(file_storage: UploadFile) -> Dict[str, Any]:
        """
        Validación completa de archivos subidos con escaneo de seguridad
        """
        if not file_storage or not file_storage.filename:
            raise HTTPException(status_code=400, detail="Archivo requerido")
        
        filename = file_storage.filename.lower()
        
        # 1. Validar extensión
        file_ext = Path(filename).suffix
        if file_ext not in InputSanitizer.ALLOWED_EXTENSIONS:
            raise HTTPException(
                status_code=400, 
                detail=f"Extensión no permitida. Solo: {', '.join(InputSanitizer.ALLOWED_EXTENSIONS)}"
            )
        
        # 2. Validar nombre de archivo
        safe_filename = InputSanitizer.sanitize_filename(file_storage.filename)
        if not safe_filename:
            raise HTTPException(status_code=400, detail="Nombre de archivo inválido")
        
        # 3. Validar tamaño leyendo el contenido
        await file_storage.seek(0)
        content = await file_storage.read()
        file_size = len(content)
        
        if file_size > InputSanitizer.MAX_FILE_SIZE:
            raise HTTPException(status_code=400, detail="Archivo demasiado grande (máximo 16MB)")
        
        # 4. Validar MIME type (si está disponible)
        if hasattr(file_storage, 'content_type') and file_storage.content_type:
            if file_storage.content_type not in InputSanitizer.ALLOWED_MIME_TYPES:
                raise HTTPException(status_code=400, detail="Tipo de archivo no permitido")
        
        # 5. Análisis básico de contenido (validación de headers de archivo)
        if content:
            # Verificar firmas de archivo básicas
            if filename.endswith('.pdf') and not content.startswith(b'%PDF'):
                raise HTTPException(status_code=400, detail="Archivo PDF corrupto o inválido")
            elif filename.endswith(('.jpg', '.jpeg')) and not content.startswith(b'\xff\xd8\xff'):
                raise HTTPException(status_code=400, detail="Archivo JPEG inválido")
            elif filename.endswith('.png') and not content.startswith(b'\x89PNG'):
                raise HTTPException(status_code=400, detail="Archivo PNG inválido")
        
        # 6. NUEVO: Escaneo de seguridad avanzado con escáner profesional
        try:
            from app.security.professional_scanner import scan_uploaded_file_professional
            import tempfile
            import os
            import asyncio
            
            # Guardar temporalmente para escanear
            with tempfile.NamedTemporaryFile(delete=False, suffix=Path(filename).suffix) as temp_file:
                temp_file.write(content)
                temp_file.flush()
                
                # Escanear archivo con escáner profesional
                try:
                    # Ejecutar escaneo asíncrono en contexto síncrono
                    loop = asyncio.new_event_loop()
                    asyncio.set_event_loop(loop)
                    is_safe, scan_result = loop.run_until_complete(
                        scan_uploaded_file_professional(temp_file.name)
                    )
                    loop.close()
                    
                    if not is_safe:
                        threat_details = "; ".join(scan_result.threats_found)
                        threat_level = scan_result.threat_level.value
                        engines_used = ", ".join([e.value for e in scan_result.scan_engines_used])
                        
                        logger.error(f"Amenaza detectada: {threat_details} (Nivel: {threat_level}, Engines: {engines_used})")
                        
                        raise HTTPException(
                            status_code=400, 
                            detail=f"ARCHIVO BLOQUEADO - Amenazas detectadas [{threat_level}]: {threat_details}"
                        )
                    
                    logger.info(f"Archivo escaneado exitosamente con {len(scan_result.scan_engines_used)} engines")
                    
                except Exception as scan_error:
                    logger.error(f"Error en escaneo profesional: {scan_error}")
                    # Fallback al escáner básico si está disponible
                    try:
                        from app.security.file_scanner import scan_uploaded_file
                        is_safe, basic_result = scan_uploaded_file(temp_file.name)
                        if not is_safe:
                            threats = basic_result.get('threats', ['Amenaza desconocida'])
                            raise HTTPException(
                                status_code=400, 
                                detail=f"Archivo contiene amenazas (escáner básico): {'; '.join(threats)}"
                            )
                    except ImportError:
                        logger.warning("Escáner básico tampoco disponible, continuando sin escaneo")
                finally:
                    # Limpiar archivo temporal
                    try:
                        os.unlink(temp_file.name)
                    except:
                        pass
        
        except ImportError:
            # Si el escáner profesional no está disponible, intentar escáner básico
            try:
                from app.security.file_scanner import scan_uploaded_file
                import tempfile
                import os
                
                with tempfile.NamedTemporaryFile(delete=False, suffix=Path(filename).suffix) as temp_file:
                    temp_file.write(content)
                    temp_file.flush()
                    
                    is_safe, scan_result = scan_uploaded_file(temp_file.name)
                    os.unlink(temp_file.name)
                    
                    if not is_safe:
                        threat_details = "; ".join(scan_result.get('threats', []))
                        raise HTTPException(
                            status_code=400, 
                            detail=f"Archivo contiene amenazas de seguridad: {threat_details}"
                        )
            except ImportError:
                logger.warning("Ningún escáner de archivos disponible, continuando sin escaneo avanzado")
        except Exception as e:
            # Log el error pero no bloquear el upload por errores del escáner
            logger.warning(f"Error en escaneo de seguridad: {str(e)}")
        
        # Reset file position
        await file_storage.seek(0)
        
        return {
            "safe_filename": safe_filename,
            "original_filename": file_storage.filename,
            "size": file_size,
            "mime_type": getattr(file_storage, 'content_type', 'unknown')
        }
    
    @staticmethod
    def sanitize_filename(filename: str) -> str:
        """
        Sanitiza nombres de archivo eliminando caracteres peligrosos
        """
        if not filename:
            return ""
        
        # Solo permitir caracteres seguros en nombres de archivo
        sanitized = re.sub(r'[^a-zA-Z0-9._\-]', '_', filename)
        
        # Evitar nombres peligrosos
        dangerous_names = ['con', 'prn', 'aux', 'nul', 'com1', 'com2', 'lpt1', 'lpt2']
        name_without_ext = Path(sanitized).stem.lower()
        
        if name_without_ext in dangerous_names:
            sanitized = f"safe_{sanitized}"
        
        return sanitized[:100]  # Máximo 100 caracteres
    
    @staticmethod
    def validate_form_data(data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Valida y sanitiza datos de formulario completos
        """
        sanitized_data = {}
        
        for key, value in data.items():
            if isinstance(value, str):
                # Determinar longitud máxima según el campo
                max_len = 1000
                if 'email' in key.lower():
                    max_len = 120
                elif 'name' in key.lower() or 'nombre' in key.lower():
                    max_len = 150
                elif 'id' in key.lower() or 'identification' in key.lower():
                    max_len = 50
                
                sanitized_data[key] = InputSanitizer.sanitize_string(value, max_len)
                
            elif isinstance(value, (int, float)):
                # Validar rangos numéricos
                if value < 0 or value > 999999999:
                    raise HTTPException(status_code=400, detail=f"Valor numérico fuera de rango: {key}")
                sanitized_data[key] = value
                
            else:
                sanitized_data[key] = value
        
        return sanitized_data

# Utilidades de validación
def sanitize_search_input(search_term: str) -> str:
    """Función helper para sanitizar términos de búsqueda"""
    return InputSanitizer.sanitize_sql_search(search_term)

def sanitize_form_input(input_value: str, max_length: int = 1000) -> str:
    """Función helper para sanitizar entradas de formulario"""
    return InputSanitizer.sanitize_string(input_value, max_length)

def validate_email_dropi(email: str) -> bool:
    """Función helper para validar emails de DROPI"""
    return InputSanitizer.validate_email_domain(email, ['dropi.co'])