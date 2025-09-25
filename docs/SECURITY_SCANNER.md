# 🛡️ Sistema de Escaneo Profesional de Archivos - DROPI

## Descripción General

El sistema de escaneo profesional de DROPI implementa múltiples engines de detección para proporcionar protección avanzada contra malware, virus y archivos maliciosos.

## 🎯 Características Principales

### Multi-Engine Detection
- **ClamAV**: Antivirus profesional de código abierto
- **YARA**: Reglas personalizadas para detección de patrones
- **Signature Detection**: Base de datos interna de firmas maliciosas
- **Heuristic Analysis**: Análisis comportamental y estadístico

### Niveles de Amenaza
- `CLEAN`: Archivo seguro
- `SUSPICIOUS`: Archivo sospechoso (requiere revisión)
- `MALWARE`: Malware detectado
- `VIRUS`: Virus identificado
- `TROJAN`: Troyano detectado
- `BLOCKED`: Archivo bloqueado automáticamente

## 🔧 Instalación y Configuración

### Instalación Automática
```bash
# Ejecutar script de instalación
chmod +x scripts/install_security_scanner.sh
./scripts/install_security_scanner.sh
```

### Instalación Manual

#### Linux (Ubuntu/Debian)
```bash
# Instalar ClamAV
sudo apt-get update
sudo apt-get install clamav clamav-daemon clamav-freshclam

# Actualizar base de datos
sudo freshclam

# Dependencias Python opcionales
pip install yara-python pyclamd python-magic
```

#### macOS
```bash
# Instalar ClamAV con Homebrew
brew install clamav

# Configurar
cp /usr/local/etc/clamav/freshclam.conf.sample /usr/local/etc/clamav/freshclam.conf
sed -i '' '/^Example/s/^/#/' /usr/local/etc/clamav/freshclam.conf

# Actualizar base de datos
freshclam

# Dependencias Python opcionales
pip install yara-python pyclamd python-magic
```

#### Windows
```bash
# Descargar ClamAV desde: https://www.clamav.net/downloads#windows
# O usar Windows Defender integrado

# Dependencias Python
pip install yara-python python-magic-bin
```

## 📖 Uso del Sistema

### Integración con FastAPI
```python
from app.security.professional_scanner import scan_uploaded_file_professional

async def upload_file(file: UploadFile):
    # Guardar archivo temporalmente
    temp_path = "/tmp/uploaded_file"
    
    # Escanear con sistema profesional
    is_safe, scan_result = await scan_uploaded_file_professional(temp_path)
    
    if not is_safe:
        raise HTTPException(
            status_code=400,
            detail=f"Archivo bloqueado: {scan_result.threats_found}"
        )
    
    # Proceder con archivo seguro
    return {"status": "safe", "scan_result": scan_result}
```

### Configuración del Escáner
```python
from app.security.professional_scanner import ProfessionalFileScanner

# Configurar escáner personalizado
scanner = ProfessionalFileScanner(
    enable_clamav=True,      # Usar ClamAV si disponible
    enable_yara=True,        # Usar YARA si disponible
    enable_signature=True,   # Usar detección por firmas
    enable_heuristic=True,   # Usar análisis heurístico
    quarantine_dir="/custom/quarantine/path"
)

# Escanear archivo
result = await scanner.scan_file("/path/to/file")
print(f"Seguro: {result.is_safe}")
print(f"Amenazas: {result.threats_found}")
print(f"Engines usados: {result.scan_engines_used}")
```

## 🔍 Engines de Detección

### 1. ClamAV Engine
**Funcionalidad**: Detección de virus y malware usando base de datos actualizada
**Requisitos**: `clamscan` instalado en sistema
**Ventajas**: 
- Base de datos amplia y actualizada
- Detección probada en producción
- Bajo falsos positivos

### 2. YARA Engine  
**Funcionalidad**: Reglas personalizadas para patrones específicos
**Requisitos**: `pip install yara-python`
**Ventajas**:
- Reglas personalizadas
- Detección de patrones específicos
- Flexible y configurable

### 3. Signature Engine
**Funcionalidad**: Base de datos interna de firmas maliciosas
**Requisitos**: Ninguno (siempre disponible)
**Ventajas**:
- Sin dependencias externas
- Rápido y eficiente
- Personalizable

### 4. Heuristic Engine
**Funcionalidad**: Análisis comportamental y estadístico
**Requisitos**: Ninguno (siempre disponible)
**Ventajas**:
- Detecta amenazas desconocidas
- Análisis de entropía
- Verificación de cabeceras

## 📊 Detecciones Implementadas

### Archivos Ejecutables
- Headers PE (MZ)
- Ejecutables Windows (.exe, .bat, .cmd)
- Scripts maliciosos (VBS, JS)

### Documentos Office
- Macros maliciosas (`Auto_Open`, `Document_Open`)
- Funciones peligrosas (`Shell()`, `CreateObject()`)
- Archivos embebidos

### PDFs Maliciosos  
- JavaScript embebido
- Formularios activos (AcroForm)
- Acciones de ejecución (Launch)

### Inyecciones SQL
- `UNION SELECT`
- `DROP TABLE`
- `xp_cmdshell`
- Funciones de sistema

### Análisis Heurístico
- Archivos demasiado grandes (>100MB)
- Discrepancia extensión/contenido
- Alta entropía (posible cifrado)
- Cabeceras de archivo inválidas

## 🚨 Sistema de Cuarentena

### Funcionamiento
```python
# Archivo detectado como amenaza → cuarentena automática
quarantine_path = "/tmp/dropi_security_quarantine/20241224_143022_malicious.pdf"

# Archivo de log generado automáticamente  
log_path = "/tmp/dropi_security_quarantine/20241224_143022_malicious.pdf.log"
```

### Contenido del Log
```
Archivo en cuarentena: malicious.pdf
Timestamp: 2024-12-24T14:30:22
Amenazas detectadas:
  - ClamAV: Eicar-Test-Signature
  - YARA: DroPi_SuspiciousPDF
  - Signature: office_macros
```

## ⚡ Rendimiento y Optimización

### Tiempos de Escaneo Típicos
- **Archivos pequeños (<1MB)**: 0.1-0.5 segundos
- **Documentos medianos (1-10MB)**: 0.5-2 segundos  
- **Archivos grandes (10-50MB)**: 2-10 segundos
- **ClamAV completo**: +1-5 segundos adicionales

### Optimizaciones
- Escaneo asíncrono para mejor UX
- Fallbacks automáticos si engines no disponibles
- Cache de resultados por hash
- Timeout configurable por engine

## 🔧 Configuración Avanzada

### Variables de Entorno
```env
# Escáner de archivos
SECURITY_SCANNER_ENABLE_CLAMAV=true
SECURITY_SCANNER_ENABLE_YARA=true
SECURITY_SCANNER_QUARANTINE_DIR=/app/quarantine
SECURITY_SCANNER_TIMEOUT=30
```

### Reglas YARA Personalizadas
```yara
rule Dropi_CustomThreat {
    meta:
        description = "Detecta patrón específico de amenaza"
        author = "DROPI Security Team"
    strings:
        $pattern = "specific_malicious_pattern"
    condition:
        $pattern
}
```

## 📈 Monitoreo y Estadísticas

### Endpoint de Estadísticas
```http
GET /api/v1/security/scanner/stats
```

### Respuesta Ejemplo
```json
{
    "available_engines": {
        "clamav": true,
        "yara": false, 
        "signature": true,
        "heuristic": true
    },
    "enabled_engines": {
        "clamav": true,
        "yara": true,
        "signature": true, 
        "heuristic": true
    },
    "quarantine_directory": "/tmp/dropi_security_quarantine",
    "threat_signatures_loaded": 25,
    "yara_rules_available": false,
    "scan_statistics": {
        "total_scans": 1250,
        "threats_detected": 15,
        "false_positives": 2,
        "quarantined_files": 13
    }
}
```

## 🛠️ Troubleshooting

### Errores Comunes

#### ClamAV no encontrado
```bash
# Verificar instalación
which clamscan

# Si no está instalado
sudo apt-get install clamav  # Linux
brew install clamav          # macOS
```

#### Base de datos desactualizada
```bash
# Actualizar manualmente
sudo freshclam
```

#### YARA no disponible
```bash
# Instalar YARA
pip install yara-python
```

#### Permisos de cuarentena
```bash
# Verificar permisos del directorio
chmod 755 /tmp/dropi_security_quarantine
```

### Logs de Debug
```python
import logging
logging.getLogger('app.security.professional_scanner').setLevel(logging.DEBUG)
```

## 🔒 Consideraciones de Seguridad

### Buenas Prácticas
1. **Actualizar ClamAV regularmente**: `sudo freshclam`
2. **Monitorear cuarentena**: Revisar archivos quarantinizados
3. **Logs de auditoría**: Mantener logs de amenazas detectadas
4. **Timeout apropiado**: No bloquear uploads por demasiado tiempo
5. **Fallbacks**: Siempre tener detección básica disponible

### Limitaciones
- ClamAV requiere actualizaciones regulares
- YARA puede generar falsos positivos con reglas muy agresivas
- Análisis heurístico puede ser impreciso en algunos casos
- El escaneo añade latencia al proceso de upload

## 📝 Changelog

### v2.0.0 (Actual)
- ✅ Implementación completa multi-engine
- ✅ Soporte ClamAV, YARA, Signature, Heuristic
- ✅ Sistema de cuarentena automática
- ✅ Integración con InputSanitizer
- ✅ Detección de 25+ tipos de amenazas
- ✅ Documentación completa

### Roadmap v2.1.0
- 🔄 Cache de resultados por hash
- 🔄 Métricas avanzadas de rendimiento
- 🔄 API REST para gestión de cuarentena
- 🔄 Integración con servicios cloud de seguridad
- 🔄 ML-based heuristics