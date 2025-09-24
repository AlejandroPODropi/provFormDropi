# Implementación de Migración a Google Cloud Storage

Este documento describe la implementación realizada para migrar de Google Drive a Google Cloud Storage (GCS) en el entorno de desarrollo.

## 📋 Resumen de Cambios Implementados

### 1. Nuevas Dependencias
- **google-cloud-storage==2.14.0**: Cliente oficial de Google Cloud Storage

### 2. Nuevos Módulos Creados

#### `app/storage.py`
- **GCSStorage**: Clase principal para manejar operaciones de GCS
- **Funciones principales**:
  - `upload_file()`: Subir archivos a GCS
  - `get_download_url()`: Generar URLs firmadas para descarga
  - `delete_file()`: Eliminar archivos de GCS
  - `list_provider_files()`: Listar archivos de un proveedor
  - `file_exists()`: Verificar existencia de archivos

#### `app/storage_compat.py`
- **StorageManager**: Gestor de compatibilidad que maneja múltiples sistemas
- **Características**:
  - Migración gradual: GCS como principal, Drive como fallback
  - Almacenamiento local como último recurso
  - Detección automática del tipo de almacenamiento por ID

### 3. Configuración Actualizada

#### `app/config.py`
- Nuevas variables de configuración para GCS:
  - `GCS_BUCKET_NAME`: Nombre del bucket
  - `GCS_PROJECT_ID`: ID del proyecto de GCP
  - `GCS_USE_SIGNED_URLS`: Usar URLs firmadas
  - `GCS_SIGNED_URL_EXPIRATION`: Expiración de URLs

#### `env.template`
- Variables de entorno para GCS agregadas
- Configuración de buckets por ambiente (dev/prod)

### 4. Rutas Actualizadas

#### `app/routes/main.py`
- **Nueva función**: `upload_file_with_storage_manager()`
- **Ruta nueva**: `/download/local/<file_id>` para archivos locales
- **Función actualizada**: `submit_form()` usa nuevo sistema de almacenamiento

### 5. Plantillas Actualizadas

#### `app/templates/dashboard.html`
- Información sobre GCS como sistema principal
- Google Drive mostrado como fallback

#### `app/templates/submission_detail.html`
- Soporte para diferentes tipos de almacenamiento:
  - GCS: Badge azul, icono de nube
  - Drive: Badge verde, icono de Drive
  - Local: Badge gris, icono de disco duro

## 🔧 Configuración del Entorno de Desarrollo

### 1. Variables de Entorno Requeridas

```bash
# Google Cloud Storage
GCS_BUCKET_NAME=dropi-validaciones-dev
GCS_PROJECT_ID=your-gcp-project-id
GCS_USE_SIGNED_URLS=true
GCS_SIGNED_URL_EXPIRATION=3600

# Control de migración
USE_GCS=true
FALLBACK_TO_DRIVE=true
```

### 2. Instalación de Dependencias

```bash
pip install -r requirements.txt
```

### 3. Configuración de GCP

#### Opción A: Usar credenciales por defecto (desarrollo local)
```bash
# Instalar gcloud CLI
gcloud auth application-default login
```

#### Opción B: Usar Service Account (recomendado para producción)
```bash
# Crear Service Account y descargar JSON
export GOOGLE_APPLICATION_CREDENTIALS="path/to/service-account.json"
```

### 4. Crear Bucket de GCS

```bash
# Crear bucket (si no existe)
gsutil mb gs://dropi-validaciones-dev

# Configurar permisos
gsutil iam ch allUsers:objectViewer gs://dropi-validaciones-dev
```

## 🧪 Pruebas de la Migración

### 1. Script de Pruebas

Ejecutar el script de pruebas para verificar la implementación:

```bash
python test_gcs_migration.py
```

### 2. Pruebas Manuales

1. **Subir archivo**: Crear una nueva validación con archivos
2. **Verificar almacenamiento**: Revisar dónde se guardó el archivo
3. **Descargar archivo**: Probar la descarga desde la interfaz
4. **Verificar logs**: Revisar logs para confirmar el tipo de almacenamiento

### 3. Verificación de Funcionalidad

- ✅ Subida de archivos funciona
- ✅ URLs de descarga se generan correctamente
- ✅ Fallback a Drive funciona si GCS falla
- ✅ Fallback a almacenamiento local funciona
- ✅ Interfaz muestra correctamente el tipo de almacenamiento

## 📊 Estructura de Almacenamiento

### GCS Path Structure
```
providers/
├── {submission_id}/
│   ├── Requisitos legales/
│   │   ├── documento1.pdf
│   │   └── documento2.jpg
│   ├── Documentos comerciales/
│   │   ├── factura.pdf
│   │   └── contrato.pdf
│   └── Información financiera/
│       └── balance.pdf
```

### Tipos de IDs de Archivo
- **GCS**: `gcs://{provider_id}/{section}/{filename}`
- **Drive**: `{drive_file_id}` (ID largo de Google Drive)
- **Local**: `local_{uuid}` (ID único para archivos locales)

## 🔄 Flujo de Migración

### 1. Fase Actual (Desarrollo)
- GCS como sistema principal
- Drive como fallback automático
- Almacenamiento local como último recurso

### 2. Fase de Transición (Staging)
- Migrar archivos existentes de Drive a GCS
- Actualizar IDs en la base de datos
- Probar funcionalidad completa

### 3. Fase Final (Producción)
- GCS exclusivamente
- Eliminar código de Drive
- Optimizar configuración

## 🚨 Consideraciones Importantes

### 1. Seguridad
- URLs firmadas con expiración configurable
- Permisos de bucket restringidos
- Metadata de archivos para auditoría

### 2. Costos
- GCS es más económico que Drive API
- URLs firmadas tienen costo adicional
- Monitorear uso para optimizar

### 3. Rendimiento
- GCS es más rápido para subidas grandes
- URLs firmadas pueden tardar en generarse
- Considerar CDN para archivos públicos

### 4. Compatibilidad
- Sistema de fallback mantiene funcionalidad
- Migración gradual sin interrupciones
- Rollback posible si es necesario

## 📝 Próximos Pasos

### 1. Configuración de Producción
- [ ] Crear bucket de producción
- [ ] Configurar Service Account
- [ ] Actualizar variables de entorno
- [ ] Configurar monitoreo

### 2. Migración de Datos
- [ ] Script para migrar archivos existentes
- [ ] Actualización de IDs en base de datos
- [ ] Verificación de integridad

### 3. Optimización
- [ ] Configurar lifecycle policies
- [ ] Implementar compresión
- [ ] Configurar CDN si es necesario

### 4. Limpieza
- [ ] Eliminar código de Drive
- [ ] Actualizar documentación
- [ ] Entrenar equipo en nuevo sistema

## 🆘 Solución de Problemas

### Error: "Bucket no existe"
```bash
# Crear bucket
gsutil mb gs://dropi-validaciones-dev
```

### Error: "Credenciales no válidas"
```bash
# Configurar credenciales
gcloud auth application-default login
```

### Error: "Permisos insuficientes"
```bash
# Verificar permisos del Service Account
gcloud projects get-iam-policy YOUR_PROJECT_ID
```

### Archivos no se suben
1. Verificar variables de entorno
2. Revisar logs de la aplicación
3. Confirmar conectividad a GCS
4. Verificar permisos del bucket

## 📞 Soporte

Para problemas con la migración:
1. Revisar logs de la aplicación
2. Ejecutar script de pruebas
3. Verificar configuración de GCP
4. Contactar al equipo de desarrollo 