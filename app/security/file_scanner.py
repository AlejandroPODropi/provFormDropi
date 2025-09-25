"""
Escáner de Seguridad para Archivos Subidos
Implementa validaciones avanzadas de contenido malicioso
"""

import hashlib
import logging
import re
from pathlib import Path
from typing import Dict, List, Optional, Tuple, Any
import tempfile
import os

logger = logging.getLogger(__name__)

class FileSecurityScanner:
    """
    Escáner de seguridad para validar archivos subidos
    """
    
    # Firmas de archivos maliciosos conocidos
    MALICIOUS_SIGNATURES = [
        # Ejecutables Windows
        b'\x4d\x5a',  # MZ header (PE executables)
        # Scripts maliciosos
        b'<script',
        b'javascript:',
        b'vbscript:',
        # Macros de Office peligrosas
        b'Sub Auto',
        b'Private Sub',
        b'Shell(',
        b'CreateObject',
        # SQL Injection patterns
        b'union select',
        b'drop table',
        b'exec(',
        # Directory traversal
        b'../',
        b'..\\',
    ]
    
    # Extensiones ejecutables prohibidas
    DANGEROUS_EXTENSIONS = {
        '.exe', '.bat', '.cmd', '.com', '.scr', '.pif',
        '.vbs', '.js', '.jar', '.app', '.deb', '.rpm'
    }
    
    # Límites de estructura para diferentes tipos
    MAX_EMBEDDED_FILES = 10  # Máximo archivos dentro de ZIP/Office
    MAX_MACRO_SIZE = 1024    # Máximo tamaño de macros (bytes)
    
    @staticmethod
    def scan_file_content(file_path: str) -> Dict[str, Any]:
        """
        Escanea el contenido de un archivo en busca de amenazas
        
        Returns:
            Dict con resultado del escaneo
        """
        result = {
            'is_safe': True,
            'threats': [],
            'warnings': [],
            'file_type': None,
            'analysis': {}
        }
        
        try:
            with open(file_path, 'rb') as f:
                content = f.read()
            
            # 1. Detectar tipo de archivo
            file_type = FileSecurityScanner._detect_file_type(content)
            result['file_type'] = file_type
            
            # 2. Buscar firmas maliciosas
            threats = FileSecurityScanner._scan_for_malicious_signatures(content)
            result['threats'].extend(threats)
            
            # 3. Validaciones específicas por tipo
            if file_type == 'pdf':
                pdf_analysis = FileSecurityScanner._analyze_pdf(content)
                result['analysis']['pdf'] = pdf_analysis
                if not pdf_analysis['is_safe']:
                    result['threats'].extend(pdf_analysis['threats'])
            
            elif file_type in ['xlsx', 'docx']:
                office_analysis = FileSecurityScanner._analyze_office(content)
                result['analysis']['office'] = office_analysis  
                if not office_analysis['is_safe']:
                    result['threats'].extend(office_analysis['threats'])
            
            elif file_type in ['jpeg', 'png']:
                image_analysis = FileSecurityScanner._analyze_image(content)
                result['analysis']['image'] = image_analysis
                if not image_analysis['is_safe']:
                    result['threats'].extend(image_analysis['threats'])
            
            # 4. Calcular hash del archivo
            result['file_hash'] = hashlib.sha256(content).hexdigest()
            
            # 5. Determinar si es seguro
            result['is_safe'] = len(result['threats']) == 0
            
            logger.info(f"Archivo escaneado: {file_path} - Seguro: {result['is_safe']}")
            
        except Exception as e:
            logger.error(f"Error escaneando archivo {file_path}: {str(e)}")
            result['is_safe'] = False
            result['threats'].append(f"Error de escaneo: {str(e)}")
        
        return result
    
    @staticmethod
    def _detect_file_type(content: bytes) -> str:
        """Detecta el tipo de archivo por sus cabeceras"""
        if content.startswith(b'%PDF'):
            return 'pdf'
        elif content.startswith(b'\xff\xd8\xff'):
            return 'jpeg'
        elif content.startswith(b'\x89PNG'):
            return 'png'
        elif content.startswith(b'PK\x03\x04'):
            # Podría ser ZIP, XLSX, DOCX
            if b'xl/' in content or b'worksheets/' in content:
                return 'xlsx'
            elif b'word/' in content:
                return 'docx'
            else:
                return 'zip'
        else:
            return 'unknown'
    
    @staticmethod
    def _scan_for_malicious_signatures(content: bytes) -> List[str]:
        """Busca firmas maliciosas en el contenido"""
        threats = []
        
        content_lower = content.lower()
        
        for signature in FileSecurityScanner.MALICIOUS_SIGNATURES:
            if signature in content_lower:
                threats.append(f"Firma maliciosa detectada: {signature}")
        
        return threats
    
    @staticmethod
    def _analyze_pdf(content: bytes) -> Dict[str, Any]:
        """Análisis específico para archivos PDF"""
        analysis = {
            'is_safe': True,
            'threats': [],
            'has_javascript': False,
            'has_forms': False,
            'has_embedded_files': False
        }
        
        content_lower = content.lower()
        
        # Buscar JavaScript en PDF
        if any(js_pattern in content_lower for js_pattern in [b'/javascript', b'/js']):
            analysis['has_javascript'] = True
            analysis['threats'].append("PDF contiene JavaScript")
            analysis['is_safe'] = False
        
        # Buscar formularios activos
        if b'/acroform' in content_lower or b'/form' in content_lower:
            analysis['has_forms'] = True
        
        # Buscar archivos embebidos
        if b'/embeddedfile' in content_lower:
            analysis['has_embedded_files'] = True
            analysis['threats'].append("PDF contiene archivos embebidos")
        
        return analysis
    
    @staticmethod  
    def _analyze_office(content: bytes) -> Dict[str, Any]:
        """Análisis específico para archivos Office (XLSX/DOCX)"""
        analysis = {
            'is_safe': True,
            'threats': [],
            'has_macros': False,
            'has_external_links': False
        }
        
        content_lower = content.lower()
        
        # Buscar macros
        macro_patterns = [
            b'vbaproject.bin',
            b'macros/',
            b'sub auto',
            b'private sub',
            b'function auto'
        ]
        
        for pattern in macro_patterns:
            if pattern in content_lower:
                analysis['has_macros'] = True
                analysis['threats'].append("Archivo contiene macros")
                analysis['is_safe'] = False
                break
        
        # Buscar enlaces externos sospechosos
        if b'http://' in content_lower or b'https://' in content_lower:
            analysis['has_external_links'] = True
        
        return analysis
    
    @staticmethod
    def _analyze_image(content: bytes) -> Dict[str, Any]:
        """Análisis específico para imágenes"""
        analysis = {
            'is_safe': True,
            'threats': [],
            'has_metadata': False,
            'size_mb': len(content) / 1024 / 1024
        }
        
        # Buscar metadatos EXIF sospechosos
        if b'EXIF' in content or b'Adobe' in content:
            analysis['has_metadata'] = True
        
        # Verificar tamaño razonable
        if analysis['size_mb'] > 50:  # 50MB es demasiado para una imagen
            analysis['threats'].append(f"Imagen demasiado grande: {analysis['size_mb']:.1f}MB")
            analysis['is_safe'] = False
        
        return analysis

class FileQuarantine:
    """
    Sistema de cuarentena para archivos sospechosos
    """
    
    def __init__(self, quarantine_dir: Optional[str] = None):
        self.quarantine_dir = quarantine_dir or os.path.join(tempfile.gettempdir(), 'dropi_quarantine')
        os.makedirs(self.quarantine_dir, exist_ok=True)
    
    def quarantine_file(self, file_path: str, threat_info: Dict) -> str:
        """
        Mueve un archivo a cuarentena
        
        Returns:
            Path del archivo en cuarentena
        """
        import shutil
        from datetime import datetime
        
        # Generar nombre único para cuarentena
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        original_name = Path(file_path).name
        quarantine_name = f"{timestamp}_{original_name}"
        quarantine_path = os.path.join(self.quarantine_dir, quarantine_name)
        
        # Mover archivo
        shutil.move(file_path, quarantine_path)
        
        # Crear log de cuarentena
        log_path = quarantine_path + ".log"
        with open(log_path, 'w') as f:
            f.write(f"Archivo en cuarentena: {original_name}\n")
            f.write(f"Fecha: {datetime.now()}\n")
            f.write(f"Amenazas detectadas:\n")
            for threat in threat_info.get('threats', []):
                f.write(f"  - {threat}\n")
        
        logger.warning(f"Archivo movido a cuarentena: {quarantine_path}")
        return quarantine_path
    
    def list_quarantined_files(self) -> List[Dict]:
        """Lista archivos en cuarentena"""
        files = []
        for file_path in os.listdir(self.quarantine_dir):
            if not file_path.endswith('.log'):
                full_path = os.path.join(self.quarantine_dir, file_path)
                log_path = full_path + ".log"
                
                file_info = {
                    'name': file_path,
                    'path': full_path,
                    'size': os.path.getsize(full_path),
                    'date': os.path.getctime(full_path)
                }
                
                # Leer log si existe
                if os.path.exists(log_path):
                    with open(log_path, 'r') as f:
                        file_info['log'] = f.read()
                
                files.append(file_info)
        
        return files


# Función de utilidad para integrar con el sistema existente
def scan_uploaded_file(file_path: str) -> Tuple[bool, Dict]:
    """
    Función principal para escanear archivos subidos
    
    Returns:
        Tuple[bool, Dict]: (is_safe, scan_result)
    """
    scanner = FileSecurityScanner()
    quarantine = FileQuarantine()
    
    # Escanear archivo
    scan_result = scanner.scan_file_content(file_path)
    
    # Si no es seguro, mover a cuarentena
    if not scan_result['is_safe']:
        quarantine_path = quarantine.quarantine_file(file_path, scan_result)
        scan_result['quarantine_path'] = quarantine_path
    
    return scan_result['is_safe'], scan_result