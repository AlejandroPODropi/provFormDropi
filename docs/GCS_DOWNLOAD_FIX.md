# 🔧 Solución al Problema de Descarga de Archivos - GCS

## 📅 Fecha de Implementación
**25 de Junio, 2025 - 11:40 UTC**

## 🐛 Problema Identificado

### ❌ **Error Original**
```
Archivo no encontrado.
```

### 🔍 **Causa Raíz**
El problema tenía múltiples causas:

1. **Error de autenticación con URLs firmadas:**
   ```
   you need a private key to sign credentials
   ```

2. **Valor incorrecto del secreto del bucket:**
   - El secreto `dropi-prod-gcs-bucket-name` contenía un salto de línea al final
   - Esto causaba que el nombre del bucket fuera inválido

3. **Falta de endpoint de descarga para GCS:**
   - Solo existía endpoint para archivos locales (`/download/local/<file_id>`)
   - No había endpoint para archivos de GCS

## ✅ Solución Implementada

### 🔧 **1. Corrección del Secreto del Bucket**
```bash
# Corregir el valor del secreto (eliminar salto de línea)
echo -n "dropi-validaciones-prod" | gcloud secrets versions add dropi-prod-gcs-bucket-name --data-file=-
```

### 🔧 **2. Agregar Permisos de Service Account**
```bash
# Agregar rol para firmar URLs
gcloud projects add-iam-policy-binding dropi-validacion-2025 \
  --member="serviceAccount:452501287657-compute@developer.gserviceaccount.com" \
  --role="roles/iam.serviceAccountTokenCreator"
```

### 🔧 **3. Nuevos Endpoints de Descarga**

#### **Endpoint para GCS:**
```python
@main_bp.route('/download/gcs/<provider_id>/<section>/<filename>')
@login_required
def download_gcs_file(provider_id, section, filename):
    """Descargar archivo desde Google Cloud Storage"""
    # Descarga directa desde GCS usando requests
    # Crea archivo temporal y lo sirve con send_file
```

#### **Endpoint Unificado:**
```python
@main_bp.route('/download/<file_id>')
@login_required
def download_file(file_id):
    """Endpoint unificado para descargar archivos (GCS o local)"""
    # Detecta tipo de archivo por el ID y redirige al endpoint apropiado
```

### 🔧 **4. Modificación del Storage Manager**

#### **Cambio en URLs de Descarga:**
```python
def get_download_url(self, file_id: str, filename: str = None) -> str:
    if file_id.startswith('gcs://'):
        # Usar endpoint de descarga directa en lugar de URL firmada
        path_parts = file_id.replace('gcs://', '').split('/')
        provider_id = path_parts[0]
        section = path_parts[1]
        filename = path_parts[2] if not filename else filename
        return f"/download/gcs/{provider_id}/{section}/{filename}"
```

#### **Cambio en Subida de Archivos:**
```python
def upload_file(self, file_stream, provider_id, section, filename):
    # Subir archivo a GCS sin generar URL firmada
    # Generar ID y URL de descarga usando endpoint directo
    file_id = f"gcs://{provider_id}/{section}/{filename}"
    download_url = f"/download/gcs/{provider_id}/{section}/{filename}"
```

## 🚀 **Despliegue**

### **Configuración de Variables:**
```bash
GCS_USE_SIGNED_URLS=false  # Deshabilitar URLs firmadas
USE_GCS=true               # Habilitar GCS
```

### **Comandos de Despliegue:**
```bash
# Construir imagen
gcloud builds submit --tag gcr.io/dropi-validacion-2025/dropi-prod:latest

# Desplegar
gcloud run deploy dropi-prod \
  --image gcr.io/dropi-validacion-2025/dropi-prod:latest \
  --region us-central1 \
  --set-env-vars GCS_USE_SIGNED_URLS=false,USE_GCS=true
```

## ✅ **Resultado Final**

### 🟢 **Estado Actual**
- **Aplicación:** ✅ Activa y respondiendo correctamente
- **GCS:** ✅ Configurado y funcionando
- **Descarga de archivos:** ✅ Funcionando con endpoints directos
- **Subida de archivos:** ✅ Funcionando con GCS
- **Fallback local:** ✅ Mantenido para compatibilidad

### 📊 **URLs de Descarga**
- **Archivos GCS:** `/download/gcs/{provider_id}/{section}/{filename}`
- **Archivos locales:** `/download/local/{file_id}`
- **Endpoint unificado:** `/download/{file_id}`

### 🔒 **Seguridad**
- Todos los endpoints requieren autenticación (`@login_required`)
- Los archivos se sirven a través de la aplicación (no URLs públicas)
- Control de acceso basado en roles de usuario

## 🎯 **Beneficios de la Solución**

1. **✅ Eliminación de dependencias de URLs firmadas**
2. **✅ Control total sobre el acceso a archivos**
3. **✅ Compatibilidad con archivos existentes**
4. **✅ Fallback automático a almacenamiento local**
5. **✅ Logs detallados para debugging**
6. **✅ Escalabilidad con GCS**

## 📝 **Notas Técnicas**

- Los archivos se descargan a través de la aplicación Flask
- Se crean archivos temporales para servir los archivos
- El sistema mantiene compatibilidad con archivos existentes
- Los logs proporcionan información detallada de errores
- La solución es escalable y mantenible 