"""
Escáner Profesional de Archivos Maliciosos - DROPI Security
Implementa múltiples engines de detección incluyendo ClamAV
"""

import os
import hashlib
import logging
import subprocess
import tempfile
import time
from pathlib import Path
from typing import Dict, List, Optional, Tuple, Any, Union
from datetime import datetime, timedelta
import re
import mimetypes
from dataclasses import dataclass
from enum import Enum

logger = logging.getLogger(__name__)

class ThreatLevel(str, Enum):
    """Niveles de amenaza detectados"""
    CLEAN = "clean"
    SUSPICIOUS = "suspicious" 
    MALWARE = "malware"
    VIRUS = "virus"
    TROJAN = "trojan"
    BLOCKED = "blocked"

class ScanEngine(str, Enum):
    """Engines de escaneo disponibles"""
    CLAMAV = "clamav"
    YARA = "yara"
    SIGNATURE = "signature"
    HEURISTIC = "heuristic"
    HYBRID = "hybrid"

@dataclass
class ScanResult:
    """Resultado de escaneo de archivo"""
    is_safe: bool
    threat_level: ThreatLevel
    threats_found: List[str]
    scan_engines_used: List[ScanEngine]
    file_hash: str
    scan_duration: float
    file_size: int
    mime_type: str
    quarantined: bool = False
    quarantine_path: Optional[str] = None
    metadata: Optional[Dict[str, Any]] = None

class ProfessionalFileScanner:
    """
    Escáner profesional de archivos con múltiples engines
    """
    
    def __init__(self, 
                 enable_clamav: bool = True,
                 enable_yara: bool = True, 
                 enable_signature: bool = True,
                 enable_heuristic: bool = True,
                 quarantine_dir: Optional[str] = None):
        """
        Inicializar escáner profesional
        
        Args:
            enable_clamav: Usar ClamAV si está disponible
            enable_yara: Usar YARA rules si está disponible
            enable_signature: Usar detección por firmas
            enable_heuristic: Usar análisis heurístico
            quarantine_dir: Directorio de cuarentena
        """
        self.quarantine_dir = quarantine_dir or os.path.join(tempfile.gettempdir(), 'dropi_security_quarantine')
        os.makedirs(self.quarantine_dir, exist_ok=True)
        
        # Configurar engines disponibles
        self.engines = self._detect_available_engines()
        self.enabled_engines = {
            ScanEngine.CLAMAV: enable_clamav,
            ScanEngine.YARA: enable_yara,
            ScanEngine.SIGNATURE: enable_signature,
            ScanEngine.HEURISTIC: enable_heuristic
        }
        
        # Cargar base de datos de amenazas
        self._load_threat_signatures()
        self._load_yara_rules()
        
        logger.info(f"Escáner inicializado con engines: {list(self.engines.keys())}")
    
    def _detect_available_engines(self) -> Dict[ScanEngine, bool]:
        """Detectar engines de escaneo disponibles en el sistema"""
        engines = {}
        
        # Detectar ClamAV
        try:
            result = subprocess.run(['clamscan', '--version'], 
                                  capture_output=True, text=True, timeout=5)
            engines[ScanEngine.CLAMAV] = result.returncode == 0
            if engines[ScanEngine.CLAMAV]:
                logger.info("✅ ClamAV detectado y disponible")
        except (subprocess.TimeoutExpired, FileNotFoundError):
            engines[ScanEngine.CLAMAV] = False
            logger.warning("⚠️ ClamAV no encontrado")
        
        # Detectar YARA (si está instalado)
        try:
            import yara  # type: ignore
            engines[ScanEngine.YARA] = True
            logger.info("✅ YARA detectado y disponible")
        except ImportError:
            engines[ScanEngine.YARA] = False
            logger.warning("⚠️ YARA no instalado (opcional: pip install yara-python)")
        
        # Engines internos siempre disponibles
        engines[ScanEngine.SIGNATURE] = True
        engines[ScanEngine.HEURISTIC] = True
        
        return engines
    
    def _load_threat_signatures(self):
        """Cargar base de datos de firmas de amenazas"""
        self.threat_signatures = {
            # Ejecutables maliciosos
            'pe_executable': [
                b'\x4d\x5a\x90\x00',  # MZ header PE
                b'\x4d\x5a\x80\x00',  # MZ header variante
            ],
            
            # Scripts maliciosos
            'malicious_scripts': [
                b'<script>eval(',
                b'document.write(unescape(',
                b'String.fromCharCode(',
                b'javascript:void(',
                b'vbscript:',
                b'CreateObject("WScript.Shell")',
                b'CreateObject("Scripting.FileSystemObject")',
            ],
            
            # Macros Office peligrosas
            'office_macros': [
                b'Auto_Open',
                b'Document_Open', 
                b'Workbook_Open',
                b'Sub Auto_Open(',
                b'Shell(',
                b'CreateObject(',
                b'GetObject(',
                b'CallByName(',
            ],
            
            # Inyección SQL
            'sql_injection': [
                b'union select',
                b'drop table',
                b'exec(',
                b'xp_cmdshell',
                b'sp_executesql',
            ],
            
            # Binarios sospechosos
            'suspicious_binaries': [
                b'nc.exe',
                b'netcat',
                b'psexec',
                b'mimikatz',
                b'pwdump',
            ],
            
            # Archivos ZIP bomba
            'zip_bomb': [
                b'PK\x03\x04' + b'\x00' * 1000,  # ZIP con muchos zeros
            ]
        }
    
    def _load_yara_rules(self):
        """Cargar reglas YARA personalizadas"""
        self.yara_rules_source = '''
        rule DroPi_MaliciousOfficeDocument
        {
            meta:
                description = "Detecta documentos Office con macros sospechosas"
                author = "DROPI Security"
                
            strings:
                $macro1 = "Auto_Open"
                $macro2 = "Document_Open"  
                $macro3 = "Shell("
                $macro4 = "CreateObject("
                
            condition:
                any of ($macro*)
        }
        
        rule DroPi_SuspiciousPDF
        {
            meta:
                description = "Detecta PDFs con JavaScript o formularios activos"
                author = "DROPI Security"
                
            strings:
                $pdf_header = "%PDF"
                $javascript = "/JavaScript"
                $js = "/JS"
                $acroform = "/AcroForm"
                $launch = "/Launch"
                
            condition:
                $pdf_header at 0 and (any of ($javascript, $js, $acroform, $launch))
        }
        
        rule DroPi_ExecutableInDocument
        {
            meta:
                description = "Detecta ejecutables embebidos en documentos"
                author = "DROPI Security"
                
            strings:
                $mz = { 4D 5A }  // MZ header
                $office = "PK"   // Office format
                $pdf = "%PDF"
                
            condition:
                ($office at 0 or $pdf at 0) and $mz
        }
        '''
    
    async def scan_file(self, file_path: str) -> ScanResult:
        """
        Escanear archivo con todos los engines disponibles
        
        Args:
            file_path: Ruta del archivo a escanear
            
        Returns:
            ScanResult: Resultado completo del escaneo
        """
        start_time = time.time()
        
        # Información básica del archivo
        file_size = os.path.getsize(file_path)
        file_hash = self._calculate_file_hash(file_path)
        mime_type = mimetypes.guess_type(file_path)[0] or "unknown"
        
        # Resultados por engine
        engine_results = {}
        all_threats = []
        engines_used = []
        
        # 1. Escaneo con ClamAV (si disponible)
        if (self.engines.get(ScanEngine.CLAMAV) and 
            self.enabled_engines.get(ScanEngine.CLAMAV)):
            try:
                clamav_result = await self._scan_with_clamav(file_path)
                engine_results[ScanEngine.CLAMAV] = clamav_result
                engines_used.append(ScanEngine.CLAMAV)
                all_threats.extend(clamav_result.get('threats', []))
            except Exception as e:
                logger.error(f"Error en escaneo ClamAV: {e}")
        
        # 2. Escaneo con YARA (si disponible)
        if (self.engines.get(ScanEngine.YARA) and 
            self.enabled_engines.get(ScanEngine.YARA)):
            try:
                yara_result = await self._scan_with_yara(file_path)
                engine_results[ScanEngine.YARA] = yara_result
                engines_used.append(ScanEngine.YARA)
                all_threats.extend(yara_result.get('threats', []))
            except Exception as e:
                logger.error(f"Error en escaneo YARA: {e}")
        
        # 3. Escaneo por firmas (siempre disponible)
        if self.enabled_engines.get(ScanEngine.SIGNATURE):
            try:
                signature_result = await self._scan_with_signatures(file_path)
                engine_results[ScanEngine.SIGNATURE] = signature_result
                engines_used.append(ScanEngine.SIGNATURE)
                all_threats.extend(signature_result.get('threats', []))
            except Exception as e:
                logger.error(f"Error en escaneo por firmas: {e}")
        
        # 4. Análisis heurístico (siempre disponible)
        if self.enabled_engines.get(ScanEngine.HEURISTIC):
            try:
                heuristic_result = await self._scan_with_heuristics(file_path)
                engine_results[ScanEngine.HEURISTIC] = heuristic_result
                engines_used.append(ScanEngine.HEURISTIC)
                all_threats.extend(heuristic_result.get('threats', []))
            except Exception as e:
                logger.error(f"Error en análisis heurístico: {e}")
        
        # Determinar nivel de amenaza y si es seguro
        threat_level = self._determine_threat_level(all_threats, engine_results)
        is_safe = threat_level == ThreatLevel.CLEAN
        
        # Cuarentena si no es seguro
        quarantined = False
        quarantine_path = None
        if not is_safe:
            quarantine_path = await self._quarantine_file(file_path, all_threats)
            quarantined = quarantine_path is not None
        
        scan_duration = time.time() - start_time
        
        result = ScanResult(
            is_safe=is_safe,
            threat_level=threat_level,
            threats_found=list(set(all_threats)),  # Eliminar duplicados
            scan_engines_used=engines_used,
            file_hash=file_hash,
            scan_duration=scan_duration,
            file_size=file_size,
            mime_type=mime_type,
            quarantined=quarantined,
            quarantine_path=quarantine_path,
            metadata={
                'engine_results': engine_results,
                'scan_timestamp': datetime.now().isoformat()
            }
        )
        
        logger.info(f"Escaneo completado: {file_path} - Seguro: {is_safe} - Engines: {len(engines_used)}")
        return result
    
    async def _scan_with_clamav(self, file_path: str) -> Dict[str, Any]:
        """Escanear con ClamAV antivirus"""
        result = {
            'engine': 'clamav',
            'threats': [],
            'status': 'clean'
        }
        
        try:
            # Ejecutar clamscan
            cmd = ['clamscan', '--no-summary', '--infected', file_path]
            process = subprocess.run(cmd, capture_output=True, text=True, timeout=30)
            
            if process.returncode == 1:  # Virus encontrado
                output_lines = process.stdout.strip().split('\n')
                for line in output_lines:
                    if 'FOUND' in line:
                        # Extraer nombre del virus
                        virus_name = line.split(':')[-1].strip()
                        result['threats'].append(f"ClamAV: {virus_name}")
                        result['status'] = 'infected'
            
            elif process.returncode == 0:  # Limpio
                result['status'] = 'clean'
            
            else:  # Error
                logger.error(f"ClamAV error: {process.stderr}")
                result['status'] = 'error'
        
        except subprocess.TimeoutExpired:
            logger.error("ClamAV timeout")
            result['status'] = 'timeout'
        
        except Exception as e:
            logger.error(f"ClamAV exception: {e}")
            result['status'] = 'error'
        
        return result
    
    async def _scan_with_yara(self, file_path: str) -> Dict[str, Any]:
        """Escanear con reglas YARA"""
        result = {
            'engine': 'yara',
            'threats': [],
            'status': 'clean'
        }
        
        try:
            import yara  # type: ignore
            
            # Compilar reglas YARA
            rules = yara.compile(source=self.yara_rules_source)
            
            # Escanear archivo
            matches = rules.match(file_path)
            
            if matches:
                for match in matches:
                    threat_name = f"YARA: {match.rule}"
                    result['threats'].append(threat_name)
                    result['status'] = 'suspicious'
            
        except ImportError:
            result['status'] = 'unavailable'
        except Exception as e:
            logger.error(f"YARA error: {e}")
            result['status'] = 'error'
        
        return result
    
    async def _scan_with_signatures(self, file_path: str) -> Dict[str, Any]:
        """Escanear con base de datos de firmas"""
        result = {
            'engine': 'signature',
            'threats': [],
            'status': 'clean'
        }
        
        try:
            with open(file_path, 'rb') as f:
                content = f.read()
            
            # Verificar cada categoría de firmas
            for category, signatures in self.threat_signatures.items():
                for signature in signatures:
                    if signature in content:
                        threat_name = f"Signature: {category}"
                        result['threats'].append(threat_name)
                        result['status'] = 'suspicious'
        
        except Exception as e:
            logger.error(f"Signature scan error: {e}")
            result['status'] = 'error'
        
        return result
    
    async def _scan_with_heuristics(self, file_path: str) -> Dict[str, Any]:
        """Análisis heurístico del archivo"""
        result = {
            'engine': 'heuristic',
            'threats': [],
            'status': 'clean'
        }
        
        try:
            file_size = os.path.getsize(file_path)
            file_ext = Path(file_path).suffix.lower()
            
            # Análisis heurístico por tamaño
            if file_size > 100 * 1024 * 1024:  # 100MB
                result['threats'].append("Heuristic: File size unusually large")
                result['status'] = 'suspicious'
            
            # Análisis heurístico por extensión vs contenido
            with open(file_path, 'rb') as f:
                header = f.read(1024)
            
            # Verificar si la extensión coincide con el contenido
            if file_ext == '.pdf' and not header.startswith(b'%PDF'):
                result['threats'].append("Heuristic: PDF extension but invalid header")
                result['status'] = 'suspicious'
            
            elif file_ext in ['.jpg', '.jpeg'] and not header.startswith(b'\xff\xd8\xff'):
                result['threats'].append("Heuristic: JPEG extension but invalid header")
                result['status'] = 'suspicious'
            
            elif file_ext == '.png' and not header.startswith(b'\x89PNG'):
                result['threats'].append("Heuristic: PNG extension but invalid header")
                result['status'] = 'suspicious'
            
            # Análisis de entropía (densidad de información)
            entropy = self._calculate_entropy(header)
            if entropy > 7.5:  # Muy alta entropía puede indicar cifrado/compresión
                result['threats'].append("Heuristic: High entropy detected (possible encryption)")
                result['status'] = 'suspicious'
        
        except Exception as e:
            logger.error(f"Heuristic analysis error: {e}")
            result['status'] = 'error'
        
        return result
    
    def _calculate_entropy(self, data: bytes) -> float:
        """Calcular entropía de Shannon de los datos"""
        if len(data) == 0:
            return 0
        
        # Contar frecuencia de bytes
        byte_counts = [0] * 256
        for byte in data:
            byte_counts[byte] += 1
        
        # Calcular entropía
        entropy = 0
        data_len = len(data)
        for count in byte_counts:
            if count > 0:
                probability = count / data_len
                import math
                entropy -= probability * math.log2(probability)
        
        return entropy
    
    def _determine_threat_level(self, threats: List[str], engine_results: Dict[ScanEngine, Dict]) -> ThreatLevel:
        """Determinar nivel de amenaza basado en resultados"""
        if not threats:
            return ThreatLevel.CLEAN
        
        # Verificar amenazas críticas
        critical_keywords = ['virus', 'trojan', 'malware', 'backdoor', 'rootkit']
        for threat in threats:
            threat_lower = threat.lower()
            if any(keyword in threat_lower for keyword in critical_keywords):
                return ThreatLevel.VIRUS
        
        # Verificar ClamAV específico
        clamav_result = engine_results.get(ScanEngine.CLAMAV, {})
        if clamav_result.get('status') == 'infected':
            return ThreatLevel.MALWARE
        
        # Múltiples detecciones = sospechoso
        if len(threats) >= 3:
            return ThreatLevel.SUSPICIOUS
        
        # Por defecto, sospechoso si hay amenazas
        return ThreatLevel.SUSPICIOUS
    
    def _calculate_file_hash(self, file_path: str) -> str:
        """Calcular hash SHA256 del archivo"""
        hasher = hashlib.sha256()
        with open(file_path, 'rb') as f:
            for chunk in iter(lambda: f.read(4096), b""):
                hasher.update(chunk)
        return hasher.hexdigest()
    
    async def _quarantine_file(self, file_path: str, threats: List[str]) -> Optional[str]:
        """Mover archivo a cuarentena"""
        try:
            import shutil
            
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
                f.write(f"Timestamp: {datetime.now().isoformat()}\n")
                f.write(f"Amenazas detectadas:\n")
                for threat in threats:
                    f.write(f"  - {threat}\n")
            
            logger.warning(f"Archivo movido a cuarentena: {quarantine_path}")
            return quarantine_path
        
        except Exception as e:
            logger.error(f"Error al mover archivo a cuarentena: {e}")
            return None
    
    def get_scanner_info(self) -> Dict[str, Any]:
        """Obtener información del escáner"""
        return {
            "available_engines": {
                engine.value: available 
                for engine, available in self.engines.items()
            },
            "enabled_engines": {
                engine.value: enabled 
                for engine, enabled in self.enabled_engines.items()
            },
            "quarantine_directory": self.quarantine_dir,
            "threat_signatures_loaded": sum(len(sigs) for sigs in self.threat_signatures.values()),
            "yara_rules_available": self.engines.get(ScanEngine.YARA, False)
        }

# Instancia global del escáner
professional_scanner = ProfessionalFileScanner()

# Función de utilidad para integración fácil
async def scan_uploaded_file_professional(file_path: str) -> Tuple[bool, ScanResult]:
    """
    Función principal para escanear archivos subidos
    
    Args:
        file_path: Ruta del archivo a escanear
        
    Returns:
        Tuple[bool, ScanResult]: (is_safe, detailed_result)
    """
    scan_result = await professional_scanner.scan_file(file_path)
    return scan_result.is_safe, scan_result

# Función para obtener estadísticas del escáner
def get_scanner_stats() -> Dict[str, Any]:
    """Obtener estadísticas y configuración del escáner"""
    return professional_scanner.get_scanner_info()