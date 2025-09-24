# 🚀 DROPI - Guía de Despliegue en Google Cloud Platform

## 🌐 **Aplicación en Producción**

**URL:** https://dropi-prod-452501287657.us-central1.run.app  
**Proyecto:** `dropi-validacion-2025`  
**Región:** `us-central1`  
**Estado:** ✅ **DESPLEGADO EXITOSAMENTE**

**Última Actualización:** 21 de Junio, 2025 - 15:25 UTC

## 📋 **Resumen del Despliegue**

### ✅ **Componentes Desplegados**
- **Cloud Run Service:** `dropi-prod`
- **Cloud SQL Instance:** `dropi-sql`
- **Database:** `dropi_prod`
- **Secret Manager:** Credenciales seguras
- **Container Registry:** Imágenes Docker

### 🔐 **Credenciales de Acceso**
- **Admin Email:** `admin@dropi.co`
- **Admin Password:** `Admin123`
- **Database User:** `dropi_user`

### 🆕 **Nuevas Funcionalidades Desplegadas**
- ✅ **Campos dependientes** (Departamento → Ciudad)
- ✅ **Funcionalidad de edición** de validaciones existentes
- ✅ **Todos los campos opcionales** en el formulario
- ✅ **Interfaz mejorada** con validaciones dinámicas
- ✅ **Sistema de administración** completo
- ✅ **Funcionalidad de eliminación** de validaciones (NUEVO)

## 🏗️ **Arquitectura de Producción**

```
┌─────────────────┐    ┌─────────────────┐    ┌─────────────────┐
│   Cloud Run     │    │   Cloud SQL     │    │  Secret Manager │
│   (dropi-prod)  │◄──►│   (PostgreSQL)  │    │   (Credenciales)│
└─────────────────┘    └─────────────────┘    └─────────────────┘
         │                       │                       │
         ▼                       ▼                       ▼
┌─────────────────┐    ┌─────────────────┐    ┌─────────────────┐
│  Google OAuth2  │    │  Container      │    │  Google Drive   │
│   (Client ID)   │    │  Registry       │    │     API         │
└─────────────────┘    └─────────────────┘    └─────────────────┘
```

## 🆕 **Funcionalidad de Eliminación (Nueva)**

### ✨ **Características Implementadas**
- **Eliminación segura** con confirmación obligatoria
- **Interfaz intuitiva** con botones de eliminación
- **Protección de rutas** solo para administradores
- **Eliminación en cascada** de datos relacionados
- **Feedback visual** con mensajes de confirmación

### 🔧 **Rutas de Administración**
- `/admin/submissions` - Lista de validaciones con botones de eliminación
- `/admin/submission/<id>` - Detalle de validación con botón de eliminación
- `/admin/submission/<id>/delete` - Confirmación de eliminación
- `/admin/submission/<id>/delete/confirm` - Eliminación efectiva (POST)

### 🛡️ **Seguridad**
- **Autenticación requerida** para todas las rutas de eliminación
- **Verificación de permisos** de administrador
- **Confirmación obligatoria** antes de eliminar
- **Logs de auditoría** para todas las eliminaciones

## 🚀 **Comandos de Despliegue Exitosos**

### 1. **Configuración Inicial del Proyecto**
```bash
# Configurar proyecto
gcloud config set project dropi-validacion-2025

# Habilitar APIs necesarias
gcloud services enable run.googleapis.com
gcloud services enable sqladmin.googleapis.com
gcloud services enable secretmanager.googleapis.com
gcloud services enable cloudbuild.googleapis.com
```

### 2. **Crear Instancia de Cloud SQL**
```bash
# Crear instancia PostgreSQL
gcloud sql instances create dropi-sql \
  --database-version=POSTGRES_14 \
  --tier=db-f1-micro \
  --region=us-central1 \
  --storage-type=SSD \
  --storage-size=10GB \
  --backup-start-time=02:00 \
  --maintenance-window-day=SUN \
  --maintenance-window-hour=03:00

# Crear base de datos
gcloud sql databases create dropi_prod --instance=dropi-sql

# Crear usuario
gcloud sql users create dropi_user \
  --instance=dropi-sql \
  --password=TuContraseñaSegura123!
```

### 3. **Configurar Secret Manager**
```bash
# Crear secretos
echo "postgresql://dropi_user:TuContraseñaSegura123!@/dropi_prod?host=/cloudsql/dropi-validacion-2025:us-central1:dropi-sql" | \
gcloud secrets create dropi-prod-db-url --data-file=-

echo "tu-client-id.googleusercontent.com" | \
gcloud secrets create dropi-prod-google-client-id --data-file=-

echo "tu-client-secret" | \
gcloud secrets create dropi-prod-google-client-secret --data-file=-

echo "tu-flask-secret-key-super-segura" | \
gcloud secrets create dropi-prod-secret-key --data-file=-
```

### 4. **Construir y Desplegar Imagen Docker**
```bash
# Construir imagen
gcloud builds submit --tag gcr.io/dropi-validacion-2025/dropi-prod:latest

# Desplegar en Cloud Run
gcloud run deploy dropi-prod \
  --image gcr.io/dropi-validacion-2025/dropi-prod:latest \
  --platform managed \
  --region us-central1 \
  --allow-unauthenticated \
  --port 8080 \
  --memory 1Gi \
  --cpu 1 \
  --timeout 300 \
  --concurrency 80 \
  --max-instances 5 \
  --set-secrets DATABASE_URL=dropi-prod-db-url:latest \
  --set-secrets GOOGLE_CLIENT_ID=dropi-prod-google-client-id:latest \
  --set-secrets GOOGLE_CLIENT_SECRET=dropi-prod-google-client-secret:latest \
  --set-secrets SECRET_KEY=dropi-prod-secret-key:latest \
  --set-env-vars FLASK_ENV=production,FLASK_APP=run.py
```

## 🔧 **Configuración de OAuth2**

### URIs de Redirección en Google Cloud Console
```
https://dropi-prod-5mnyfprq2a-uc.a.run.app/oauth2callback
http://localhost:5000/oauth2callback
http://127.0.0.1:5000/oauth2callback
http://localhost:5001/oauth2callback
http://127.0.0.1:5001/oauth2callback
```

### Orígenes de JavaScript Autorizados
```
https://dropi-prod-5mnyfprq2a-uc.a.run.app
http://localhost:5000
http://127.0.0.1:5000
http://localhost:5001
http://127.0.0.1:5001
```

## 📊 **Monitoreo y Logs**

### Ver Logs de la Aplicación
```bash
# Logs en tiempo real
gcloud logging tail "resource.type=cloud_run_revision AND resource.labels.service_name=dropi-prod"

# Logs históricos
gcloud logging read "resource.type=cloud_run_revision AND resource.labels.service_name=dropi-prod" \
  --limit=20 --format="table(timestamp,severity,textPayload)"
```

### Verificar Estado del Servicio
```bash
# Estado del servicio
gcloud run services describe dropi-prod --region us-central1

# URL del servicio
gcloud run services describe dropi-prod --region us-central1 --format "value(status.url)"
```

## 🔄 **Actualizaciones y Re-despliegue**

### Actualizar Código (Último Despliegue Exitoso)
```bash
# 1. Construir nueva imagen
gcloud builds submit --tag gcr.io/dropi-validacion-2025/dropi-prod:latest

# 2. Desplegar actualización
gcloud run deploy dropi-prod \
  --image gcr.io/dropi-validacion-2025/dropi-prod:latest \
  --region us-central1 \
  --memory 1Gi \
  --cpu 1 \
  --max-instances 5 \
  --set-secrets DATABASE_URL=dropi-prod-db-url:latest \
  --set-secrets GOOGLE_CLIENT_ID=dropi-prod-google-client-id:latest \
  --set-secrets GOOGLE_CLIENT_SECRET=dropi-prod-google-client-secret:latest \
  --set-secrets SECRET_KEY=dropi-prod-secret-key:latest \
  --set-env-vars FLASK_ENV=production,FLASK_APP=run.py
```

### Rollback a Versión Anterior
```bash
# Listar revisiones
gcloud run revisions list --service dropi-prod --region us-central1

# Hacer rollback
gcloud run services update-traffic dropi-prod \
  --to-revisions=REVISION_NAME=100 \
  --region us-central1
```

## 🛠️ **Troubleshooting**

### Problemas Comunes y Soluciones

#### 1. **Error: Container no inicia**
```bash
# Verificar logs
gcloud logging read "resource.type=cloud_run_revision AND resource.labels.service_name=dropi-prod" \
  --limit=10 --format="table(timestamp,severity,textPayload)"
```

#### 2. **Error: Base de datos no conecta**
```bash
# Verificar conexión a Cloud SQL
gcloud sql instances describe dropi-sql

# Verificar usuario y base de datos
gcloud sql users list --instance=dropi-sql
gcloud sql databases list --instance=dropi-sql
```

#### 3. **Error: Cuotas excedidas**
```bash
# Ajustar parámetros para cumplir cuotas
gcloud run deploy dropi-prod \
  --max-instances 5 \
  --cpu 1 \
  --memory 1Gi
```

## 📈 **Métricas de Rendimiento**

### Configuración Actual
- **CPU:** 1 vCPU
- **Memoria:** 1 GiB
- **Instancias máximas:** 5
- **Concurrencia:** 80
- **Timeout:** 300 segundos

### Monitoreo
- **Logs:** Cloud Logging habilitado
- **Métricas:** Cloud Run Metrics disponibles
- **Alertas:** Configurables en Cloud Monitoring

## 🔐 **Seguridad**

### Secretos Configurados
- ✅ `dropi-prod-db-url`: URL de conexión a PostgreSQL
- ✅ `dropi-prod-google-client-id`: Client ID de OAuth2
- ✅ `dropi-prod-google-client-secret`: Client Secret de OAuth2
- ✅ `dropi-prod-secret-key`: Clave secreta de Flask

### Acceso
- ✅ **HTTPS:** Habilitado automáticamente
- ✅ **Autenticación:** OAuth2 con Google
- ✅ **Autorización:** Basada en roles (admin/user)
- ✅ **Base de datos:** Conexión segura con Cloud SQL

## 📞 **Soporte**

### Contacto
- **Email:** comercial@dropi.co
- **Teléfono:** (+57) 3106756608
- **Documentación:** Este archivo y `/docs/`

### Enlaces Útiles
- **Aplicación:** https://dropi-prod-5mnyfprq2a-uc.a.run.app
- **Cloud Console:** https://console.cloud.google.com/run/detail/us-central1/dropi-prod
- **Logs:** https://console.cloud.google.com/logs/query
- **Secret Manager:** https://console.cloud.google.com/security/secret-manager

---

**Última actualización:** Junio 2025  
**Versión del despliegue:** 1.0.0  
**Estado:** ✅ **Producción Activa** 