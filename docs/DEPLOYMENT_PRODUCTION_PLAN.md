# 🚀 Plan de Despliegue a Producción: Eliminación de Google Drive

## 📋 Resumen del Cambio

**Objetivo:** Desplegar la eliminación completa de Google Drive y migración a Google Cloud Storage en producción.

**Impacto:** Cambio significativo en el sistema de almacenamiento (sin interrupción de servicio).

## ✅ Checklist Pre-Despliegue

### 1. Infraestructura GCP
- [ ] **Bucket de GCS creado:** `dropi-validaciones-prod`
- [ ] **Service Account configurado** con permisos:
  - `roles/storage.objectAdmin`
  - `roles/storage.objectViewer`
- [ ] **Credenciales de Service Account** disponibles
- [ ] **Variables de entorno** configuradas en Cloud Run

### 2. Base de Datos
- [ ] **Backup completo** de la base de datos de producción
- [ ] **Verificar compatibilidad** de esquema de base de datos
- [ ] **Preparar rollback** si es necesario

### 3. Código
- [ ] **Tests pasando** en desarrollo
- [ ] **Código revisado** y aprobado
- [ ] **Dependencias actualizadas** (eliminadas las de Drive)
- [ ] **Variables de entorno** actualizadas

### 4. Monitoreo
- [ ] **Alertas configuradas** para errores de GCS
- [ ] **Logs configurados** para monitorear el nuevo sistema
- [ ] **Métricas de GCS** habilitadas

## 🔄 Estrategia de Despliegue

### Opción 1: Despliegue Directo (Recomendado)
```
1. Backup completo
2. Desplegar nuevo código
3. Verificar funcionamiento
4. Monitorear 24-48 horas
```

### Opción 2: Despliegue Gradual
```
1. Desplegar en subset de usuarios
2. Monitorear comportamiento
3. Desplegar a todos los usuarios
```

## 📝 Pasos de Despliegue

### Paso 1: Preparar Entorno de Producción

```bash
# 1. Crear bucket de GCS (si no existe)
gsutil mb gs://dropi-validaciones-prod

# 2. Configurar permisos del bucket
gsutil iam ch serviceAccount:dropi-service@PROJECT_ID.iam.gserviceaccount.com:objectAdmin gs://dropi-validaciones-prod

# 3. Verificar configuración
gsutil ls gs://dropi-validaciones-prod
```

### Paso 2: Actualizar Variables de Entorno

```bash
# Variables a configurar en Cloud Run
GCS_BUCKET_NAME=dropi-validaciones-prod
GCS_PROJECT_ID=your-gcp-project-id
GCS_USE_SIGNED_URLS=true
GCS_SIGNED_URL_EXPIRATION=3600
USE_GCS=true

# Variables a ELIMINAR
# GOOGLE_CLIENT_ID (eliminar)
# GOOGLE_CLIENT_SECRET (eliminar)
# GOOGLE_REDIRECT_URI (eliminar)
# FALLBACK_TO_DRIVE (eliminar)
```

### Paso 3: Desplegar Código

```bash
# 1. Hacer commit de cambios
git add .
git commit -m "feat: Eliminación completa de Google Drive - Migración a GCS"
git push origin main

# 2. Verificar que Cloud Build se ejecute
# (El pipeline automático debería detectar los cambios)

# 3. Monitorear el despliegue
gcloud run services describe dropi-prod --region=us-central1
```

### Paso 4: Verificación Post-Despliegue

```bash
# 1. Verificar health check
curl https://your-production-url.com/health

# 2. Verificar logs
gcloud logging read "resource.type=cloud_run_revision AND resource.labels.service_name=dropi-prod" --limit=50

# 3. Probar subida de archivo
# (Crear una validación de prueba con archivos)
```

## 🔍 Verificaciones Críticas

### 1. Funcionalidad Básica
- [ ] Login de usuarios funciona
- [ ] Dashboard carga correctamente
- [ ] Formulario de validación funciona
- [ ] Subida de archivos funciona

### 2. Sistema de Almacenamiento
- [ ] Archivos se suben a GCS correctamente
- [ ] URLs de descarga funcionan
- [ ] Fallback a local funciona si GCS falla
- [ ] No hay errores de Google Drive en logs

### 3. Interfaz de Usuario
- [ ] Dashboard no muestra "Drive Desconectado"
- [ ] Información de GCS se muestra correctamente
- [ ] Badges de GCS/Local funcionan
- [ ] Descarga de archivos funciona

### 4. Rendimiento
- [ ] Tiempo de respuesta similar o mejor
- [ ] No hay timeouts en subida de archivos
- [ ] Uso de memoria estable
- [ ] Logs sin errores críticos

## 🚨 Plan de Rollback

### Si algo sale mal:

```bash
# 1. Revertir a versión anterior
git revert HEAD
git push origin main

# 2. Forzar redeploy
gcloud run deploy dropi-prod --image=gcr.io/PROJECT_ID/dropi-prod:PREVIOUS_SHA

# 3. Restaurar variables de entorno anteriores
# (Reactivar variables de Google Drive si es necesario)
```

### Criterios de Rollback:
- Errores críticos en subida de archivos
- Problemas de rendimiento significativos
- Errores de autenticación con GCS
- Pérdida de datos

## 📊 Monitoreo Post-Despliegue

### Métricas a Monitorear (24-48 horas)

#### 1. Errores y Logs
```bash
# Monitorear errores de GCS
gcloud logging read "resource.type=cloud_run_revision AND severity>=ERROR AND textPayload:gcs" --limit=100

# Monitorear errores de Drive (no deberían aparecer)
gcloud logging read "resource.type=cloud_run_revision AND textPayload:drive" --limit=100
```

#### 2. Métricas de GCS
- Número de archivos subidos
- Tamaño total de archivos
- Errores de subida
- Tiempo de respuesta

#### 3. Métricas de Aplicación
- Número de validaciones creadas
- Tiempo de respuesta del servidor
- Uso de CPU y memoria
- Errores HTTP

### Alertas a Configurar
- [ ] Error rate > 5%
- [ ] Response time > 10s
- [ ] GCS upload failures
- [ ] Memory usage > 80%

## 📞 Contactos de Emergencia

### Equipo de Desarrollo
- **DevOps:** [Contacto]
- **Backend:** [Contacto]
- **Frontend:** [Contacto]

### Proveedores
- **GCP Support:** [Contacto]
- **Database:** [Contacto]

## 🎯 Criterios de Éxito

### Inmediatos (1-2 horas post-despliegue)
- [ ] Aplicación responde correctamente
- [ ] Subida de archivos funciona
- [ ] No hay errores críticos en logs
- [ ] Dashboard muestra información correcta

### Corto Plazo (24-48 horas)
- [ ] Número normal de validaciones creadas
- [ ] Archivos se suben correctamente a GCS
- [ ] No hay errores de Google Drive
- [ ] Rendimiento estable

### Largo Plazo (1 semana)
- [ ] Migración completa exitosa
- [ ] Usuarios no reportan problemas
- [ ] Métricas de GCS estables
- [ ] Costos de almacenamiento optimizados

## 📋 Documentación Post-Despliegue

### Archivos a Actualizar
- [ ] README.md (actualizar descripción del sistema)
- [ ] Documentación de usuario
- [ ] Documentación técnica
- [ ] Guías de troubleshooting

### Entrenamiento
- [ ] Actualizar documentación para usuarios
- [ ] Entrenar equipo de soporte
- [ ] Actualizar procedimientos de backup

---

## 🚀 Comando de Despliegue

```bash
# Ejecutar este comando cuando esté listo para desplegar
echo "🚀 Iniciando despliegue a producción..."
echo "✅ Verificar checklist pre-despliegue"
echo "✅ Ejecutar pasos de despliegue"
echo "✅ Monitorear post-despliegue"
echo "🎉 ¡Despliegue completado!"
```

---

**⚠️ IMPORTANTE:** Este es un cambio significativo. Asegúrate de tener un plan de rollback preparado y monitorear cuidadosamente durante las primeras 48 horas post-despliegue. 